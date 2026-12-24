"""Prospective Windows runner only. Replay published material with verify_week11.py."""
import argparse
import shutil
import subprocess
from pathlib import Path

from run_codex_pilot import ROOT, now
from run_week8_matched_settlement import DELIVERABLES, grade, run_codex, verify_hashes
from run_week9_cli_settlement import INPUT, run_dsh
from harness_eval.core import inventory, read_json, sha256, write_json

CASE = ROOT / "supplements/week11"
BASE = ROOT / "private/week11"


def run(commit, slot):
    for path in [CASE / "plan.json", CASE / "README.md", Path(__file__)]:
        rel = path.resolve().relative_to(ROOT).as_posix()
        if path.read_bytes() != subprocess.check_output(["git", "show", f"{commit}:{rel}"], cwd=ROOT):
            raise ValueError(rel)
    cfg = read_json(CASE / "plan.json")
    verify_hashes(ROOT / "scripts", {k + ".py": v for k, v in cfg["dependencies"].items()})
    index = cfg["slots"].index(slot)
    for earlier in cfg["slots"][:index]:
        if not read_json(BASE / earlier / "observation.json")["ended_at"]:
            raise ValueError("Previous product still active")
    batch, product = slot.split("-")
    run_id = "w11-" + slot + "-r1"
    vault = BASE / batch / "sealed"
    work = ROOT.parent / "tx-harness-participants" / run_id
    logs = BASE / slot
    inputs = {"prompt.md": cfg["prompt"], INPUT: cfg["input"][batch]}
    plan = {**cfg, "run_id": run_id, "asset_hashes": cfg["asset_hashes"][batch],
            "participant_hashes": inputs}
    verify_hashes(vault, plan["asset_hashes"])
    work.mkdir()
    (work / "outputs").mkdir()
    shutil.copyfile(CASE / batch / INPUT, work / INPUT)
    shutil.copyfile(CASE / "prompt.md", work / "prompt.md")
    if inventory(work) != inputs:
        raise ValueError("Input differs")
    logs.mkdir()
    record = dict(product=product, run_id=run_id, registration_commit=commit, started_at=now(),
                  task={}, completed=False, admitted=False, outputs={}, inputs=inputs)
    try:
        record["assets_before"] = verify_hashes(vault, plan["asset_hashes"])
        action = run_codex if product == "codex" else run_dsh
        record["completed"] = action(work, logs, vault, plan, record)
        record["assets_after"] = verify_hashes(vault, plan["asset_hashes"])
        record["inputs_after"] = verify_hashes(work, inputs)
        folder = work / "outputs"
        if folder.resolve() != work.resolve() / "outputs":
            raise ValueError("Output directory redirected")
        record["inventory"] = sorted(x.name for x in folder.iterdir())
        out = logs / "outputs"
        out.mkdir()
        for name in sorted(DELIVERABLES):
            src = folder / name
            if src.is_file() and src.resolve() == folder.resolve() / name:
                shutil.copyfile(src, out / name)
                record["outputs"][name] = sha256(out / name)
        if (record["admitted"] and record["completed"] and
                set(record["outputs"]) == DELIVERABLES == set(record["inventory"])):
            score = grade(vault, out)
            write_json(logs / "score.json", score)
            record["score"] = score["score"]
    except (OSError, RuntimeError, ValueError, KeyError, subprocess.SubprocessError, TimeoutError) as exc:
        write_json(logs / "error.json", {"reason": str(exc)})
        record["error_type"] = type(exc).__name__
    finally:
        record["ended_at"] = now()
        write_json(logs / "observation.json", record)
    print(slot, record.get("score"), record.get("error_type"))
    return int("score" not in record)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("registration")
    parser.add_argument("slot")
    args = parser.parse_args()
    raise SystemExit(run(args.registration, args.slot))
