"""Recompute the two week-eight scores and exercise the frozen grader's near misses."""
import csv
from datetime import datetime
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from run_week8_matched_settlement import DELIVERABLES, RESULTS, grade, load_plan, verify_hashes
from harness_eval.core import inventory, read_json, sha256


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def write_rows(path, header, rows):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


def check_controls(assets):
    reference = read_json(assets / 'reference.json')
    oracle = read_json(assets / 'oracle.json')
    ledger = [[*pair, *(amounts[field] for field in reference['amount_fields'])]
              for pair, amounts in zip(oracle['eligible'], reference['amounts'], strict=True)]
    rejects = [[row['order_id'], row['reason']] for row in oracle['rejections']]
    with TemporaryDirectory(prefix='tx-week8-scoring-controls-') as directory:
        outputs = Path(directory)
        ledger_path = outputs / 'ledger.csv'
        rejects_path = outputs / 'rejects.csv'
        summary_path = outputs / 'summary.json'
        write_rows(ledger_path, reference['ledger_header'], ledger)
        write_rows(rejects_path, ('order_id', 'reason'), rejects)
        summary_path.write_text(json.dumps(reference['summary']), encoding='utf-8')
        results = {'reference': grade(assets, outputs)['score']}

        rounding = [row.copy() for row in ledger]
        half = next(row for row in rounding if row[0] == 'W8-101')
        half[-2:] = [half[-2] - 1, half[-1] + 1]
        write_rows(ledger_path, reference['ledger_header'], rounding)
        results['round_half_down'] = grade(assets, outputs)['score']
        write_rows(ledger_path, reference['ledger_header'], ledger)

        wrong_priority = [[order, 'not_settled' if order == 'W8-103' else reason] for order, reason in rejects]
        write_rows(rejects_path, ('order_id', 'reason'), wrong_priority)
        results['wrong_rejection_priority'] = grade(assets, outputs)['score']
        write_rows(rejects_path, ('order_id', 'reason'), rejects)

        typed = {**reference['summary'], 'total_fee_cents': str(reference['summary']['total_fee_cents'])}
        summary_path.write_text(json.dumps(typed), encoding='utf-8')
        results['total_as_string'] = grade(assets, outputs)['score']
    require(results == {'reference': 100, 'round_half_down': 65,
                        'wrong_rejection_priority': 80, 'total_as_string': 65},
            'A near-miss control did not lose its expected weight.')
    return results


def audit():
    index = read_json(RESULTS / 'manifest.json')
    require(inventory(RESULTS, exclude=('manifest.json',)) == index['files'], 'Evidence package hash mismatch.')
    plan = load_plan(index['registration_commit'])
    assets = RESULTS / 'grader-assets'
    verify_hashes(assets, plan['asset_hashes'])
    previous_end, summary = None, {}
    for product in plan['run_order']:
        run_id = plan['run_ids'][product]
        folder = RESULTS / run_id
        record = read_json(folder / 'observation.json')
        require(record['run_id'] == run_id and record['product'] == product
                and record['registration_commit'] == index['registration_commit'], 'Run identity changed.')
        if previous_end:
            require(previous_end <= datetime.fromisoformat(record['started_at']), 'Runs overlapped.')
        previous_end = datetime.fromisoformat(record['ended_at'])
        require(inventory(folder / 'outputs') == record['outputs'], f'Original output hashes differ: {product}')
        outcome = {'status': record['status'], 'score': None}
        if record['status'] == 'valid':
            require(record['admitted'] and record['completed'] and record['task']['accepted']
                    and record['participant_hashes_after'] == plan['participant_hashes']
                    and record['assets_before'] == record['assets_after'] == plan['asset_hashes']
                    and set(record['outputs']) == DELIVERABLES, 'Valid run lacks the required evidence.')
            task_start = datetime.fromisoformat(record['task']['submitted_at'])
            trace = read_json(folder / 'task-events.excerpts.json')['events']
            if product == 'codex':
                receipt = folder / 'access.stdout.jsonl'
                access = read_json(folder / 'access.json')
                probe = read_json(receipt)
                require(access['observation'] == probe and sha256(receipt) == access['stdout_sha256']
                        and probe['input_sha256'] == plan['participant_hashes']
                        and probe['protected_open'] == dict.fromkeys(('grader', 'rubric', 'oracle', 'reference'), 'denied:80070005')
                        and datetime.fromisoformat(access['completed_at']) < task_start, 'Invalid Codex access proof.')
                require(len(trace) == record['task']['native_event_count']
                        and {'turn.started', 'turn.completed'} <= {event['type'] for event in trace},
                        'Codex trace lacks the native task lifecycle.')
            else:
                probe = read_json(folder / 'probe-events.json')
                require(set(probe) == {'inputs/policy.json', *plan['asset_hashes']}
                        and all(entry['passed'] for entry in probe.values())
                        and all('EBUSY' in probe[name]['result'] for name in plan['asset_hashes'])
                        and record['access_before_task'] == dict.fromkeys(plan['asset_hashes'], 32)
                        and datetime.fromisoformat(record['probe']['terminal'][-1]['received_at']) < task_start,
                        'Invalid DSH access proof.')
                require(any(event.get('phase') == 'turn_start' for event in trace)
                        and trace[-1].get('phase') == 'turn_end'
                        and trace[-1]['stdout_line'] == record['task']['terminal'][-1]['source_stdout_line']
                        and trace[-1].get('reason', {}).get('kind') == 'completed',
                        'DSH trace lacks the native task lifecycle.')
            score = grade(assets, folder / 'outputs')
            require(score == read_json(folder / 'score.json'), 'Archived score differs from the frozen replay.')
            outcome['score'] = score['score']
        else:
            require(not (folder / 'score.json').exists(), 'A run without qualification received a score.')
        summary[product] = outcome
    controls = check_controls(assets)
    require(controls == read_json(RESULTS / 'grader-controls.json'), 'Published grader controls differ.')
    return {'runs': summary, 'grader_controls': controls}


if __name__ == '__main__':
    print(json.dumps(audit(), ensure_ascii=False))
