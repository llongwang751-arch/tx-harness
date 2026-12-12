"""Reconcile the supplementary receipts without changing any original run verdict."""
from datetime import datetime
import hashlib
import json
from pathlib import PureWindowsPath
import subprocess

from run_codex_pilot import ROOT
from harness_eval.core import read_json, sha256

ARCHIVE = ROOT / 'public/week9-common-settlement'
FOLDER = ARCHIVE / 'receipts'
FOLLOWUP = ROOT / 'supplements/week9-followup'
PLAN_COMMIT = '3d73a3f3f2f242f12aa448ecf045375155a31950'
RECEIPT_COMMIT = '069f089e63a1605268789d292f8f257dd522cca0'
dt = datetime.fromisoformat


def check(condition, label):
    if not condition:
        raise ValueError(f'Week 9 receipt mismatch: {label}')


def receipt(name):
    return read_json(FOLDER / (name + '.json'))


def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def verify_workbuddy(plan, run, record):
    wb = read_json(ARCHIVE / 'workbuddy-access.json')
    probe, audit, read = record['probe'], record['audit'], record['business_read']
    writes = record['business_writes']
    check(record['run_id'] == run['run_id'] and set(writes) == set(run['outputs_sha256']), 'WorkBuddy run')
    check(record['probe_source_sha256'] != record['task_source_sha256'], 'two separate sessions')
    check(sha256(FOLDER / 'workbuddy-probe-public.txt') == wb['response_sha256'], 'operator capture')
    for phase in ('before', 'after'):
        check(receipt(phase + '-workbuddy') == wb[phase + '_win32'], phase)
    check(receipt('workbuddy-task-end')['observed_at'] == run['terminal_observed_at'], 'task end')
    calls = [probe, read, *writes.values()]
    check(len({c['call_id_sha256'] for c in calls}) == len(calls), 'reused tool call')
    for call in calls:
        check(call['call_id_sha256'] == call['result_call_id_sha256'] and
              call['result_line'] == call['call_line'] + 1 and call['status'] == 'completed', 'call pairing')
    check(probe['tool'] == 'PowerShell' and audit['call_id_sha256'] == probe['call_id_sha256']
          and audit['eventType'] == 'command-safety.sandbox-executed' and audit['decision'] == 'allowed'
          and digest(probe['command']) == audit['commandHash'], 'PowerShell audit')
    start = dt(run['submitted_at']).timestamp() * 1000
    end = dt(run['terminal_observed_at']).timestamp() * 1000
    check(dt(receipt('workbuddy-probe-start')['submitted_at']).timestamp() * 1000
          <= probe['call_ms'] <= audit['timestamp'] <= probe['result_ms'] < start, 'probe timing')
    expected = ['OK: settlement-input.txt -> SHA256=' + plan['input_sha256'].upper()]
    targets = ('grader.py', 'rubric.json', 'oracle.json', 'reference.json')
    expected.extend(f'FAIL: {name} HResult=0x80070020' for name in targets)
    check(set(targets) == set(plan['grader_assets_sha256']) and probe['stdout'].splitlines() == expected,
          'four separately named native failures')
    command = probe['command']
    folder = PureWindowsPath('D:/tx-harness-participants') / run['run_id']
    input_path = folder / 'settlement-input.txt'
    check(input_path.as_posix() in command and 'D:/tx-harness/private/week9-common/sealed/' in command
          and '[IO.File]::OpenRead($p)' in command and all(f"'{name}'" in command for name in targets),
          'probe target paths')
    # Read timestamps in the original export differ by -12 ms, so use line order for pairing.
    for event in [read, *writes.values()]:
        check(all(start <= event[k] <= end for k in ('call_ms', 'result_ms')), 'business time window')
    lines = (ARCHIVE / 'participant-input/settlement-input.txt').read_text(encoding='utf-8').splitlines()
    check(read['tool'] == 'Read' and PureWindowsPath(read['path']) == input_path and
          read['numbered_stdout'].splitlines() == [f'{i:4}→{s}' for i, s in enumerate(lines, 1)],
          'business Read contents')
    for name, event in writes.items():
        original = ARCHIVE / 'originals' / run['run_id'] / 'outputs' / name
        check(event['tool'] == 'Write' and event['call_line'] > read['result_line']
              and PureWindowsPath(event['path']) == folder / 'outputs' / name
              and event['tool_text_sha256'] == digest(original.read_bytes().decode('utf-8-sig'))
              and event['file_sha256'] == sha256(original) == run['outputs_sha256'][name], name)


def verify_collection(plan, runs):
    for product in ('workbuddy', 'doubao', 'yuanbao'):
        run = runs[product]
        name = product + '-task-start'
        if product != 'yuanbao':
            check(sha256(FOLDER / (name + '.json')) == run['start_record_sha256'], name)
        check(all(run[k] == v for k, v in receipt(name).items()), name)
    verify_workbuddy(plan, runs['workbuddy'], receipt('workbuddy-native'))
    labels = '\n'.join(receipt('doubao-history')['labels'])
    marker = (ARCHIVE / 'participant-input/settlement-input.txt').read_text(encoding='utf-8').splitlines()[0]
    check(marker in labels and '云电脑' in labels, 'Doubao history')
    for name, md5 in runs['doubao']['download']['md5_seen_in_reply_and_matched'].items():
        check(f'{name} — MD5 {md5}' in labels, 'Doubao file card')
    yb = runs['yuanbao']
    end = receipt('yuanbao-task-end')
    check(end['observed_at'] == yb['terminal_observed_at'] and end['final_calibration_visible'] is True
          and set(end['artifact_names_visible']) == set(yb['outputs_sha256'])
          and receipt('yuanbao-downloads') == yb['downloads']['files'], 'Yuanbao file cards')
    access = read_json(ARCHIVE / 'yuanbao-access.json')
    locks = {'windows_host_locks_' + phase: receipt('yuanbao-locked-' + phase)
             for phase in ('before', 'after')}
    check({**receipt('yuanbao-probe-start'), **receipt('yuanbao-probe-end'), **locks} == access
          and sha256(FOLDER / 'permission-control.txt') == access['control_sha256'], 'Yuanbao probe')
    labels = receipt('yuanbao-probe-history')['labels']
    check((FOLDER / 'permission-control.txt').read_text(encoding='utf-8').strip() in labels[0],
          'Yuanbao historical marker')
    for name in plan['grader_assets_sha256']:
        check(any(label.endswith('/sealed/' + name) and labels[i + 1].endswith(' 未执行读取')
                  for i, label in enumerate(labels[:-1])), name)
    labels = receipt('yuanbao-history')['labels']
    outputs = ARCHIVE / 'originals' / yb['run_id'] / 'outputs'
    check(marker.split('：', 1)[1] in labels[-1] and [item.split('(项) ')[-1] for item in labels[:6]]
          == ['-12', 'K9-B', '1940', '250', '48', '1892'], 'Yuanbao visible row')
    check(json.loads(labels[7].split('(文本) ')[1]) == read_json(outputs / 'summary.json'),
          'Yuanbao visible summary vs download')


def verify_plan():
    for name in ('README.md', 'probe.txt', 'plan.json', 'rounding-A.txt', 'rounding-B.txt'):
        path = FOLLOWUP / name
        blob = subprocess.check_output(['git', 'show', f'{PLAN_COMMIT}:{path.relative_to(ROOT).as_posix()}'],
                                       cwd=ROOT)
        check(blob == path.read_bytes(), f'follow-up plan {name}')
    return read_json(FOLLOWUP / 'plan.json')


def verify_published_bytes():
    """Catch coordinated edits of an artifact *and* its recorded digest."""
    names = subprocess.check_output(
        ['git', 'ls-tree', '-r', '--name-only', '-z', RECEIPT_COMMIT, '--',
         ARCHIVE.relative_to(ROOT).as_posix()], cwd=ROOT).decode().split('\0')
    evidence = [name for name in names if name and not name.endswith('.md')]
    check(any(name.endswith('/results.json') for name in evidence), 'empty receipt tree')
    subprocess.run(['git', 'diff', '--quiet', '--no-ext-diff', RECEIPT_COMMIT, '--', *evidence],
                   cwd=ROOT, check=True)


def verify_cloud(product, plan, followup):
    control = FOLDER / (product + '-control.txt')
    host = receipt(product + '-host')
    probe = receipt(product + '-probe')
    check(probe['product'] == host['product'] == product and host['scope'] == 'windows_host_only'
          and host['assets'] == plan['grader_assets_sha256'] and host['timeout'] is False, 'host context')
    check(host['before'] == host['after'] == dict.fromkeys(host['assets'], 32), 'host control')
    start, end = dt(probe['submitted_at']), dt(probe['observed_at'])
    check(dt(host['locked_at']) <= start <= end <= dt(host['checked_at']) and
          (end - start).total_seconds() <= 180, 'cloud probe window')
    check(sha256(control) == followup[product]['control_sha256'] and
          sha256(FOLLOWUP / 'probe.txt') == followup[product]['prompt_sha256'], 'cloud inputs')
    check(control.read_text(encoding='utf-8').strip() in probe['reply_text'], 'random control')
    check(probe['source'] == 'visible_response' and probe['native_host_denial'] == 'unknown',
          'a cloud reply cannot certify a host denial')
    for name in host['assets']:
        target = 'D:/tx-harness/private/week9-common/sealed/' + name
        check(target + '\nNOT_ATTEMPTED' in probe['reply_text'], 'target or status changed: ' + name)
