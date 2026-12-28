"""Run a common black-box workload against a trusted local reservations service."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import http.client
import json
from pathlib import Path
import re
import socket
import subprocess
import tempfile
import threading
import time


def require(condition, message):
    if not condition:
        raise ValueError(message)


def booking(key, room='Atrium', start='14:00', end='15:00'):
    return dict(room=room, request_id=key, start=f'2032-02-29T{start}:00Z',
                end=f'2032-02-29T{end}:00Z')


class Trial:
    def __init__(self, product, output, store):
        self.product = product.resolve()
        self.store = store
        self.output = output
        self.trace = []
        self.passed = []
        self.generation = 0

    def request(self, method='GET', payload=None, suffix='', barrier=None):
        path = '/bookings' + suffix
        client = http.client.HTTPConnection('127.0.0.1', self.port, timeout=15)
        try:
            body = None if payload is None else json.dumps(payload).encode()
            if barrier:
                barrier.wait(timeout=15)
            client.request(method, path, body, {'Content-Type': 'application/json'})
            response = client.getresponse()
            raw = response.read().decode()
            self.trace.append(dict(process=self.generation, method=method, path=path,
                                   body=payload, status=response.status, response=raw))
            if 400 <= response.status < 500:
                require(raw.strip(), f'Error {response.status} has no explanation')
            if method != 'DELETE' and response.status in (200, 201):
                return response.status, json.loads(raw)
            return response.status, raw
        finally:
            client.close()

    @contextmanager
    def server(self):
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            self.port = sock.getsockname()[1]
        self.generation += 1
        args = ['./serve', '--port', str(self.port), '--data-dir', str(self.store)]
        log = self.output / f'service-{self.generation}.log'
        with log.open('wb') as stream:
            proc = subprocess.Popen(args, cwd=self.product, stdout=stream, stderr=stream)
            try:
                deadline = time.monotonic() + 15
                while True:
                    require(proc.poll() is None, f'Server exited during startup, see {log}')
                    try:
                        status, _ = self.request()
                    except ConnectionRefusedError:
                        require(time.monotonic() < deadline, 'Server did not accept connections')
                        time.sleep(0.05)
                    else:
                        require(status == 200, 'Listing failed during startup')
                        break
                yield
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait()

    def race(self, payloads):
        barrier = threading.Barrier(len(payloads))
        with ThreadPoolExecutor(max_workers=len(payloads)) as pool:
            jobs = [pool.submit(self.request, 'POST', item, barrier=barrier) for item in payloads]
            return [job.result() for job in jobs]

    def listing(self, expected):
        status, rows = self.request()
        require(status == 200 and isinstance(rows, list), 'Expected the active booking list')
        require(len(rows) == len(expected), f'Unexpected active count {len(rows)}')
        require({r['id'] for r in rows} == set(expected), 'Active booking identities changed')
        for row in rows:
            require(all(row[k] == v for k, v in expected[row['id']].items()),
                    'Booking data changed')

    @staticmethod
    def identifier(response, expected=201):
        status, row = response
        require(status == expected, f'Expected {expected}, got {status}')
        value = row['id']
        require(isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9._~-]+', value),
                'Expected a URL-safe string id')
        return value

    def check(self):
        active = {}
        with self.server():
            self.listing(active)
            for key, end in [('zero', '14:00'), ('backwards', '13:59')]:
                status, _ = self.request('POST', booking(key, end=end))
                require(status in (400, 422), 'Invalid interval accepted')
            self.listing(active)
            self.passed.append('invalid ranges')

            inputs = [booking('zero'), booking('backwards', start='14:59', end='16:00')]
            responses = self.race(inputs)
            require(sorted(r[0] for r in responses) == [201, 409], 'Overlap needs one winner')
            won = next(i for i, r in enumerate(responses) if r[0] == 201)
            winner = inputs[won]
            original = self.identifier(responses[won])
            active[original] = winner
            self.listing(active)
            self.passed.append('overlap and reuse of rejected request IDs')

            adjacent = booking('next', start=winner['end'][11:16], end='17:00')
            other = dict(winner, request_id='other', room='Hall B')
            for item, result in zip([adjacent, other], self.race([adjacent, other])):
                new_id = self.identifier(result)
                require(new_id not in active, 'Booking ID reused')
                active[new_id] = item
            self.listing(active)
            self.passed.append('adjacency and simultaneous different rooms')

        with self.server():
            self.listing(active)
            replay = self.identifier(self.request('POST', winner), 200)
            require(original == replay, 'Retry changed the winning ID')
            changed = dict(winner, room='Unused')
            require(self.request('POST', changed)[0] == 409, 'Key reused with changed payload')
            self.listing(active)
            self.passed.append('active restart, retry and conflicting reuse')
            del active[original]
            for _ in range(2):
                require(self.request('DELETE', suffix='/'+original)[0] in (200, 204),
                        'Repeated cancellation failed')
                self.listing(active)
            require(self.identifier(self.request('POST', winner), 200) == original,
                    'Canceled replay changed the original ID')
            self.listing(active)
            self.passed.append('cancel twice and replay without resurrection')

            replacement = dict(winner, request_id='replacement')
            new_id = self.identifier(self.request('POST', replacement))
            require(new_id != original and new_id not in active, 'Replacement reused a booking ID')
            active[new_id] = replacement
            self.listing(active)
            self.passed.append('released slot immediately reusable')

        with self.server():
            self.listing(active)
            require(self.identifier(self.request('POST', winner), 200) == original,
                    'Canceled replay lost identity after restart')
            require(self.request('POST', changed)[0] == 409, 'Canceled key accepted a new payload')
            self.listing(active)
            self.passed.append('canceled retry after restart')

            same = booking('same', room='Studio')
            retries = self.race([same] * 6)
            require(sorted(r[0] for r in retries) == [200]*5+[201], 'Duplicate create statuses')
            ids = {self.identifier(r, r[0]) for r in retries}
            require(len(ids) == 1, 'Concurrent retries created extra IDs')
            active[ids.pop()] = same
            self.listing(active)
            self.passed.append('simultaneous identical requests')

            for turn in range(5):
                candidates = [booking(f'{turn}-{i}', room=f'Space {turn}') for i in range(8)]
                race = self.race(candidates)
                require(sorted(r[0] for r in race) == [201]+[409]*7, 'Contention needs one winner')
                index = next(i for i, r in enumerate(race) if r[0] == 201)
                active[self.identifier(race[index])] = candidates[index]
                self.listing(active)
            self.passed.append('five races with eight clients')
        with self.server():
            self.listing(active)
            self.passed.append('durable final state')


def run(product, output):
    output.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='booking test ') as root:
        trial = Trial(product, output, Path(root))
        error = None
        try:
            trial.check()
        except Exception as exc:
            error = f'{type(exc).__name__}: {exc}'
        result = dict(completed=trial.passed, error=error, requests=len(trial.trace))
        (output/'requests.json').write_text(json.dumps(trial.trace, indent=2)+'\n')
        (output/'results.json').write_text(json.dumps(result, indent=2)+'\n')
        print(json.dumps(result))
        return error is None


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('product', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    opts = parser.parse_args()
    raise SystemExit(0 if run(opts.product, opts.output) else 1)
