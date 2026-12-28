"""Exercise a local inventory command twice on each disposable CSV fixture."""

import argparse
import json
from pathlib import Path
import re
import subprocess
from typing import NamedTuple, Optional, Tuple


class Case(NamedTuple):
    name: str
    content: str
    totals: Optional[dict]
    errors: Tuple[int, ...] = ()


HEADER = 'event_id,sku,delta\n'
CASES = (
    Case('example', HEADER + 'a,001,8\nb,001,-3\na,001,8\nb,001,2\n'
         'c,"B,2",oops\nc,"B,2",4\n', {'001': 5, 'B,2': 4}, (5, 6)),
    Case('identifiers', HEADER + '01,2,+4\n1,02,-5\n001,10,6\n01,2,+4\n'
         '2,2,-4\n3,0001,0', {'0001': 0, '02': -5, '10': 6, '2': 0}),
    Case('quoted', HEADER.rstrip() + '\r\n"α,β","A""12","-9"\r\n'
         'b,"茶,一",+15\r\n"α,β","A""12","-9"\r\n', {'A"12': -9, '茶,一': 15}),
    Case('multiline', HEADER + 'a,"north\nrack",3\nb,other,1.5\nb,other,2\n',
         {'north\nrack': 3, 'other': 2}, (3,)),
    Case('missing_ids', HEADER + ',A,7\nx,,8\nx,A,+3\ny,B,-2\n', {'A': 3, 'B': -2}, (2, 3)),
    Case('integer_syntax', HEADER + 'a,X,1e3\nb,X,1_2\nc,X,+\nd,X,\ne,X,-1.5\n'
         'a,X,4\nb,X,-7\nc,X,3\nd,X,+5\ne,X,-6\n', {'X': -1}, (2, 3, 4, 5, 6)),
    Case('conflict_chain', HEADER + 'z,A,7\nz,B,7\nz,A,7\nz,A,-3\nq,A,-1\n',
         {'A': 6}, (3, 5)),
    Case('reordered', HEADER + 'z,B,7\nq,A,-1\nz,A,7\nz,B,7\n',
         {'A': -1, 'B': 7}, (4,)),
    Case('all_invalid', HEADER + 'x,A,bad\ny,B,bad\n', {}, (2, 3)),
    Case('header_only', HEADER, {}),
    Case('missing_header', 'a,A,+3\nb,B,-4\n', None),
    Case('empty_file', '', None),
)


def boundary_cases():
    """A stock movement inside a quoted ID must never become a delivery."""
    embedded = '\nb,A,15\n'
    for length in (131072, 131073):
        event_id = 'x' * (length - len(embedded)) + embedded
        yield Case(f'quoted_id_{length}', HEADER + f'"{event_id}",B,1\nb,A,4\n',
                   {'A': 4, 'B': 1})
    # Force a parser failure before it reaches the first embedded newline
    # on runtimes with the default 128 KiB field limit.
    event_id = 'x' * 131073 + embedded
    yield Case('embedded_movement', HEADER + f'"{event_id}",B,1\nb,A,4\n',
               {'A': 4, 'B': 1})
    yield Case('rejected_delta', HEADER + f'a,B,"{event_id}"\nb,A,4\n',
               {'A': 4}, (2,))


def check_response(case, status, out, err):
    if case.totals is None:
        if status <= 0 or out.strip():
            raise ValueError('Missing header must fail without totals')
        return
    expected_status = 1 if case.errors else 0
    if status != expected_status:
        raise ValueError(f'Expected status {expected_status}, observed {status}')
    # Keep the pairs so repeated keys and numeric rather than lexical order are visible.
    result = json.loads(out.decode('utf-8'), object_pairs_hook=tuple)
    if result != tuple(sorted(case.totals.items())) or any(type(v) is not int for _, v in result):
        raise ValueError(f'Expected sorted integer totals {case.totals!r}, received {result!r}')
    diagnostic = err.decode('utf-8')
    if case.errors:
        # Diagnostic wording and encoding are open. Review the reasons separately.
        numbers = {int(n) for n in re.findall(r'(?<!\d)\d+(?!\d)', diagnostic)}
        if not numbers.issuperset(case.errors):
            raise ValueError(f'Missing record numbers {sorted(set(case.errors) - numbers)}')


def exercise(case, command, folder, stdin):
    folder.mkdir()
    original = case.content.encode('utf-8')
    source = folder / 'stock movements.csv'
    source.write_bytes(original)
    previous = None
    for attempt in (1, 2):
        args = command if stdin else [*command, str(source.resolve())]
        process = subprocess.run(args, input=original if stdin else b'', capture_output=True)
        result = (process.returncode, process.stdout, process.stderr)
        (folder / f'{attempt}.stdout').write_bytes(process.stdout)
        (folder / f'{attempt}.stderr').write_bytes(process.stderr)
        (folder / f'{attempt}.status').write_text(str(process.returncode) + '\n')
        if not source.is_file() or source.read_bytes() != original:
            raise ValueError('Source was modified or removed')
        if previous is not None and result != previous:
            raise ValueError('Exit status or output bytes changed on replay')
        check_response(case, *result)
        previous = result


def run(command, output, stdin=False, *, cases=CASES):
    output.mkdir(parents=True, exist_ok=False)
    results = []
    for case in cases:
        row = dict(case=case.name, passed=False, expected=case.totals, errors=case.errors)
        try:
            exercise(case, command, output / case.name, stdin)
            row['passed'] = True
        except (OSError, ValueError) as exc:
            row['failure'] = str(exc)
        results.append(row)
    (output / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
    count = sum(row['passed'] for row in results)
    print(f'{count}/{len(results)} automatic checks passed. Inspect diagnostic reasons separately.')
    return count == len(results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--stdin', action='store_true', help='Pipe CSV bytes instead of appending a file path')
    parser.add_argument('--boundaries', action='store_true',
                        help='Run only the large quoted-field regressions, separate from the original pilot')
    parser.add_argument('command', nargs=argparse.REMAINDER)
    options = parser.parse_args()
    command = options.command[1:] if options.command[:1] == ['--'] else options.command
    if not command:
        parser.error('Supply the inventory command after --')
    cases = boundary_cases() if options.boundaries else CASES
    raise SystemExit(0 if run(command, options.output, options.stdin, cases=cases) else 1)
