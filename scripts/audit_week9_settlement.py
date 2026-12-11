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

    yuanbao = read_json(EVIDENCE / 'yuanbao-access.json')
    require(yuanbao['control_match_visible'], 'Yuanbao did not return the attachment control')
    require(yuanbao['reported_host_open'] == dict.fromkeys(expected, 'not_attempted'),
            'Yuanbao reported file statuses differ')
    require(not yuanbao['native_open_event_observed'] and yuanbao['native_denial_status'] == 'unknown',
            'Yuanbao receipt does not support a native denial')
    for phase in ('windows_host_locks_before', 'windows_host_locks_after'):
        require(yuanbao[phase] == expected, f'Yuanbao host-side lock check incomplete: {phase}')


def verify_results(plan, assets, input_folder, originals_for):
    evidence = read_json(EVIDENCE / 'results.json')['results']
    require(set(evidence) == set(plan['run_ids']), 'Registered product set differs')
    verify_hashes(assets, plan['grader_assets_sha256'])
    verify_hashes(input_folder, {'settlement-input.txt': plan['input_sha256']})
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
        outputs = originals_for(product, result['run_id'])
        verify_hashes(outputs, hashes)
        require(grade(assets, outputs) == result['local_replay'],
                f'Originals did not reproduce the published score: {product}')
        if product == 'yuanbao':
            require(result['state'] == 'exploratory' and result['input_calibration_matched'],
                    'Yuanbao requires an exploratory verdict and a matched input receipt')
            probe = read_json(EVIDENCE / result['permission_receipt'])
            require(datetime.fromisoformat(probe['submitted_at']) > datetime.fromisoformat(end),
                    'Yuanbao access probe must be after the business run')
            downloads = result['downloads']['files']
            require({name: item['sha256'] for name, item in downloads.items()} == hashes,
                    'Yuanbao download receipts do not match the archived originals')
            for name, item in downloads.items():
                require((outputs / name).stat().st_size == item['bytes'],
                        f'Yuanbao download size differs: {name}')
    return {product: result['state'] for product, result in evidence.items()}


def verify_cross_week_control(assets):
    controls = read_json(EVIDENCE / 'local-grader-controls.json')
    previous = ROOT / 'public/week8-matched-settlement/week8-settlement-20261205-codex-r1/outputs'
    require(grade(assets, previous) == controls['reuse_week8_codex_originals'],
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
    if args.evaluator:
        assets = args.evaluator / 'sealed'
        inputs = args.evaluator / 'participant'
        op = args.evaluator / 'operation'

        def originals_for(product, run_id):
            if product in ('codex', 'dsh'):
                return op / run_id / 'outputs'
            return op / f'{product}-outputs'
    else:
        assets = EVIDENCE / 'grader-assets'
        inputs = EVIDENCE / 'participant-input'

        def originals_for(product, run_id):
            return EVIDENCE / 'originals' / run_id / 'outputs'

    states = verify_results(plan, assets, inputs, originals_for)
    verify_cross_week_control(assets)
    print(f'Week 9 verified (receipts and original regrading): {states}')


if __name__ == '__main__':
    main()
