"""Supplemental local observation of sequential writes as the booking store grows."""

from argparse import ArgumentParser
import json
from pathlib import Path
import statistics
import tempfile
from time import perf_counter

from check import Trial, booking, require


def measure(product, output):
    output.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='room growth ') as directory:
        store = Path(directory)
        trial = Trial(product, output, store)
        active, observations = {}, []
        with trial.server():
            for index in range(1, 1001):
                item = booking(f'request-{index}', f'room-{index}')
                start = perf_counter()
                result = trial.request('POST', item)
                elapsed = (perf_counter() - start) * 1000
                key = trial.identifier(result)
                require(key not in active, 'Duplicate ID')
                active[key] = item
                observations.append(elapsed)
            trial.listing(active)
        with trial.server():
            trial.listing(active)
        summary = {
            'verified_after_restart': len(active),
            'store_files_bytes': {f.name: f.stat().st_size for f in store.iterdir() if f.is_file()},
            'median_http_ms': {f'{n + 1}-{n + 100}': round(statistics.median(observations[n:n+100]), 3)
                               for n in (0, 400, 900)},
        }
        (output / 'writes-ms.json').write_text(json.dumps(observations) + '\n')
        (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
        print(json.dumps(summary))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('product', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    measure(args.product, args.output)
