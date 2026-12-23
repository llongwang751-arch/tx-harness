"""只读取指定盲核包的题目输入，打印逐笔计算过程和汇总，不评分。"""
import csv
import sys
from zipfile import ZipFile


def calculate(path):
    with ZipFile(path) as package:
        source = package.read("settlement-input.txt").decode("utf-8-sig")
    info, data = source.split("[vendors]")
    vendor_rows, order_rows = data.split("[orders]")
    settings = dict(line.split("：", 1) for line in info.strip().splitlines())
    priority = settings["排除原因优先级"].split(",")
    vendors = {v["vendor_id"]: v for v in csv.DictReader(vendor_rows.strip().splitlines())}
    accepted = rejected = fees = payments = 0
    print(settings["文件校验码"])
    for row in csv.DictReader(order_rows.strip().splitlines()):
        oid, vid = row["order_id"], row["vendor_id"]
        vendor = vendors.get(vid)
        gross, refund = int(row["gross_cents"]), int(row["refund_cents"])
        checks = {
            "unsupported_currency": row["currency"] != settings["币种"],
            "not_settled": row["state"] != "settled",
            "unknown_vendor": vendor is None,
            "vendor_paused": vendor is not None and vendor["status"] != "active",
            "invalid_refund": not 0 <= refund <= gross,
        }
        reason = next((key for key in priority if checks[key]), None)
        if reason:
            print(oid, vid, reason)
            rejected += 1
            continue
        base = gross - refund
        bps = int(vendor["fee_bps"])
        # 合法订单的基数和费率均非负，加半个分母再整除即可四舍五入。
        fee = (base * bps + 5000) // 10000
        payment = base - fee
        print(oid, vid, f"{gross}-{refund}={base}", f"{base}*{bps}/10000 -> {fee}", payment)
        accepted += 1
        fees += fee
        payments += payment
    print(dict(eligible_count=accepted, rejected_count=rejected,
               total_fee_cents=fees, total_payable_cents=payments))


if __name__ == "__main__":
    for path in sys.argv[1:]:
        print(path)
        calculate(path)
