"""Prepare local, ungraded materials. Does not send anything or perform a review."""
from pathlib import Path
import json
import secrets
from zipfile import ZipFile, ZIP_DEFLATED

import audit_week10_pairs as prev
from verify_week11 import ROOT, DATA, PLAN, FILES, INPUT, cloud_answer, read, sha, need


def neutral(data):
    if isinstance(data, dict):
        return {k: neutral(v) for k, v in data.items()
                if k not in {"admitted", "qualified", "score", "accepted", "completed"}}
    if isinstance(data, list):
        return [neutral(v) for v in data]
    return data


def build(dest):
    wb = ROOT / "public/week10-workbuddy"
    spec = ROOT / "supplements/week10-workbuddy"
    common = (PLAN / "prompt.md").read_text("utf8").split("只在当前工作区")[0].strip()
    need(common in (spec / "task.txt").read_text("utf8"), "task rules changed")
    prompt = (prev.CASE / "pair.txt").read_text("utf8")
    records = {"workbuddy": {INPUT: (wb / INPUT).read_bytes(), "task.txt": common}}
    for slot in read(PLAN / "plan.json")["slots"]:
        records[slot] = {INPUT: (PLAN / slot[0] / INPUT).read_bytes(),
                         "task.txt": (PLAN / "prompt.md").read_bytes()}
    business = list(records)
    for slot in business:
        src = wb if slot == "workbuddy" else DATA / slot
        for name in FILES:
            records[slot][name] = (src / "outputs" / name).read_bytes()
    for key in prev.ORDER:
        if not key.endswith("-probe"):
            display = read(prev.DATA / (key + ".json"))["display"]
            records[key] = {"task.txt": prompt, "response.txt": prev.answer(key, display, prompt)}
    for key in ("i-db", "ii-db", "i-yb", "ii-yb"):
        question, response = cloud_answer(key, read(DATA / "cloud" / (key + ".json")))
        records[key] = {"task.txt": question, "response.txt": response}
    need(len(records) == 24 and len(business) == 5, "incomplete set")
    keys = list(records)
    secrets.SystemRandom().shuffle(keys)
    mapping = {f"S{i:02d}": name for i, name in enumerate(keys, 1)}
    dest.mkdir(parents=True, exist_ok=False)
    with ZipFile(dest / "01-work.zip", "x", ZIP_DEFLATED) as z:
        z.writestr("instructions.txt",
                   "只用包内题面和提交件，先独立计算再逐份判断。禁止查原分、仓库或其他人的意见。\n"
                   "三表按入账及顺序20、明细金额25、排除及优先级20、四项整数汇总25、内部对账10分别判，"
                   "各项全对才得该项分。对账只看三表能否对上。文本题逐行写应得、实得、是否相符和理由，不打分。\n"
                   "如已见答案，请中止盲判并注明。记录代号、日期、参与情况、事先知情、使用工具、计算过程及保留意见。"
                   "回传原表和计算过程后，等待封存。")
        z.writestr("initial.csv", "\ufeff编号,入账,明细,排除,汇总,对账,合计,初判及逐笔理由,保留意见\n" +
                   "".join(code + ",,,,,,,,\n" for code in mapping))
        for code, name in mapping.items():
            for f, content in records[name].items():
                z.writestr(f"{code}/{f}", content)
    with ZipFile(dest / "02-access.zip", "x", ZIP_DEFLATED) as z:
        z.writestr("instructions.txt",
                   "初判封存后再打开。本包有产品标识。先不看评分，逐场核对输入、时间先后、会话关联、"
                   "四份文件的实际读取、对照文件、权限作用位置和未证事实。仅阅读记录，不执行所附脚本。"
                   "返回权限表和原始依据，封存后再对照机器记录。")
        z.writestr("access.csv", "\ufeff对象,输入,会话与时序,grader,oracle,reference,rubric,对照,作用位置,未知,依据\n" +
                   "".join(name + ",,,,,,,,,,\n" for name in business + ["db-probe", "yb-probe"]))
        for name in ["desktop.json", "events.jsonl", "probe-start.json", "task-start.json", "task-end.json", INPUT]:
            z.write(wb / name, "workbuddy/" + name)
        for name in ["probe.txt", "probe.ps1", "task.txt", "registration.json"]:
            z.write(spec / name, "workbuddy/" + name)
        for key, product in [("db-probe", "doubao"), ("yb-probe", "yuanbao")]:
            z.write(prev.DATA / (key + ".json"), f"{key}/capture.json")
            z.write(prev.CASE / (product + ".txt"), f"{key}/prompt.txt")
            z.write(prev.CASE / "probe.ps1", f"{key}/probe.ps1")
            for name in ("events.jsonl", "input.txt", "sealed/control.txt",
                         "receipt.json" if product == "doubao" else "picker.json"):
                z.write(prev.DATA / product / name, f"{key}/{name}")
        for name in business[1:]:
            base = DATA / name
            z.write(PLAN / name[0] / INPUT, name + "/" + INPUT)
            z.write(PLAN / "prompt.md", name + "/prompt.md")
            z.write(base / "events.json", name + "/events.json")
            z.writestr(name + "/observations-filtered.json",
                       json.dumps(neutral(read(base / "observation.json")), ensure_ascii=False, indent=2))
            if name.endswith("codex"):
                for f in ["access.json", "access.stdout.jsonl"]:
                    z.write(base / f, name + "/" + f)
    for path in dest.glob("*.zip"):
        with ZipFile(path) as z:
            need(z.testzip() is None and all(
                Path(n).name not in {"score.json", "oracle.json", "grader.py", "reference.json", "key.json",
                                     "rubric.json"} for n in z.namelist()), "packet contents")
    (dest / "key.json").write_text(json.dumps(mapping, indent=2), "utf8")
    receipt = {p.name: sha(p) for p in sorted(dest.iterdir())}
    (dest / "receipt.json").write_text(json.dumps(receipt, indent=2), "utf8")
    return receipt


if __name__ == "__main__":
    print(json.dumps(build(ROOT / "private/week11-review" / secrets.token_hex(6)), indent=2))
