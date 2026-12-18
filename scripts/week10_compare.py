"""Compare the first-pass numeric extract. Only the local mode knows the shuffle."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import subprocess
import sys

from week10_blind import BASE, REVIEW, ROOT, check, digest


def compare():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local', type=Path, help='Original packet directory, including sealed first pass')
    local = parser.parse_args().local
    record = json.loads((REVIEW / 'first-pass.json').read_bytes())
    rows = record['anonymous_rows']
    check([r[0] for r in rows] == list('ABCDE') and all(len(r) == 11 for r in rows), 'row identity')
    check(all(type(v) is int for r in rows for v in r[1:]), 'expected integer fields')
    rubric = json.loads((BASE / 'grader-assets/rubric.json').read_bytes())['weights']
    runs = json.loads((BASE / 'results.json').read_bytes())['results']
    machine = {}
    for product, run in runs.items():
        folder = BASE / 'originals' / run['run_id'] / 'outputs'
        for name, value in run['outputs_sha256'].items():
            check(digest((folder / name).read_bytes()) == value, 'original hash')
        verdict = json.loads(subprocess.check_output([sys.executable, '-B', str(BASE / 'grader-assets/grader.py'),
                                                     '--outputs', str(folder)]))
        check(verdict == run['local_replay'], 'grader replay changed')
        amounts = json.loads((folder / 'summary.json').read_bytes())
        points = [w if verdict['checks'][name] else 0 for name, w in rubric.items()]
        machine[product] = points + [verdict['score']] + [amounts[k] for k in (
            'eligible_count', 'rejected_count', 'total_fee_cents', 'total_payable_cents')]
    check(Counter(tuple(r[1:]) for r in rows) == Counter(map(tuple, machine.values())), 'anonymous mismatch')
    print('Anonymous comparison passed: 25 criteria, 5 scores, 20 summary values.')
    if local:
        check(local.resolve().is_relative_to((ROOT / 'private').resolve()), 'use local packet')
        subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/week10_blind.py'),
                        str(local), '--verify'], check=True)
        mapping = json.loads((local / 'mapping.json').read_bytes())['mapping']
        sealed = local / 'sealed-20261219-ai'
        for name in ('return.csv', 'review.md'):
            check(digest((sealed / name).read_bytes()) == record['first_pass_sha256'][name], name)
        with (sealed / 'return.csv').open(encoding='utf-8-sig', newline='') as f:
            returned = list(csv.reader(f))[1:]
        report = (sealed / 'review.md').read_text(encoding='utf-8').splitlines()
        for original, excerpt in zip(returned, rows, strict=True):
            key = excerpt[0]
            line, = [s for s in report if s.startswith('| ' + key + ' |')]
            check(key == original[0] and list(map(int, original[1:7])) == excerpt[1:7], 'CSV mismatch')
            check(list(map(int, line.split('|')[2:-1])) == excerpt[1:], 'report mismatch')
            check(machine[mapping[key]] == excerpt[1:], 'key mismatch')
        print('Private comparison passed: five keyed rows match the sealed CSV and report.')


if __name__ == '__main__':
    compare()
