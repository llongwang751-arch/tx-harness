"""Offline defense: derive expected values from the input, then regrade temporary copies."""
import csv
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_DOWN, ROUND_HALF_EVEN, ROUND_HALF_UP
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from audit_week9_settlement import CASE, EVIDENCE, ROOT, grade, read_json, require, verify_hashes
from week9_receipts import FOLLOWUP, dt, receipt, verify_plan, verify_published_bytes


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def recompute(vendors, orders):
    """Integer half-up for non-negative settlement amounts. No oracle or grader import."""
    shops = {v['vendor_id']: v for v in vendors}
    ledger, rejected = [], []
    for r in orders:
        gross, refund = int(r['gross_cents']), int(r['refund_cents'])
        shop = shops.get(r['vendor_id'])
        if r['currency'] != 'CNY':
            reason = 'unsupported_currency'
        elif r['state'] != 'settled':
            reason = 'not_settled'
        elif not shop:
            reason = 'unknown_vendor'
        elif shop['status'] != 'active':
            reason = 'vendor_paused'
        elif not (0 <= refund <= gross):
            reason = 'invalid_refund'
        else:
            net = gross - refund
            fee = (net * int(shop['fee_bps']) + 5000) // 10000
            ledger.append({k: r[k] for k in ('order_id', 'vendor_id', 'gross_cents', 'refund_cents')}
                          | dict(fee_cents=str(fee), payable_cents=str(net - fee)))
            continue
        rejected.append(dict(order_id=r['order_id'], reason=reason))
    totals = dict(eligible_count=len(ledger), rejected_count=len(rejected),
                  total_fee_cents=sum(int(r['fee_cents']) for r in ledger),
                  total_payable_cents=sum(int(r['payable_cents']) for r in ledger))
    return ledger, rejected, totals


def write_table(path, rows):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def replays(assets, outputs, ledger, summary):
    """Compare all four cases; each case starts with a fresh copy of the Yuanbao files."""
    rows = table(outputs / 'ledger.csv')
    old = read_json(outputs / 'summary.json')
    require(rows[:-1] == ledger[:-1] and rows[-1]['order_id'].endswith('-12'), 'Unexpected changed order')
    require(rows[-1] == ledger[-1] | dict(fee_cents='48', payable_cents='1892')
            and old == summary | dict(total_fee_cents=221, total_payable_cents=34464), 'Unexpected delta')
    for fix_row, fix_sum, label, expected in [
        (False, False, '原件', 50), (True, False, '只修明细', 65),
        (False, True, '只修汇总', 65), (True, True, '同步修正', 100)
    ]:
        with TemporaryDirectory() as folder:
            tmp = Path(folder) / 'outputs'
            shutil.copytree(outputs, tmp)
            if fix_row:
                write_table(tmp / 'ledger.csv', rows[:-1] + [ledger[-1]])
            if fix_sum:
                (tmp / 'summary.json').write_text(json.dumps(summary), encoding='utf-8')
            verdict = grade(assets, tmp)
        checks = verdict['checks']
        require(verdict['score'] == expected and checks['ledger_amounts'] == fix_row
                and checks['summary_exact'] == fix_sum
                and checks['internal_reconciliation'] == (fix_row == fix_sum), label)
        print(f"  {label}  {verdict['score']}/100    三表对账{'通过' if fix_row == fix_sum else '失败'}")


def rules():
    prompt = (FOLLOWUP / 'rounding-A.txt').read_text(encoding='utf-8')
    other = (FOLLOWUP / 'rounding-B.txt').read_text(encoding='utf-8')
    require(other.replace('若恰好半分，一律向上进一分，不取最近偶数。', '') == prompt,
            'A and B differ in more than one clause')
    data = list(csv.DictReader(prompt[prompt.index('id,gross,refund,bps'):].splitlines()))
    methods = [ROUND_HALF_UP, ROUND_HALF_EVEN, ROUND_HALF_DOWN, ROUND_DOWN]
    results = {}
    for row in data:
        net = int(row['gross']) - int(row['refund'])
        raw = Decimal(net * int(row['bps'])) / 10000
        results[row['id']] = (net, raw, [int(raw.quantize(Decimal('1'), rounding=m)) for m in methods])
    return results


def read_arm(arm, sample, plan, record):
    require(record['surface'] == '腾讯元宝网页版 / 专家模式' and record['source'] == 'visible_response'
            and record['arm'] == arm and record['prompt_sha256'] == plan['rounding'][arm],
            'Unexpected arm or surface')
    require(0 <= (dt(record['observed_at']) - dt(record['submitted_at'])).total_seconds() <= 180,
            'Invalid response window')
    rows = list(csv.reader(record['reply_text'].splitlines(), strict=True))
    require(rows[0] == ['id', 'fee', 'payable'] and [r[0] for r in rows[1:]] == list(sample),
            'Response CSV schema/order differs')
    amounts = {}
    for name, fee, payable in rows[1:]:
        require(int(fee) + int(payable) == sample[name][0], 'Unbalanced row: ' + name)
        amounts[name] = int(fee)
    return amounts


def compare_arms():
    plan = verify_plan()
    sample = rules()
    a, b = receipt('rounding-A'), receipt('rounding-B')
    require(a['visible_chat_url_sha256'] != b['visible_chat_url_sha256']
            and dt(a['observed_at']) < dt(b['submitted_at']), 'Expected sequential, distinct chats')
    results = [read_arm(k, sample, plan, r) for k, r in [('A', a), ('B', b)]]
    print('三、元宝专家模式两段回复与四种算法对照（单位为分）')
    print('   订单    原值  半入  半偶  半舍  截尾    A    B')
    for k, (_, raw, amounts) in sample.items():
        print(f'    {k}   {raw:6}', *(f'{v:4}' for v in amounts + [r[k] for r in results]))
    for label, fees in zip('AB', results):
        mismatches = [[k for k in sample if fees[k] != sample[k][2][i]] for i in range(4)]
        require(mismatches[0] == {'A': ['R8'], 'B': ['R5', 'R8']}[label] and all(mismatches),
                'Reported rounding findings changed')
        print(f'  {label} 组 {len(sample) - len(mismatches[0])}/{len(sample)}，错行 {", ".join(mismatches[0])}')


def run():
    verify_published_bytes()
    old = ROOT / 'supplements/week8-matched-settlement/inputs'
    old_files = ROOT / 'public/week8-matched-settlement/week8-settlement-20261205-codex-r1/outputs'
    ledger, rejects, total = recompute(table(old / 'vendors.csv'), table(old / 'orders.csv'))
    require(ledger == table(old_files / 'ledger.csv') and rejects == table(old_files / 'rejects.csv')
            and total == read_json(old_files / 'summary.json'), 'Week 8 mismatch')
    print('一、从输入重算 W8 Codex 三份原件')
    print('  W8-101  手续费', ledger[0]['fee_cents'], '分   应付', ledger[0]['payable_cents'], '分')
    print('  W8-103 ', next(r['reason'] for r in rejects if r['order_id'] == 'W8-103'))
    print(' ', total)
    plan = read_json(CASE / 'registration.json')
    assets = EVIDENCE / 'grader-assets'
    verify_hashes(assets, plan['grader_assets_sha256'])
    source = EVIDENCE / 'participant-input/settlement-input.txt'
    verify_hashes(source.parent, {source.name: plan['input_sha256']})
    vendors, orders = source.read_text(encoding='utf-8').split('[vendors]')[1].split('[orders]')
    ledger, rejects, total = recompute(csv.DictReader(vendors.strip().splitlines()),
                                      csv.DictReader(orders.strip().splitlines()))
    records = read_json(EVIDENCE / 'results.json')['results']
    print('二、W9 从商户费率和订单重算', total)
    for name, record in records.items():
        outputs = EVIDENCE / 'originals' / record['run_id'] / 'outputs'
        verify_hashes(outputs, record['outputs_sha256'])
        require(table(outputs / 'rejects.csv') == rejects, f'Rejection list differs: {name}')
        if name != 'yuanbao':
            require(table(outputs / 'ledger.csv') == ledger and read_json(outputs / 'summary.json') == total,
                    f'Unexpected business delta: {name}')
    print('  订单 12 的手续费应为', ledger[-1]['fee_cents'], '分   应付', ledger[-1]['payable_cents'], '分')
    outputs = EVIDENCE / 'originals' / records['yuanbao']['run_id'] / 'outputs'
    replays(assets, outputs, ledger, total)
    verify_hashes(outputs, records['yuanbao']['outputs_sha256'])
    compare_arms()


if __name__ == '__main__':
    run()
