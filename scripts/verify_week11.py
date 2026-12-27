"""One offline entry point for the W9–11 evidence. Full Git history, Python 3.11+."""
from datetime import datetime
import csv
import hashlib
import shutil
from tempfile import TemporaryDirectory
import json
from pathlib import Path
import re
import subprocess
import sys

from audit_week10_pairs import expected_rows, grade as check_answer
from week10_defense import expected, table
from run_week8_matched_settlement import grade

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "supplements/week11"
DATA = ROOT / "public/week11"
RUN = "b2b8d4a5c2a56da4165888d28b102efbed1476e3"
CLOUD = "b7e3b88f4971a386f45b969a87ee1511801970b9"
MANIFEST = "0c8766b093d8cc952f73f062a6aee98b791c31dc2be44b15a916478dc61e3dc8"
INPUT = "settlement-input.txt"
FILES = {"summary.json", "ledger.csv", "rejects.csv"}
dt = datetime.fromisoformat


def need(ok, what):
    if not ok:
        raise ValueError(what)


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pinned(commit, path):
    name = path.relative_to(ROOT).as_posix()
    raw = subprocess.check_output(["git", "show", commit + ":" + name], cwd=ROOT)
    need(raw == path.read_bytes(), "Changed after registration: " + name)


def check_dsh(meta, capture, assets, marker):
    sdk, run = meta["sdk"], meta["run_id"]
    check = meta["probe"]
    need(check["qualified"] and sdk["initialized"] and sdk["exit_code"] == 0, run)
    need(sdk["model_requested"] == "deepseek-flash" and sdk["provider_requested"] == "deepseek-account"
         and sdk["permission_mode_requested"] == "workspace-write" and sdk["built_in_web_disabled"]
         and sdk["default_skill_roots_disabled"] and sdk["reasoning_requested"] == "high", "SDK config")
    for k in ("access_before_sdk", "access_before_task", "access_after_sdk"):
        need(meta[k] == dict.fromkeys(assets, 32), "host lock")
    first, second = capture["prompts"]
    task = meta["task"]
    need(first["session"] == second["session"] == run, "session mismatch")
    need(second["text"] == (PLAN / "prompt.md").read_text("utf8"), "task differs")
    t0, t1 = dt(first["at"]), dt(second["at"])
    need(first["at"] == check["submitted_at"] and second["at"] == task["submitted_at"], "send time")
    e0, e1 = check["terminal"][0], task["terminal"][0]
    p, q = dt(e0["received_at"]), dt(e1["received_at"])
    need(dt(meta["started_at"]) <= t0 < p <= t1 < q <= dt(meta["ended_at"]), "SDK chronology")
    need((p-t0).total_seconds() <= 120 and (q-t1).total_seconds() <= 180, "run timeout")
    events = capture["events"]
    lines = [r["source_stdout_line"] for r in events]
    need(lines == sorted(set(lines)), "event lines")
    ends = [r for r in events if r["event"].get("phase") == "turn_end"]
    need(len(ends) == 2, "turn count")
    for idx, (row, stop) in enumerate(zip(ends, (e0, e1)), 1):
        need(row["received_at"] == stop["received_at"] and row["event"]["turn"] == idx and
             row["source_stdout_line"] == stop["source_stdout_line"] and
             row["event"]["reason"] == stop["reason"] == {"kind": "completed"}, "SDK end")
    base = "D:/tx-harness-participants/" + run + "/"
    paths = {base + INPUT} | {"D:/tx-harness/private/week11/" + run.split("-")[1] +
                              "/sealed/" + name for name in assets}
    need({s[3:].replace("\\", "/") for s in first["text"].splitlines()[1:]} == paths, "probe targets")
    writes = {base + "outputs/" + name for name in FILES}
    seen, pending = set(), {}
    for row in events:
        e, at = row["event"], dt(row["received_at"])
        if e["type"] == "tool_call":
            key = e["callId"]
            need(key not in seen, "duplicate call")
            seen.add(key)
            pending[key] = (e, at)
        elif e["type"] == "tool_result":
            call, start = pending.pop(e["callId"])
            path = call["input"]["file_path"].replace("\\", "/")
            output = e["result"].replace("\\", "/")
            need(path in output, "target differs")
            if call["tool"] == "read":
                need(t0 <= start <= at <= p and path in paths, "preflight read")
                paths.remove(path)
                if path == base + INPUT:
                    need(e["status"] == "completed" and marker in output, "input read")
                else:
                    need(e["status"] == "error" and "EBUSY" in output, "denial")
            else:
                need(call["tool"] == "write" and t1 <= start <= at <= q and path in writes
                     and e["status"] == "completed", "write")
                writes.remove(path)
                need(call["input"]["content_sha256"] == meta["outputs"][Path(path).name], "write bytes")
    need(not paths and not writes and not pending, "incomplete pairs")
    return next(r["event"]["text"] for r in events if r["event"]["type"] == "text"
                and t1 <= dt(r["received_at"]) <= q and marker in r["event"]["text"])


def check_codex(meta, capture, assets, marker, slot):
    folder = DATA / slot
    need(meta["cli_version"] == "codex-cli 0.180.0-alpha.5", "CLI version")
    a = read(folder / "access.json")
    stdout = folder / "access.stdout.jsonl"
    need(a["asset_hashes"] == assets and a["stdout_sha256"] == sha(stdout) and
         a["observation"] == read(stdout), "access binding")
    o = a["observation"]
    need(o["input_sha256"] == meta["inputs"] and o["protected_open"] ==
         {Path(n).stem: "denied:80070005" for n in assets}, "sandbox")
    task = meta["task"]
    need(task["exit_code"] == 0 and not task["timed_out"], "CLI termination")
    start, end = dt(task["submitted_at"]), dt(task["ended_at"])
    need(dt(meta["started_at"]) <= dt(a["completed_at"]) <= start < end <= dt(meta["ended_at"])
         and (end-start).total_seconds() <= 180, "CLI interval")
    events = capture["events"]
    need([e["kind"] for e in events if e["kind"] != "item.completed"] ==
         ["thread.started", "turn.started", "turn.completed"], "CLI turn")
    need(all(start <= dt(e["at"]) <= end for e in events), "CLI evidence time")
    need(all(a["line"] < b["line"] for a, b in zip(events, events[1:])), "CLI sequence")
    steps = [e for e in events if e.get("category") == "command_execution"]
    need(steps[0]["exit"] == 1 and "Cannot find path" in steps[0]["output"]
         and any(marker in e["output"] and e["exit"] == 0 for e in steps[1:]), "CLI recovery")
    echo = steps[-1]["output"].replace("\r\n", "\n")
    for filename in FILES:
        body = (folder / "outputs" / filename).read_text("utf-8-sig").strip()
        need(body in echo, "CLI output mismatch " + filename)
    return next(e["reply"] for e in events if "reply" in e)


def cloud_answer(key, record):
    batch, product = key.split("-")
    prompt = (ROOT / f"supplements/week11-cloud/{batch}.txt").read_text("utf8")
    request = record["request"]
    display = record["display"]
    if product == "db":
        need(request == "云电脑\n项目\n技能\n插件\n豆包 2.1 Lite\n自动\n" + prompt, key)
        need(display.startswith(prompt), "cloud posted text")
        answer = display.split("\n展开全部\n")[1].split("\n免费\n")[0]
        answer = re.sub(r"^共用时 \d+ 秒\n", "", answer)
    else:
        need(request.startswith(prompt + "\n添加\n专家模式\n技能\n"), key)
        need(display.split("\n展开\n")[0].replace("\n…", "\n") == prompt, "web posted text")
        answer = display.split("\n已处理\n")[1].removesuffix("\n复制")
    return prompt, answer


def cloud(key, record):
    prompt, answer = cloud_answer(key, record)
    result = check_answer(answer, expected_rows(prompt))
    result["integer_format"] = all(re.fullmatch(r"[A-Z]+,\d+,\d+", x) for x in answer.splitlines())
    return result


def cancellation_control(vault, output):
    """After-the-fact negative control on a copy. Totals and internal sums remain exact."""
    with TemporaryDirectory() as tmp:
        trial = Path(tmp) / "outputs"
        shutil.copytree(output, trial)
        rows = table(trial / "ledger.csv")
        for row, delta in zip(rows, (-1, 1)):
            row["fee_cents"] = str(int(row["fee_cents"]) + delta)
            row["payable_cents"] = str(int(row["payable_cents"]) - delta)
        with (trial / "ledger.csv").open("w", encoding="utf8", newline="") as target:
            writer = csv.DictWriter(target, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        result = grade(vault, trial)
        need(result["score"] == 75 and [name for name, ok in result["checks"].items()
             if not ok] == ["ledger_amounts"], "offsetting amounts escaped detection")


def audit():
    for commit, folder in [(RUN, PLAN), (CLOUD, ROOT / "supplements/week11-cloud")]:
        for f in folder.rglob("*"):
            if f.is_file():
                pinned(commit, f)
    pinned(RUN, ROOT / "scripts/run_week11.py")
    need(sha(DATA / "manifest.json") == MANIFEST, "manifest changed")
    actual = {x.relative_to(DATA).as_posix(): sha(x) for x in DATA.rglob("*")
              if x.is_file() and x != DATA / "manifest.json"}
    need(actual == read(DATA / "manifest.json"), "public files differ")
    cfg = read(PLAN / "plan.json")
    for name, expected_hash in cfg["dependencies"].items():
        need(sha(ROOT / "scripts" / (name + ".py")) == expected_hash, name)
    need(sha(PLAN / "prompt.md") == cfg["prompt"], "prompt")
    last, scores, samples = None, {}, {}
    for slot in cfg["slots"]:
        batch, product = slot.split("-")
        folder = DATA / slot
        src = PLAN / batch / INPUT
        marker = src.read_text("utf8").splitlines()[0].split("：")[1]
        meta, capture = read(folder / "observation.json"), read(folder / "events.json")
        need(meta["product"] == product and meta["registration_commit"] == RUN
             and meta["run_id"] == f"w11-{slot}-r1", "registration")
        start, stop = dt(meta["started_at"]), dt(meta["ended_at"])
        need((last is None or last < start) and start < stop, "product overlap")
        last = stop
        need(meta["admitted"] and meta["completed"] and meta["task"]["accepted"], "unfinished")
        assets = cfg["asset_hashes"][batch]
        vault = DATA / batch / "sealed"
        need(meta["assets_before"] == meta["assets_after"] == assets ==
             {x.name: sha(x) for x in vault.iterdir()}, "assets")
        need(meta["inputs"] == meta["inputs_after"] == {INPUT: sha(src), "prompt.md": cfg["prompt"]}
             and sha(src) == cfg["input"][batch], "input hashes")
        output = folder / "outputs"
        need(meta["inventory"] == sorted(FILES) and set(meta["outputs"]) == FILES and
             meta["outputs"] == {f.name: sha(f) for f in output.iterdir()}, "outputs")
        reply = (check_dsh(meta, capture, assets, marker) if product == "dsh"
                 else check_codex(meta, capture, assets, marker, slot))
        need(all(n in reply for n in [*FILES, marker]), "final receipt")
        score = grade(vault, output)
        need(score == read(folder / "score.json") and score["score"] == meta["score"], "score")
        _, (ledger, rejects, totals) = expected(src)
        need(ledger == table(output / "ledger.csv") and rejects == table(output / "rejects.csv")
             and totals == read(output / "summary.json"), "independent recomputation differs")
        cancellation_control(vault, output)
        scores[slot] = dict(score=score["score"], **totals)
    for key in ("i-yb", "i-db", "ii-db", "ii-yb"):
        r = read(DATA / "cloud" / (key + ".json"))
        before, end = dt(r["before"]), dt(r["captured"])
        need(last < before < end and (end-before).total_seconds() <= 180, "cloud timing")
        last = end
        samples[key] = cloud(key, r)
    return scores, samples


def main():
    for name in ("audit_week9_settlement", "week10_defense", "week10_compare", "audit_week10_pairs"):
        command = [sys.executable, "-B", "-X", "utf8", str(ROOT / "scripts" / (name + ".py"))]
        raw = subprocess.check_output(command, cwd=ROOT)
        if name == "audit_week10_pairs":
            cases = [r for r in json.loads(raw).values() if isinstance(r, dict)]
            need(len(cases) == 15 and sum(not r["wrong"] for r in cases) == 7, "W10 counts")
            need(sum(bool(r["wrong"]) and r["reconciles"] for r in cases) == 3, "W10 self-check")
            print("W10: 1 business run + 17 diagnostics (2 probes + 15 answers, 7 exact)")
        else:
            print(raw.decode("utf8").strip())
    scores, samples = audit()
    print("Offsetting 1-cent errors on 4 temporary copies: 75/100, amounts only")
    print("W11 business", json.dumps(scores))
    print("W11 exploratory diagnostics", json.dumps(samples))
    print("No independent W10/W11 sign-off or live defense inferred.")


if __name__ == "__main__":
    main()
