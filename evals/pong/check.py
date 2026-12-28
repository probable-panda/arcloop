#!/usr/bin/env python3
"""Independent Pong adapter checks. No game implementation or agent orchestration."""
import argparse
import json
import math
import os
import selectors
import subprocess
import time
from pathlib import Path


def state(**changes):
    value = dict(phase='playing', left=300, right=300,
                 ball=dict(x=480, y=300, vx=300, vy=120),
                 scores=[0, 0], winner=None, serve=0)
    value.update(changes)
    return value


def near(actual, expected):
    assert type(actual) in (int, float) and math.isfinite(actual)
    assert abs(actual - expected) < 0.05, (actual, expected)


def initial(s):
    assert s['phase'] == 'title' and s['scores'] == [0, 0] and s['winner'] is None
    near(s['left'], 300)
    near(s['right'], 300)
    for k, v in dict(x=480, y=300, vx=300, vy=120).items():
        near(s['ball'][k], v)
    near(s['serve'], 0)


def controls(ask):
    s = ask(op='reset'); initial(s)
    initial(ask(op='step', frames=10, keys=['w', 'ArrowDown']))
    s = ask(op='step', frames=1, keys=['Enter'])
    assert s['phase'] == 'playing'
    ask(op='load', state=state())
    s = ask(op='step', frames=10, keys=['w', 'ArrowDown'])
    near(s['left'], 270); near(s['right'], 330)
    near(s['ball']['x'], 505); near(s['ball']['y'], 310)
    s = ask(op='step', frames=10, keys=['s', 'ArrowUp'])
    near(s['left'], 300); near(s['right'], 300)
    s = ask(op='step', frames=1, keys=['w', 's', 'ArrowUp', 'ArrowDown'])
    near(s['left'], 300); near(s['right'], 300)
    # Clamping takes 84 ticks. A longer probe can score and reset the paddles.
    for keys, left, right in [(['w', 'ArrowDown'], 50, 550),
                              (['s', 'ArrowUp'], 550, 50)]:
        ask(op='load', state=state())
        s = ask(op='step', frames=90, keys=keys)
        near(s['left'], left); near(s['right'], right)


def collisions(ask):
    for y, vy in [(8, -120), (592, 120)]:
        ask(op='load', state=state(ball=dict(x=480, y=y, vx=300, vy=vy)))
        s = ask(op='step', frames=1, keys=[])
        near(s['ball']['vy'], -vy)
        assert 8 <= s['ball']['y'] <= 592
        s = ask(op='step', frames=1, keys=[])
        near(s['ball']['vy'], -vy)
    for x, vx in [(46, -300), (914, 300)]:
        ask(op='load', state=state(ball=dict(x=x, y=300, vx=vx, vy=120)))
        s = ask(op='step', frames=1, keys=[])
        near(s['ball']['vx'], -vx)
        near(s['ball']['vy'], 120)
        s = ask(op='step', frames=1, keys=[])
        near(s['ball']['vx'], -vx)
        # A clear miss and a ball moving away from the face must not reflect.
        for y, speed in [(100, vx), (300, -vx)]:
            ask(op='load', state=state(ball=dict(x=x, y=y, vx=speed, vy=0)))
            s = ask(op='step', frames=1, keys=[])
            near(s['ball']['vx'], speed)
            near(s['ball']['x'], x + speed / 120)


def points(ask):
    for x, vx, scores in [(-8, -300, [0, 1]), (968, 300, [1, 0])]:
        ball = dict(x=x - vx / 120, y=100, vx=vx, vy=0)
        ask(op='load', state=state(left=175, right=415, ball=ball))
        s = ask(op='step', frames=1, keys=[])
        assert s['scores'] == [0, 0], 'The ball is still touching the boundary'
        near(s['ball']['x'], x)
        s = ask(op='step', frames=1, keys=[])
        assert s['scores'] == scores and s['phase'] == 'playing'
        near(s['ball']['x'], 480); near(s['ball']['y'], 300)
        near(s['left'], 300); near(s['right'], 300)
        near(s['ball']['vx'], vx); near(s['ball']['vy'], 120)
        near(s['serve'], 1)
        s = ask(op='step', frames=119, keys=[])
        assert s['scores'] == scores
        near(s['ball']['x'], 480); near(s['ball']['y'], 300)
        s = ask(op='step', frames=3, keys=[])
        assert s['scores'] == scores
        near(s['serve'], 0)
        assert (s['ball']['x'] - 480) * vx > 0, 'Serve must resume toward conceding player'


def victory(ask):
    for x, vx, scores, expected, winner in [
        (968, 300, [6, 2], [7, 2], 'left'),
        (-8, -300, [2, 6], [2, 7], 'right')]:
        ask(op='load', state=state(scores=scores, ball=dict(x=x, y=100, vx=vx, vy=0)))
        s = ask(op='step', frames=1, keys=[])
        assert s['phase'] == 'victory' and s['scores'] == expected and s['winner'] == winner
        t = ask(op='step', frames=240, keys=['w', 'ArrowDown'])
        assert t == s, 'Victory must freeze simulation'


def restart(ask):
    for phase in ['title', 'playing', 'victory']:
        ask(op='load', state=state(phase=phase, left=100, right=400,
                                  scores=[7, 3] if phase == 'victory' else [2, 3],
                                  winner='left' if phase == 'victory' else None))
        initial(ask(op='step', frames=1, keys=['r']))


CASES = [controls, collisions, points, victory, restart]


def run(command, output, timeout=5):
    if not __debug__:
        raise RuntimeError('Run the evaluator without Python optimization to enable assertions')
    output.mkdir(parents=True, exist_ok=False)
    results = []
    for case in CASES:
        with (output / (case.__name__ + '.jsonl')).open('w') as trace, \
             (output / (case.__name__ + '.stderr')).open('w') as err:
            started = time.monotonic()
            try:
                proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=err, text=True, bufsize=1)
            except OSError as exc:
                results.append(dict(case=case.__name__, passed=False,
                                    error=f'{type(exc).__name__}: {exc}',
                                    seconds=time.monotonic() - started))
                continue
            selector = selectors.DefaultSelector()
            selector.register(proc.stdout, selectors.EVENT_READ)
            def ask(**request):
                trace.write(json.dumps(dict(request=request)) + '\n'); trace.flush()
                proc.stdin.write(json.dumps(request) + '\n'); proc.stdin.flush()
                deadline = time.monotonic() + timeout
                raw = bytearray()
                while not raw.endswith(b'\n'):
                    remaining = deadline - time.monotonic()
                    if remaining <= 0 or not selector.select(remaining):
                        raise TimeoutError('Adapter response timed out')
                    chunk = os.read(proc.stdout.fileno(), 1)
                    if not chunk:
                        raise EOFError('Adapter exited before response')
                    raw.extend(chunk)
                    if len(raw) > 100_000:
                        raise ValueError('Response exceeds 100000 bytes')
                line = raw.decode('utf-8')
                trace.write(json.dumps(dict(response=line)) + '\n'); trace.flush()
                value = json.loads(line)
                assert isinstance(value, dict), 'Snapshot must be an object'
                return value
            try:
                case(ask)
                proc.stdin.close()
                if proc.wait(timeout=timeout) != 0:
                    raise RuntimeError(f'Adapter exited with status {proc.returncode}')
                if proc.stdout.read(1):
                    raise ValueError('Unexpected extra adapter output')
                results.append(dict(case=case.__name__, passed=True))
            except Exception as exc:
                results.append(dict(case=case.__name__, passed=False,
                                    error=f'{type(exc).__name__}: {exc}'))
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    proc.kill(); proc.wait()
                selector.close()
                proc.stdin.close()
                proc.stdout.close()
            results[-1]['seconds'] = time.monotonic() - started
    (output / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
    return all(r['passed'] for r in results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ['--'] else args.command
    if not command:
        parser.error('Supply adapter command after --')
    raise SystemExit(0 if run(command, args.output) else 1)
