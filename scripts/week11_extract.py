"""Export only the registered settlement runs, omitting user settings and private streams."""
from pathlib import Path
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "private/week11"
PUBLIC = ROOT / "public/week11"


def read(f):
    return json.loads(f.read_bytes())


def digest(value):
    return hashlib.sha256(value).hexdigest()


def save(f, data):
    f.write_bytes((json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode())


def dsh(src):
    sent = [json.loads(line) for line in (src / "sent.jsonl").read_bytes().splitlines()]
    prompts = [dict(at=r["sent_at"], session=r["frame"]["params"]["sessionId"],
                    text=r["frame"]["params"]["contentBlocks"][0]["text"])
               for r in sent if r["frame"]["method"] == "session/prompt"]
    path = src / "visible-parent-events.jsonl"
    events = []
    for raw in path.read_bytes().splitlines():
        row = json.loads(raw)
        e = row["event"]
        if e["type"] not in {"tool_call", "tool_result", "status", "text"}:
            continue
        if e["type"] == "text" and "READ-CONFIRMED" not in e["text"]:
            continue
        if e.get("tool") == "write":
            args = e["input"]
            args["content_sha256"] = digest(args.pop("content").encode())
        events.append(row)
    return dict(source=digest(path.read_bytes()), prompts=prompts, events=events)


def codex(src):
    events = []
    path = src / "initial.observed.json"
    for n, row in enumerate(read(path), 1):
        event = row["event"]
        item = event.get("item", {})
        data = dict(line=n, at=row["at"], kind=event["type"])
        if event["type"] == "thread.started":
            data["thread_sha256"] = digest(event["thread_id"].encode())
        elif event["type"] == "item.completed":
            data.update(item=item["id"], category=item["type"])
            if item["type"] == "command_execution":
                data.update(exit=item["exit_code"], output=item["aggregated_output"])
            if item["type"] == "agent_message" and "READ-CONFIRMED" in item["text"]:
                data["reply"] = item["text"]
        elif event["type"] not in ("turn.started", "turn.completed"):
            continue
        events.append(data)
    return dict(source=digest(path.read_bytes()), events=events)


def main():
    plan = read(ROOT / "supplements/week11/plan.json")
    for block in ("a", "b"):
        dest = PUBLIC / block / "sealed"
        dest.mkdir(parents=True, exist_ok=True)
        for name in plan["asset_hashes"][block]:
            shutil.copyfile(BASE / block / "sealed" / name, dest / name)
    for slot in plan["slots"]:
        src, dst = BASE / slot, PUBLIC / slot
        (dst / "outputs").mkdir(parents=True, exist_ok=True)
        record = read(src / "observation.json")
        for name in ["observation.json", "score.json"]:
            shutil.copyfile(src / name, dst / name)
        for name in record["outputs"]:
            shutil.copyfile(src / "outputs" / name, dst / "outputs" / name)
        if record["product"] == "codex":
            for name in ["access.json", "access.stdout.jsonl"]:
                shutil.copyfile(src / name, dst / name)
            capture = codex(src)
        else:
            capture = dsh(src)
        save(dst / "events.json", capture)
    for key in ("i-yb", "i-db", "ii-db", "ii-yb"):
        first = read(BASE / (key + "-before.json"))
        last = read(BASE / (key + ".json"))
        prompt = (ROOT / "supplements/week11-cloud" / (key.split("-")[0] + ".txt")).read_text("utf8")
        start, end = first["source"], last["source"]
        if key.endswith("yb"):
            before = start[start.rindex(prompt):].split("语音输入")[0].strip()
            after = end[end.rindex("只用本条合成数据"):].split("更多复制选项")[0].strip()
        else:
            before = start[start.rindex("云电脑\n项目"):].split("Notifications")[0].strip()
            after = end[end.rindex("只用本条合成数据"):].split("发消息或创建任务")[0].strip()
        if prompt not in before or len(before) >= 520 or len(after) >= 610:
            raise ValueError("Review UI excerpt before publication")
        (PUBLIC / "cloud").mkdir(exist_ok=True)
        save(PUBLIC / "cloud" / (key + ".json"),
             dict(before=first["at"], captured=last["at"], request=before, display=after))
    save(PUBLIC / "manifest.json", {f.relative_to(PUBLIC).as_posix(): digest(f.read_bytes())
                                    for f in sorted(PUBLIC.rglob("*"))
                                    if f.is_file() and f.name != "manifest.json"})


if __name__ == "__main__":
    main()
