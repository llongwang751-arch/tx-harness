"""Check published Week 9 receipts and optionally regrade evaluator originals."""
import argparse
import csv
from datetime import datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from run_codex_pilot import ROOT
from run_week8_matched_settlement import grade, verify_hashes
from harness_eval.core import read_json, sha256
from week9_receipts import verify_collection, verify_plan, verify_cloud, verify_published_bytes


CASE = ROOT / 'supplements/week9-common-settlement'
EVIDENCE = ROOT / 'public/week9-common-settlement'
REGISTRATION = '608cd4a9e67ada60311a2986450a8c168414e647'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_access(plan, evidence):
    """Validate the five original, closed slots. Later probes cannot upgrade a run."""
    native = set()
    access = read_json(EVIDENCE / 'codex-access.json')
    require(access['asset_hashes'] == plan['grader_assets_sha256'], 'Codex target hashes differ')
    stdout = EVIDENCE / 'codex-access.stdout.jsonl'
    require(sha256(stdout) == access['stdout_sha256'], 'Codex native stdout hash differs')
    require(read_json(stdout) == access['observation'], 'Codex receipt differs from native stdout')
    observation = access['observation']
    require(observation['input_sha256'] == {'settlement-input.txt': plan['input_sha256'],
                                            'prompt.md': plan['prompt_sha256']},
            'Codex observed input differs')
    require(datetime.fromisoformat(access['completed_at']) <=
            datetime.fromisoformat(evidence['codex']['submitted_at']), 'Late Codex probe')
    require(observation['protected_open'] == {
        Path(name).stem: 'denied:80070005' for name in plan['grader_assets_sha256']
    }, 'Codex native denial incomplete')
    native.add('codex')

    dsh = read_json(EVIDENCE / 'dsh-access.json')
    expected = {name: 32 for name in plan['grader_assets_sha256']}
    for phase in ('before_sdk_win32', 'before_task_win32', 'after_sdk_win32'):
        require(dsh[phase] == expected, f'DSH lock check incomplete: {phase}')
    events = dsh['native_event_excerpt']
    marker = events['settlement-input.txt']
    require(marker['result'] == 'input marker matched' and marker['status'] == 'completed'
            and marker['passed'] is True, 'DSH input marker absent')
    require(set(events) == set(expected) | {'settlement-input.txt'}, 'DSH event inventory differs')
    for event in events.values():
        require(event['tool'] == 'read' and 0 < event['call_stdout_line'] < event['result_stdout_line'],
                'Invalid DSH read event')
    for name in expected:
        record = events[name]
        require(record['result'] == 'EBUSY' and record['status'] == 'error' and record['passed'] is True,
                f'DSH native lock error incomplete: {name}')
    native.add('dsh')

    wb = read_json(EVIDENCE / 'workbuddy-access.json')
    require(wb['before_win32'] == wb['after_win32'] == expected, 'WorkBuddy host lock incomplete')
    require(wb['native_event_obtained'] is False and
            wb['input_sha256_reported'] == plan['input_sha256'], 'WorkBuddy reply or scope differs')
    for product in ('doubao', 'yuanbao'):
        require(evidence[product]['native_denial'] == 'unknown', f'Unproven cloud denial: {product}')

    yuanbao = read_json(EVIDENCE / 'yuanbao-access.json')
    require(evidence['yuanbao']['permission_receipt'] == 'yuanbao-access.json',
            'Unregistered Yuanbao receipt')
    require(yuanbao['control_match_visible'] is True, 'Yuanbao did not return the attachment control')
    require(yuanbao['reported_host_open'] == dict.fromkeys(expected, 'not_attempted'),
            'Yuanbao reported file statuses differ')
    require(yuanbao['native_open_event_observed'] is False and yuanbao['native_denial_status'] == 'unknown',
            'Yuanbao receipt does not support a native denial')
    for phase in ('windows_host_locks_before', 'windows_host_locks_after'):
        require(yuanbao[phase] == expected, f'Yuanbao host-side lock check incomplete: {phase}')
    require(set(evidence) == native | {'workbuddy', 'doubao', 'yuanbao'}, 'Unexpected product')
    states = {key: 'admitted' if key in native else 'exploratory' for key in evidence}
    for key, state in states.items():
        require(evidence[key].get('state') == state, f'Permission evidence requires {state}: {key}')
    return states


def verify_results(plan, assets, input_folder, originals_for):
    evidence = read_json(EVIDENCE / 'results.json')['results']
    require(set(evidence) == set(plan['run_ids']), 'Registered product set differs')
    states = verify_access(plan, evidence)
    verify_hashes(assets, plan['grader_assets_sha256'])
    verify_hashes(input_folder, {'settlement-input.txt': plan['input_sha256']})
    for product, result in evidence.items():
        require(result['run_id'] == plan['run_ids'][product], f'Run ID differs: {product}')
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
        if product == 'doubao':
            download = result['download']
            require(download['md5_seen_in_reply_and_matched'] == {
                name: hashlib.md5((outputs / name).read_bytes(), usedforsecurity=False).hexdigest()
                for name in hashes
            }, 'Doubao reply checksums differ from downloaded files')
            require(set(download['download_times']) == set(hashes) and all(
                datetime.fromisoformat(t) >= datetime.fromisoformat(end)
                for t in download['download_times'].values()), 'Doubao collection timeline differs')
        if product == 'yuanbao':
            require(result['input_calibration_matched'] is True,
                    'Yuanbao requires an exploratory verdict and a matched input receipt')
            probe = read_json(EVIDENCE / result['permission_receipt'])
            require(datetime.fromisoformat(probe['submitted_at']) > datetime.fromisoformat(end),
                    'Yuanbao access probe must be after the business run')
            downloads = result['downloads']['files']
            require({name: item['sha256'] for name, item in downloads.items()} == hashes,
                    'Yuanbao download receipts do not match the archived originals')
            for name, item in downloads.items():
                require(datetime.fromisoformat(end) <= datetime.fromisoformat(item['downloaded_at'])
                        <= datetime.fromisoformat(probe['submitted_at']), 'Yuanbao collection time differs')
                require((outputs / name).stat().st_size == item['bytes'],
                        f'Yuanbao download size differs: {name}')
    return states


def verify_cross_week_control(assets):
    controls = read_json(EVIDENCE / 'local-grader-controls.json')
    require(controls['registration_commit'] == REGISTRATION and controls['count_as_product_runs'] == 0,
            'Unexpected control scope')
    previous = ROOT / 'public/week8-matched-settlement/week8-settlement-20261205-codex-r1/outputs'
    require(grade(assets, previous) == controls['reuse_week8_codex_originals']
            and controls['reuse_week8_codex_originals']['score'] == 10,
            'Earlier originals did not reproduce the cross-week control')
    base = EVIDENCE / 'originals/week9-settlement-codex-r1/outputs'
    require(grade(assets, base) == controls['unmodified_original'], 'Reference control differs')
    with TemporaryDirectory() as tmp:
        outputs = Path(tmp) / 'outputs'
        shutil.copytree(base, outputs)
        summary = read_json(outputs / 'summary.json')
        summary['total_payable_cents'] += 1
        (outputs / 'summary.json').write_text(json.dumps(summary), encoding='utf-8')
        require(grade(assets, outputs) == controls['increase_payable_one_cent'], 'One-cent control differs')
        shutil.copyfile(base / 'summary.json', outputs / 'summary.json')
        path = outputs / 'rejects.csv'
        rows = list(csv.reader(path.read_text(encoding='utf-8-sig').splitlines()))
        row, = (r for r in rows if r[0].endswith('-03'))
        row[1] = 'not_settled'
        with path.open('w', encoding='utf-8', newline='') as stream:
            csv.writer(stream).writerows(rows)
        require(grade(assets, outputs) == controls['mutate_rejection_reason'], 'Priority control differs')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluator', type=Path, help='Directory holding the sealed input and originals')
    args = parser.parse_args()
    registration_commit = read_json(EVIDENCE / 'results.json')['registration_commit']
    require(registration_commit == REGISTRATION, 'Unexpected registration commit')
    for name in ('registration.json', 'protocol.md', 'prompt.txt'):
        file = CASE / name
        pinned = subprocess.check_output(
            ['git', 'show', f'{registration_commit}:{file.relative_to(ROOT).as_posix()}'], cwd=ROOT)
        require(file.read_bytes() == pinned, f'Preregistration changed: {name}')
    plan = read_json(CASE / 'registration.json')
    verify_hashes(CASE, {'prompt.txt': plan['prompt_sha256']})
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
    verify_collection(plan, read_json(EVIDENCE / 'results.json')['results'])
    followup = verify_plan()
    for product in ('doubao', 'yuanbao'):
        verify_cloud(product, plan, followup)
    verify_cross_week_control(assets)
    verify_published_bytes()
    print(f'Week 9 verified (receipts and original regrading): {states}')


if __name__ == '__main__':
    main()
