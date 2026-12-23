"""Offline demonstration only. Keep this out of the independent blind packet."""
import csv
from decimal import Decimal
from time import perf_counter

from audit_week10 import PUBLIC, run
from week9_defense import EVIDENCE, recompute, replays, table, read_json, require, verify_published_bytes


def expected(source):
    shops, orders = source.read_text(encoding='utf-8').split('[vendors]')[1].split('[orders]')
    vendors = list(csv.DictReader(shops.strip().splitlines()))
    return vendors, recompute(vendors, csv.DictReader(orders.strip().splitlines()))


def demo():
    start = perf_counter()
    run()
    _, (ledger, rejects, total) = expected(PUBLIC / 'settlement-input.txt')
    require(ledger == table(PUBLIC / 'outputs/ledger.csv') and
            rejects == table(PUBLIC / 'outputs/rejects.csv') and
            total == read_json(PUBLIC / 'outputs/summary.json'), 'W10 input recomputation differs')
    verify_published_bytes()
    shops, (ledger, rejects, total) = expected(EVIDENCE / 'participant-input/settlement-input.txt')
    files = EVIDENCE / 'originals/week9-settlement-yuanbao-r1/outputs'
    actual = table(files / 'ledger.csv')
    require(len(actual) == len(ledger) and table(files / 'rejects.csv') == rejects, 'inventory mismatch')
    print('W9 元宝，金额均为分。下表为 原件 → 按题面重算')
    for old, new in zip(actual, ledger):
        print(new['order_id'], '  '.join(f'{k} {old[k]} → {new[k]}' for k in new if old[k] != new[k])
              or '六个字段相符')
    last = ledger[-1]
    rate = next(int(v['fee_bps']) for v in shops if v['vendor_id'] == last['vendor_id'])
    net = int(last['gross_cents']) - int(last['refund_cents'])
    print(f'{net} × {rate} / 10000 = {Decimal(net*rate)/10000} → {last["fee_cents"]}')
    print('排除表逐行匹配', len(rejects), '笔。第 03 笔的首项原因', rejects[1]['reason'])
    summary = read_json(files / 'summary.json')
    for key, value in total.items():
        print(key, summary[key], '→', value)
    weights = read_json(EVIDENCE / 'grader-assets/rubric.json')['weights']
    checks = read_json(EVIDENCE / 'results.json')['results']['yuanbao']['local_replay']['checks']
    print('评分项', {key: w if checks[key] else 0 for key, w in weights.items()})
    replays(EVIDENCE / 'grader-assets', files, ledger, total)
    print(f'本机脚本执行 {perf_counter()-start:.2f} 秒，不计作现场答辩。')


if __name__ == '__main__':
    demo()
