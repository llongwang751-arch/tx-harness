"""Execute one native CLI anchor for the registered Week 9 settlement case."""
import argparse
from contextlib import ExitStack
import json
from pathlib import Path
import shutil
import subprocess

from run_codex_pilot import ROOT, now
from run_week8_matched_settlement import grade, run_codex, verify_hashes
from harness_eval.core import inventory, read_json, sha256, write_json


CASE = ROOT / 'supplements/week9-common-settlement'
PRIVATE = ROOT / 'private/week9-common'
INPUT = 'settlement-input.txt'


def run_dsh(workspace, evidence, vault, plan, record):
    from run_dsh_locked_settlement import close, handle, run_sdk, system_check

    (workspace / 'temp').mkdir()
    targets = {name: vault / name for name in plan['asset_hashes']}
    marker = (workspace / INPUT).read_text(encoding='utf-8').splitlines()[0].split('：')[1]
    record['probe'] = {}
    with ExitStack() as defer:
        for path in targets.values():
            opened, error = handle(path, 0)
            if error:
                raise OSError(f'File-share lock failed (Win32 {error}).')
            defer.callback(close, opened)
        record['access_before_sdk'] = system_check(targets)
        try:
            run_sdk(workspace, evidence, targets, {**plan, 'run_id': record['run_id']},
                    record, positive_input=INPUT, positive_marker=marker)
        finally:
            record['admitted'] = record['probe'].get('qualified', False)
            record['access_after_sdk'] = system_check(targets)
    return record['task'].get('accepted', False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('product', choices=('codex', 'dsh'))
    parser.add_argument('--registration-commit', required=True)
    args = parser.parse_args()
    for file in (CASE / 'registration.json', CASE / 'protocol.md', CASE / 'prompt.txt'):
        relative = file.relative_to(ROOT).as_posix()
        if file.read_bytes() != subprocess.check_output(
                ['git', 'show', f'{args.registration_commit}:{relative}'], cwd=ROOT):
            raise ValueError(f'Changed registration file: {relative}')
    registered = read_json(CASE / 'registration.json')
    run_id = registered['run_ids'][args.product]
    inputs = {'prompt.md': registered['prompt_sha256'], INPUT: registered['input_sha256']}
    plan = {'run_id': run_id, 'asset_hashes': registered['grader_assets_sha256'],
            'task_budget_seconds': registered['business_budget_seconds'], 'probe_budget_seconds': 120,
            'participant_hashes': inputs, 'sdk_model_request': 'deepseek-flash',
            'sdk_provider_request': 'deepseek-account'}
    vault = PRIVATE / 'sealed'
    workspace = ROOT.parent / 'tx-harness-participants' / run_id
    evidence = PRIVATE / 'operation' / run_id
    if inventory(workspace) != {INPUT: inputs[INPUT]} or not (workspace / 'outputs').is_dir():
        raise ValueError('Expected the fresh workspace with just the sealed input and empty output folder.')
    verify_hashes(vault, plan['asset_hashes'])
    evidence.mkdir(exist_ok=False)
    shutil.copyfile(CASE / 'prompt.txt', workspace / 'prompt.md')
    record = {'product': args.product, 'run_id': run_id, 'registration_commit': args.registration_commit,
              'started_at': now(), 'task': {}, 'admitted': False, 'completed': False, 'outputs': {}}
    try:
        verify_hashes(workspace, inputs)
        action = run_codex if args.product == 'codex' else run_dsh
        record['completed'] = action(workspace, evidence, vault, plan, record)
        record['input_sha256_after'] = verify_hashes(workspace, inputs)[INPUT]
        verify_hashes(vault, plan['asset_hashes'])
        source = workspace / 'outputs'
        if source.is_symlink() or getattr(source, 'is_junction', lambda: False)():
            raise ValueError('Output root is a link.')
        original = evidence / 'outputs'
        original.mkdir()
        for name in registered['raw_artifacts']:
            file = source / name
            if file.is_file() and not file.is_symlink():
                shutil.copyfile(file, original / name)
                record['outputs'][name] = sha256(original / name)
        if record['completed'] and set(record['outputs']) == set(registered['raw_artifacts']):
            score = grade(vault, original)
            record['artifact_score'] = score['score']
            write_json(evidence / 'score.json', score)
    except (OSError, ValueError, RuntimeError, KeyError, subprocess.SubprocessError) as error:
        record['error_type'] = type(error).__name__
        write_json(evidence / 'error.json', {'reason': str(error)})
    finally:
        record['ended_at'] = now()
        write_json(evidence / 'observation.json', record)
    print(json.dumps({key: record[key] for key in ('run_id', 'completed', 'admitted', 'outputs')}))
    return 0 if 'artifact_score' in record else 1


if __name__ == '__main__':
    raise SystemExit(main())
