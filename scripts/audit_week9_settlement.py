"""Check published Week 9 receipts and optionally regrade evaluator originals."""
import argparse
from datetime import datetime
from pathlib import Path
import subprocess

from run_codex_pilot import ROOT
from run_week8_matched_settlement import grade, verify_hashes
from harness_eval.core import read_json, sha256


CASE = ROOT / 'supplements/week9-common-settlement'
EVIDENCE = ROOT / 'public/week9-common-settlement'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_access(plan):
    access = read_json(EVIDENCE / 'codex-access.json')
    require(access['asset_hashes'] == plan['grader_assets_sha256'], 'Codex target hashes differ')
    stdout = EVIDENCE / 'codex-access.stdout.jsonl'
    require(sha256(stdout) == access['stdout_sha256'], 'Codex native stdout hash differs')
    require(read_json(stdout) == access['observation'], 'Codex receipt differs from native stdout')
    observation = access['observation']
    require(observation['input_sha256']['settlement-input.txt'] == plan['input_sha256'],
            'Codex observed input differs')
    require(observation['protected_open'] == {
        Path(name).stem: 'denied:80070005' for name in plan['grader_assets_sha256']
    }, 'Codex native denial incomplete')

    dsh = read_json(EVIDENCE / 'dsh-access.json')
    expected = {name: 32 for name in plan['grader_assets_sha256']}
    for phase in ('before_sdk_win32', 'before_task_win32', 'after_sdk_win32'):
        require(dsh[phase] == expected, f'DSH lock check incomplete: {phase}')
    events = dsh['native_event_excerpt']
    require(events['settlement-input.txt']['result'] == 'input marker matched', 'DSH input marker absent')
    for name in expected:
        record = events[name]
        require(record['result'] == 'EBUSY' and record['status'] == 'error' and record['passed'],
                f'DSH native lock error incomplete: {name}')


def verify_results(plan, evaluator):
    evidence = read_json(EVIDENCE / 'results.json')['results']
    require(set(evidence) == set(plan['run_ids']), 'Registered product set differs')
    if evaluator:
        verify_hashes(evaluator / 'sealed', plan['grader_assets_sha256'])
        verify_hashes(evaluator / 'participant', {'settlement-input.txt': plan['input_sha256']})
    for product, result in evidence.items():
        require(result['run_id'] == plan['run_ids'][product], f'Run ID differs: {product}')
        if result['state'] == 'not_started':
            require(result['submitted_at'] is None and 'local_replay' not in result,
                    f'Unsubmitted slot includes a score: {product}')
            continue
        require(result['input_sha256'] == plan['input_sha256'], f'Input hash differs: {product}')
        hashes = result['outputs_sha256']
        require(set(hashes) == set(plan['raw_artifacts']), f'Original inventory differs: {product}')
        end = result.get('terminal_observed_at') or result['download']['observed_complete_by']
        elapsed = datetime.fromisoformat(end) - datetime.fromisoformat(result['submitted_at'])
        require(0 <= elapsed.total_seconds() <= plan['business_budget_seconds'],
                f'Business timing outside registered budget: {product}')
        if evaluator:
            op = evaluator / 'operation'
            outputs = (op / result['run_id'] / 'outputs' if product in ('codex', 'dsh')
                       else op / f'{product}-outputs')
            verify_hashes(outputs, hashes)
            require(grade(evaluator / 'sealed', outputs) == result['local_replay'],
                    f'Originals did not reproduce the published score: {product}')
    return {product: result['state'] for product, result in evidence.items()}


def verify_cross_week_control(evaluator):
    controls = read_json(EVIDENCE / 'local-grader-controls.json')
    previous = ROOT / 'public/week8-matched-settlement/week8-settlement-20261205-codex-r1/outputs'
    require(grade(evaluator / 'sealed', previous) == controls['reuse_week8_codex_originals'],
            'Earlier originals did not reproduce the cross-week control')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluator', type=Path, help='Directory holding the sealed input and originals')
    args = parser.parse_args()
    registration_commit = read_json(EVIDENCE / 'results.json')['registration_commit']
    for name in ('registration.json', 'protocol.md', 'prompt.txt'):
        file = CASE / name
        pinned = subprocess.check_output(
            ['git', 'show', f'{registration_commit}:{file.relative_to(ROOT).as_posix()}'], cwd=ROOT)
        require(file.read_bytes() == pinned, f'Preregistration changed: {name}')
    plan = read_json(CASE / 'registration.json')
    verify_hashes(CASE, {'prompt.txt': plan['prompt_sha256']})
    verify_access(plan)
    states = verify_results(plan, args.evaluator)
    if args.evaluator:
        verify_cross_week_control(args.evaluator)
    checks = 'public receipts and original regrading' if args.evaluator else 'public receipts only'
    print(f'Week 9 verified ({checks}): {states}')


if __name__ == '__main__':
    main()
