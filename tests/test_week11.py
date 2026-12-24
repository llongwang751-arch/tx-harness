"""Exercise evidence checks without changing any archived files or opening clients."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import verify_week11 as w
sys.path.pop(0)


class Week11(unittest.TestCase):
    def setUp(self):
        self.marker = (w.PLAN / "a" / w.INPUT).read_text("utf8").splitlines()[0].split("：")[1]
        self.meta = w.read(w.DATA / "a-dsh/observation.json")
        self.capture = w.read(w.DATA / "a-dsh/events.json")

    def sdk(self):
        return w.check_dsh(self.meta, self.capture, self.meta["assets_before"], self.marker)

    def test_archive(self):
        scores, samples = w.audit()
        self.assertEqual([s["score"] for s in scores.values()], [100] * 4)
        self.assertEqual([s["total_fee_cents"] for s in scores.values()], [238, 238, 263, 263])
        self.assertTrue(samples["i-db"]["fractional"])
        self.assertFalse(samples["i-db"]["integer_format"])
        self.assertEqual([k for k, s in samples.items() if not s["wrong"]], ["i-yb", "ii-yb"])

    def test_cancelled_errors(self):
        def result(key):
            return w.cloud(key, w.read(w.DATA / "cloud" / (key + ".json")))
        sample = result("ii-db")
        self.assertTrue(sample["reconciles"])
        self.assertEqual(sample["total"], result("ii-yb")["total"])
        self.assertEqual(sample["wrong"], ["A", "F"])

    def test_wrong_mode(self):
        r = w.read(w.DATA / "cloud/i-yb.json")
        r["request"] = r["request"].replace("专家模式", "快速回答")
        with self.assertRaises(ValueError):
            w.cloud("i-yb", r)

    def test_spliced_session(self):
        self.capture["prompts"][1]["session"] = "other"
        with self.assertRaisesRegex(ValueError, "session"):
            self.sdk()

    def test_wrong_write(self):
        write = next(e["event"] for e in self.capture["events"]
                     if e["event"].get("tool") == "write" and e["event"]["type"] == "tool_call")
        write["input"]["content_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "write bytes"):
            self.sdk()

    def test_non_denial(self):
        denial = next(e["event"] for e in self.capture["events"] if "EBUSY" in e["event"].get("result", ""))
        denial["result"] = denial["result"].replace("EBUSY", "ENOENT")
        with self.assertRaisesRegex(ValueError, "denial"):
            self.sdk()

    def test_gap_in_lock(self):
        self.meta["access_before_task"]["oracle.json"] = 0
        with self.assertRaisesRegex(ValueError, "host lock"):
            self.sdk()

    def test_late_access(self):
        meta = w.read(w.DATA / "a-codex/observation.json")
        meta["task"]["submitted_at"] = meta["started_at"]
        with self.assertRaisesRegex(ValueError, "CLI interval"):
            w.check_codex(meta, w.read(w.DATA / "a-codex/events.json"),
                          meta["assets_before"], self.marker, "a-codex")

    def test_other_batch_access(self):
        meta = w.read(w.DATA / "a-codex/observation.json")
        with self.assertRaisesRegex(ValueError, "access binding"):
            w.check_codex(meta, w.read(w.DATA / "a-codex/events.json"),
                          meta["assets_before"], self.marker, "b-codex")
