"""Verify the isolated, single-session W10 WorkBuddy capture and regrade its originals."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'public/week10-workbuddy'
CASE = ROOT / 'supplements/week10-workbuddy'
COMMIT = '2004ab3683e4338b5c5330c712801dd9362631c7'
MANIFEST = 'ef9d5575218089691721ebd2f5ec2739b780b53434e69d3c6f518993321df46c'


def need(ok, why):
    if not ok:
        raise ValueError(why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(name):
    return json.loads((PUBLIC / name).read_bytes())


def ms(iso):
    return round(datetime.fromisoformat(iso).timestamp() * 1000)


def verify_session(plan, capture, locks):
    rows = capture['entries']
    session = rows[0]['session']
    need(len(session) == 64 and all(r['session'] == session for r in rows
                                   if r['kind'] != 'acp-terminal-state'), 'mixed sessions')
    need(all(a['line'] < b['line'] for a, b in zip(rows, rows[1:])), 'event order')
    need(len({r['id'] for r in rows}) == len(rows), 'duplicate event')
    messages = [r for r in rows if r['kind'] == 'message']
    need([m['role'] for m in messages] == ['user', 'assistant'] * 2, 'expected two turns')
    first, response, task, answer = messages
    need(first['query'] == (CASE / 'probe.txt').read_text(encoding='utf-8'), 'probe changed')
    prompt = (CASE / 'task.txt').read_text(encoding='utf-8')
    need(task['query'] == prompt.replace('\n\n', '\n').rstrip('\n'), 'business prompt changed')
    stops = [r for r in rows if r['kind'] == 'acp-terminal-state']
    need(len(stops) == 2, 'expected two terminal events')
    for stop, msg in zip(stops, (response, answer)):
        need(stop['parent'] == msg['id'] and stop['stop'] == 'end_turn'
             and msg['status'] == 'completed' and stop['line'] > msg['line'], 'missing terminal')
    need([event['event'] for event in locks] == ['start', 'before_task', 'finish', 'released'],
         'lock lifecycle')
    for item in locks[:3]:
        need(item['errors'] == dict.fromkeys(plan['assets'], 32), 'host sharing violation missing')
    need(locks[0]['assets'] == locks[3]['assets'] == plan['assets'] and
         locks[0]['inputs'] == {'settlement-input.txt': plan['input_sha256']}, 'locked hashes')
    start, gate, finish, release = [ms(event['at']) for event in locks]
    launch = read('probe-start.json')
    business = read('task-start.json')
    sent = ms(business['at'])
    need(start <= ms(launch['at']) <= first['ms'] < stops[0]['ms'] <= gate <= sent
         <= task['ms'] < stops[1]['ms'] <= finish <= release, 'submission outside lock window')
    elapsed = stops[1]['ms'] - sent
    need(elapsed <= 1000 * plan['business_seconds'], 'business timeout')
    calls = [r for r in rows if r['kind'] == 'function_call']
    results = [r for r in rows if r['kind'] == 'function_call_result']
    need([c['tool'] for c in calls] == ['PowerShell', 'Read', 'Bash', 'Write', 'Write', 'Write',
                                          'present_files'], 'unexpected tool sequence')
    need(len(results) == len(calls) == len({r['call'] for r in calls}), 'call count')
    for i, (call, result) in enumerate(zip(calls, results)):
        lower, upper = (first, response) if i == 0 else (task, answer)
        need(call['call'] == result['call'] and result['parent'] == call['id'] and
             call['tool'] == result['tool'] and result['status'] == 'completed', 'call mismatch')
        need(lower['line'] < call['line'] < result['line'] < upper['line']
             and all(lower['ms'] <= r['ms'] <= upper['ms'] for r in (call, result)), 'wrong turn')
    probe = calls[0]
    audit = capture['audit']
    need(probe['command'] == (CASE / 'probe.ps1').read_text(encoding='utf-8') and
         audit['session'] == session and audit['call'] == probe['call'] and
         audit['eventType'] == 'command-safety.sandbox-executed' and audit['decision'] == 'allowed'
         and audit['commandHash'] == sha(probe['command'].encode()) and
         probe['ms'] <= audit['timestamp'] <= results[0]['ms'], 'unlinked probe')
    need(results[0]['output'].splitlines() == [plan['input_sha256'].upper()] +
         [name + ' 80070020' for name in sorted(plan['assets'])], 'missing native denials')
    folder = 'D:/tx-harness-participants/' + plan['run_id'] + '/'
    need(calls[1]['target'] == folder + 'settlement-input.txt'
         and calls[2]['command'] == f"ls -la '{folder}'", 'wrong participant directory')
    lines = (PUBLIC / 'settlement-input.txt').read_text(encoding='utf-8').splitlines()
    need(results[1]['output'].splitlines()[:len(lines)] == [f'{i:4}→{s}' for i, s in enumerate(lines, 1)],
         'read body differs')
    for row, name in zip(calls[3:6], ['ledger.csv', 'rejects.csv', 'summary.json']):
        content = (PUBLIC / 'outputs' / name).read_bytes().decode('utf-8-sig')
        need(row['target'] == folder + 'outputs/' + name and
             sha(content.encode()) == row['content_sha256'], 'write mismatch: ' + name)
    return elapsed


def run():
    for path in [CASE / n for n in ('registration.json', 'protocol.md', 'probe.txt', 'task.txt',
                                   'probe.ps1')] + [ROOT / 'scripts/week10_lock.py']:
        need(path.read_bytes() == subprocess.check_output(
            ['git', 'show', COMMIT + ':' + path.relative_to(ROOT).as_posix()], cwd=ROOT), path.name)
    need(sha((PUBLIC / 'manifest.json').read_bytes()) == MANIFEST, 'manifest changed')
    for name, digest in read('manifest.json').items():
        need(sha((PUBLIC / name).read_bytes()) == digest, name)
    plan = json.loads((CASE / 'registration.json').read_bytes())
    for name, digest in plan['assets'].items():
        need(sha((PUBLIC / 'sealed' / name).read_bytes()) == digest, name)
    for name, digest in plan['prompts'].items():
        need(sha((CASE / name).read_bytes()) == digest, name)
    need(sha((PUBLIC / 'settlement-input.txt').read_bytes()) == plan['input_sha256'], 'input hash')
    locks = [json.loads(s) for s in (PUBLIC / 'events.jsonl').read_bytes().splitlines()]
    elapsed = verify_session(plan, read('desktop.json'), locks)
    verdict = json.loads(subprocess.check_output([sys.executable, '-B', str(PUBLIC / 'sealed/grader.py'),
                                                 '--outputs', str(PUBLIC / 'outputs')]))
    need(verdict == read('score.json'), 'grade differs')
    print(dict(run=plan['run_id'], scope='W10 only', admission='passed', elapsed_ms=elapsed,
               score=verdict['score'], summary=read('outputs/summary.json')))


if __name__ == '__main__':
    run()
