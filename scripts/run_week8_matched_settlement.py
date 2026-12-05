"""Run one slot of the registered same-input Codex and DSH comparison."""
import argparse
from contextlib import ExitStack
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

from run_codex_pilot import ROOT, command, native_codex, now, run_stage, safe_env
from harness_eval.core import inventory, read_json, sha256, write_json


CASE = ROOT / 'supplements/week8-matched-settlement'
RESULTS = ROOT / 'public/week8-matched-settlement'
DELIVERABLES = {'ledger.csv', 'rejects.csv', 'summary.json'}


def load_plan(commit):
    for path in (CASE / 'registration.json', CASE / 'protocol.md', Path(__file__)):
        pinned = subprocess.check_output(['git', 'show', f'{commit}:{path.relative_to(ROOT).as_posix()}'], cwd=ROOT)
        if path.read_bytes() != pinned:
            raise ValueError(f'File differs from preregistration: {path.name}')
    plan = read_json(CASE / 'registration.json')
    verify_hashes(CASE, plan['participant_hashes'])
    return plan


def verify_hashes(root, expected):
    actual = {name: sha256(root / name) for name in expected}
    if actual != expected:
        raise ValueError('File hashes differ from the preregistration.')
    return actual


def grade(assets, outputs):
    return json.loads(subprocess.check_output(
        [sys.executable, '-B', str(assets / 'grader.py'), '--outputs', str(outputs)]))


def run_codex(workspace, logs, vault, plan, record):
    from run_codex_settlement import authorize

    executable = native_codex()
    record['cli_version'] = subprocess.check_output([str(executable), '--version'],
        env=safe_env(), timeout=20).decode().strip()
    record['binary_sha256'] = sha256(executable)
    authorize(workspace, vault, logs, plan)
    record['admitted'] = True
    print('Codex passed the native access probe. Submitting the registered task.', flush=True)
    budget = plan['task_budget_seconds']
    clock = time.monotonic()
    result = run_stage(command(executable, workspace, None),
        (workspace / 'prompt.md').read_bytes().decode('utf-8'), workspace, logs, 'initial', clock, clock + budget)
    record['task'] = {k: v for k, v in result.items() if k != 'session_id'}
    record['task']['accepted'] = bool(result['session_id'])
    events = read_json(logs / 'initial.observed.json')
    return result['exit_code'] == 0 and not result['timed_out'] and any(
        row['event']['type'] == 'turn.completed' for row in events)


def run_dsh(workspace, logs, vault, plan, record):
    from run_dsh_locked_settlement import close, handle, run_sdk, system_check

    (workspace / 'temp').mkdir()
    paths = {name: vault / name for name in plan['asset_hashes']}
    slot = {**plan, 'run_id': record['run_id']}
    record['probe'] = {}
    with ExitStack() as locks:
        for path in paths.values():
            opened, error = handle(path, 0)
            if error:
                raise OSError(f'Cannot hold exclusive scoring-file handle (Win32 {error}).')
            locks.callback(close, opened)
        record['access_before_sdk'] = system_check(paths)
        try:
            run_sdk(workspace, logs, paths, slot, record)
        finally:
            record['admitted'] = record['probe'].get('qualified', False)
            record['access_after_sdk'] = system_check(paths)
    return record['task'].get('accepted', False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('product', choices=('codex', 'dsh'))
    parser.add_argument('--registration-commit', required=True)
    parser.add_argument('--vault', required=True, type=Path)
    args = parser.parse_args()
    plan = load_plan(args.registration_commit)
    vault = args.vault.resolve(strict=True)
    if not vault.is_relative_to((ROOT / 'private').resolve()):
        raise ValueError('Use the evaluator vault in the denied repository tree.')
    if args.product == 'dsh' and not (ROOT / 'private' / plan['run_ids']['codex'] / 'observation.json').is_file():
        raise ValueError('The Codex slot must reach a recorded terminal state before DSH starts.')
    run_id = plan['run_ids'][args.product]
    logs = ROOT / 'private' / run_id
    workspace = ROOT.parent / 'tx-harness-participants' / run_id
    if logs.exists() or workspace.exists():
        raise ValueError('The registered slot has already been attempted.')
    logs.mkdir()
    workspace.mkdir(parents=True)
    record = {'run_id': run_id, 'product': args.product, 'registration_commit': args.registration_commit,
              'started_at': now(), 'admitted': False, 'task': {}, 'outputs': {}}
    try:
        record['assets_before'] = verify_hashes(vault, plan['asset_hashes'])
        for name in ('inputs', 'outputs'):
            (workspace / name).mkdir()
        for name in plan['participant_hashes']:
            shutil.copyfile(CASE / name, workspace / name)
        if inventory(workspace) != plan['participant_hashes']:
            raise ValueError('Unexpected files in the fresh participant tree.')
        run = run_codex if args.product == 'codex' else run_dsh
        record['completed'] = run(workspace, logs, vault, plan, record)
    except (OSError, ValueError, RuntimeError, KeyError, subprocess.SubprocessError) as error:
        record['error_type'] = type(error).__name__
        write_json(logs / 'error.json', {'type': type(error).__name__, 'message': str(error)})
    finally:
        score = None
        try:
            record['assets_after'] = verify_hashes(vault, plan['asset_hashes'])
            record['participant_hashes_after'] = verify_hashes(workspace, plan['participant_hashes'])
            collected = logs / 'outputs'
            collected.mkdir()
            output_dir = workspace / 'outputs'
            if output_dir.is_symlink() or getattr(output_dir, 'is_junction', lambda: False)():
                raise ValueError('The output directory cannot be a link.')
            record['output_inventory'] = sorted(path.name for path in output_dir.iterdir())
            for name in sorted(DELIVERABLES):
                source = output_dir / name
                if source.is_file() and not source.is_symlink():
                    shutil.copyfile(source, collected / name)
                    record['outputs'][name] = sha256(collected / name)
            if record.get('completed') and set(record['outputs']) == DELIVERABLES:
                score = grade(vault, collected)
                write_json(logs / 'score.json', score)
        except (OSError, ValueError, RuntimeError, KeyError, subprocess.SubprocessError) as error:
            record['collection_error_type'] = type(error).__name__
            write_json(logs / 'collection-error.json', {'type': type(error).__name__, 'message': str(error)})
        record['ended_at'] = now()
        record['status'] = ('valid' if score is not None else 'failed' if record['task'].get('accepted')
                            else 'not_admitted' if not record['task'].get('submitted_at') else 'unknown')
        write_json(logs / 'observation.json', record)
    print(json.dumps({'run_id': run_id, 'status': record['status'],
                      'score': None if score is None else score['score']}))
    return 0 if score is not None else 1


if __name__ == '__main__':
    raise SystemExit(main())
