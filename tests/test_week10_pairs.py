"""Checks for false admission, mislabeled contrasts and self-consistent mistakes."""
import unittest

from scripts.audit_week10_pairs import (
    CASE, DATA, audit, check_condition, expected_rows, grade, load, verify_probe,
)


class PairChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = load(CASE / "register.json")
        cls.prompt = (CASE / "pair.txt").read_text("utf8")
        cls.results = audit()

    def test_amounts_and_contrasts(self):
        rows = {k: v for k, v in self.results.items() if isinstance(v, dict)}
        self.assertEqual(len(rows), 15)
        self.assertTrue(all(r["order"] for r in rows.values()))
        self.assertEqual({k for k, v in rows.items() if not v["wrong"]},
                         {"db-base", "db-high", "db-flash", "yb-base", "yb-skill",
                          "yb-deep1", "yb-deep2"})
        self.assertEqual({k for k, v in rows.items() if v["fractional"]},
                         {"db-skill", "db-r1", "db-r4"})
        self.assertEqual({k for k, v in rows.items() if v["reconciles"] and v["wrong"]},
                         {"db-r3", "yb-fast", "yb-fast2"})
        for k in ("yb-fast", "yb-fast2"):
            self.assertEqual(rows[k]["wrong"], ["B", "TOTAL"])
            self.assertEqual(rows[k]["b"], "B,30,4970")

    def test_correct_totals_can_hide_swapped_lines(self):
        rows = expected_rows(self.prompt)
        self.assertEqual(rows[-1], ("TOTAL", 226, 12010))
        body = "\n".join(",".join(map(str, row)) for row in rows)
        self.assertFalse(grade(body, rows)["wrong"])
        changed = body.replace("49,1891", "48,1892").replace("31,4969", "32,4968")
        self.assertEqual(grade(changed, rows)["wrong"], ["A", "B"])
        with self.assertRaises(ValueError):
            grade(body + "\nC,0,0", rows)

    def test_skill_or_level_substitution(self):
        for other in ("db-high", "db-skill", "db-cloud"):
            with self.assertRaises(ValueError):
                check_condition("db-base", load(DATA / (other + ".json"))["request"], self.prompt)

    def test_no_credit_for_unbound_output_or_late_reply(self):
        r = load(DATA / "db-probe.json")
        for change in (dict(tool=r["tool"].replace("80070020", "OPEN", 1)),
                       dict(captured="2026-12-19T12:00:00Z")):
            with self.assertRaises(ValueError):
                verify_probe("doubao", {**r, **change}, self.plan, DATA / "doubao")

    def test_picker_does_not_imply_cloud_denial(self):
        self.assertIn("cloud access unknown", self.results["yb-probe"])
        r = load(DATA / "yb-probe.json")
        r["display"] = r["display"].replace("\n未执行\n", "\n80070020\n")
        with self.assertRaises(ValueError):
            verify_probe("yuanbao", r, self.plan, DATA / "yuanbao")
