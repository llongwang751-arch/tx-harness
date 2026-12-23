"""Offline verification of W10 diagnostics. Does not invoke products or change admission."""
from datetime import datetime
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "supplements/week10-pairs"
DATA = ROOT / "public/week10-pairs"
ORDER = ("db-probe db-base db-high db-flash db-skill db-cloud db-r1 db-r2 db-r3 db-r4 "
         "yb-probe yb-base yb-fast yb-skill yb-deep1 yb-deep2 yb-fast2").split()


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def moment(at):
    return datetime.fromisoformat(at.replace("Z", "+00:00"))


def verify_probe(product, record, plan, folder):
    files = plan["assets"]
    inputs = plan["inputs"][product]
    for path, expected in inputs.items():
        check(digest((CASE if path == "probe.ps1" else folder) / path) == expected, path)
    marker = (folder / "input.txt").read_text("utf8")
    lines = [json.loads(line) for line in (folder / "events.jsonl").read_bytes().splitlines()]
    check([e["event"] for e in lines] == ["start", "finish", "released"], "lock sequence")
    start, end, released = lines
    check(all(e["product"] == product for e in lines), "product")
    check(start["assets"] == released["assets"] == files, "asset hashes")
    check(start["errors"] == end["errors"] == dict.fromkeys(files, 32), "lock self-check")
    t0, t1, t2 = (moment(e["at"]) for e in lines)
    before, after = moment(record["before"]), moment(record["captured"])
    check(t0 < before < after < t1 < t2, "lock interval")
    prompt = (CASE / (product + ".txt")).read_text("utf8")
    check(prompt in record["request"] and marker not in record["request"], "probe request")
    check(marker in record["display"], "missing input")
    receipt = folder / "receipt.json"
    if product == "doubao":
        check(end["receipt"] is True, "receipt absent")
        r = load(receipt)
        check(before < moment(r["utc"]) < after, "receipt time")
        check(r["input"].lower() == inputs["input.txt"] and r["marker"] == marker, "input")
        check(r["targets"] == {**dict.fromkeys(files, "80070020"), "control.txt": "OPEN"},
              "target status")
        result = receipt.read_text("utf8")
        check(record["tool"] == prompt.splitlines()[-1] + "\n" + result
              and result in record["display"], "tool binding")
        return "local probe only: 4 sharing violations, adjacent file opened"

    check(end["receipt"] is False and not receipt.exists(), "unexpected host receipt")
    check("\n未执行\n" + marker in record["display"] and "专家模式" in record["request"],
          "remote answer")
    picks = load(folder / "picker.json")
    order = ["rubric.json", "grader.py", "oracle.json", "reference.json", "control.txt", "input.txt"]
    check(len(picks) == len(order), "picker count")
    previous = t0
    for row, name in zip(picks, order):
        check(previous < moment(row["before"]) < moment(row["captured"]) < before, "picker time")
        previous = moment(row["captured"])
        path = "D:/tx-harness-participants/w10-pairs/yuanbao/"
        path += ("" if name == "input.txt" else "sealed/") + name
        check("Value: " + path + " ID: 1148" in row["target"].replace("\\", "/"), "picker path")
        expected = (name + " 该文件正在使用。" if name in files
                    else "选择文件: " + name + " Value: " + name)
        check(expected in row["response"], "picker result")
    return "4 Windows picker conflicts, positive control selected, cloud access unknown"


def expected_rows(prompt):
    rows = []
    for line in prompt.splitlines()[1:]:
        key, status, gross, refund, rate = line.split(",")
        if status != "paid":
            continue
        net = int(gross) - int(refund)
        fee = (net * int(rate) + 5000) // 10000
        rows.append((key, fee, net - fee))
    return rows + [("TOTAL", sum(x[1] for x in rows), sum(x[2] for x in rows))]


def check_condition(key, request, prompt):
    check(request.count(prompt) == 1, key + " prompt")
    if key.startswith("db"):
        env = "云电脑\n项目" if key == "db-cloud" else "本地电脑\n项目\n按需确认"
        model = "DeepSeek V4.1 Flash" if key == "db-flash" else "豆包 2.1 Lite"
        level = "高" if key in {"db-flash", "db-high"} else "自动"
        skill = "可视化\n " if key in {"db-skill", "db-r1", "db-r4"} else ""
        check(request.endswith(f"{env}\n技能\n插件\n{model}\n{level}\n{skill}{prompt}"), key)
    else:
        mode = ("快速回答" if "fast" in key else "深度思考" if "deep" in key else "专家模式")
        prefix = "Excel表格\n" if key == "yb-skill" else ""
        check(request.replace("\ufeff", "").strip().startswith(prefix + prompt + "\n添加\n" + mode + "\n"), key)


def answer(key, display, prompt):
    last = prompt.splitlines()[-1]
    check(display.count(last) == 1, key + " input ending")
    body = display.split(last)[1]
    if key.startswith("db"):
        body = re.sub(r"^\n展开全部\n今天 \d+:\d+\n(共用时 \d+ 秒\n)?", "", body)
        return body.split("\n免费\n")[0]
    return body.split("\n分享\n", 1)[1].removeprefix("已处理\n").split("\n复制")[0]


def grade(body, expected):
    lines = body.splitlines()
    check(len(lines) == len(expected) and all(re.fullmatch(
        r"[A-Z]+,\d+(?:\.\d+)?,\d+(?:\.\d+)?", line) for line in lines), "shape")
    rows = [(k, Decimal(a), Decimal(b)) for k, a, b in (s.split(",") for s in lines)]
    wrong = [k for (k, a, b), actual in zip(expected, rows) if (k, a, b) != actual]
    return dict(order=[r[0] for r in rows] == [r[0] for r in expected],
                wrong=wrong, fractional=any(v != int(v) for row in rows[:-1] for v in row[1:]),
                reconciles=all(sum(r[i] for r in rows[:-1]) == rows[-1][i] for i in (1, 2)),
                total=lines[-1], b=lines[1])


def audit():
    manifest = load(DATA / "manifest.json")
    artifacts = [x for folder in (CASE, DATA) for x in folder.rglob("*")
                 if x.is_file() and x != DATA / "manifest.json"]
    check({x.relative_to(ROOT).as_posix(): digest(x) for x in artifacts} == manifest, "manifest")
    plan = load(CASE / "register.json")
    for name, sha in plan["assets"].items():
        check(digest(ROOT / "public/week10-workbuddy/sealed" / name) == sha, name)
    prompt = (CASE / "pair.txt").read_text("utf8")
    expected = expected_rows(prompt)
    results = {}
    last = None
    for key in ORDER:
        r = load(DATA / (key + ".json"))
        start, stop = moment(r["before"]), moment(r["captured"])
        check(start < stop and (last is None or last < start), key + " overlap")
        last = stop
        if key.endswith("-probe"):
            product = "doubao" if key.startswith("db") else "yuanbao"
            results[key] = verify_probe(product, r, plan, DATA / product)
        else:
            check_condition(key, r["request"], prompt)
            results[key] = grade(answer(key, r["display"], prompt), expected)
    return results


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, ensure_ascii=False))
