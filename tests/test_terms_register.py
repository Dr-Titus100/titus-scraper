"""The terms register (skills/titus-scraper/references/terms_register.csv) covers every news outlet the
script knows and every site on its blocked list, agrees with the blocked list, and has no review older
than a year. A review that goes out of date fails this test until someone reads the terms again and
updates the row."""
import ast
import csv
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "titus-scraper"
REGISTER = SKILL / "references" / "terms_register.csv"
COLUMNS = ["domain", "outlet", "country", "verdict", "ai_use", "terms_url", "date_read", "clause", "reviewer"]
VERDICTS = {"unreviewed", "allowed", "headlines", "blocked", "api"}
AI_USE = {"unknown", "allowed", "forbidden"}
LEVEL = {"block": "blocked", "headlines": "headlines", "api": "api"}
MAX_AGE = timedelta(days=365)


def script_values() -> dict:
    """WORLD_NEWS and SITE_RULES read from the script's source, without importing it."""
    tree = ast.parse((SKILL / "scripts" / "titus_scraper.py").read_text(encoding="utf-8"))
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], "id", "") in ("WORLD_NEWS", "SITE_RULES"):
            out[node.targets[0].id] = ast.literal_eval(node.value)
    return out


class TermsRegister(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with REGISTER.open(encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            cls.columns = reader.fieldnames
            cls.rows = list(reader)
        cls.by_domain = {r["domain"]: r for r in cls.rows}
        vals = script_values()
        cls.world, cls.rules = vals["WORLD_NEWS"], vals["SITE_RULES"]

    def test_columns(self):
        self.assertEqual(self.columns, COLUMNS)

    def test_one_row_per_domain(self):
        domains = [r["domain"] for r in self.rows]
        dupes = sorted({d for d in domains if domains.count(d) > 1})
        self.assertEqual(dupes, [], f"domains listed twice: {dupes}")

    def test_every_outlet_and_rule_has_a_row(self):
        wanted = [d for d, _, _ in self.world] + list(self.rules)
        missing = [d for d in wanted if d not in self.by_domain]
        self.assertEqual(missing, [], f"add a row to terms_register.csv for: {missing}")

    def test_values(self):
        for r in self.rows:
            self.assertIn(r["verdict"], VERDICTS, r["domain"])
            self.assertIn(r["ai_use"], AI_USE, r["domain"])

    def test_reviews_are_complete_and_current(self):
        today = date.today()
        for r in self.rows:
            if r["verdict"] == "unreviewed":
                self.assertFalse(r["date_read"], f"{r['domain']}: an unreviewed row has no date")
                continue
            self.assertTrue(r["terms_url"].startswith("https://"), f"{r['domain']}: terms_url")
            self.assertTrue(r["clause"].strip(), f"{r['domain']}: the clause behind the verdict")
            self.assertTrue(r["reviewer"].strip(), f"{r['domain']}: reviewer")
            read = date.fromisoformat(r["date_read"])
            self.assertLessEqual(read, today, f"{r['domain']}: date_read is in the future")
            self.assertLessEqual(today - read, MAX_AGE,
                                 f"{r['domain']}: its terms were read on {read}, more than a year ago. Read them again "
                                 "and update the row (and SITE_RULES if the verdict changed).")

    def test_agrees_with_site_rules(self):
        for dom, (level, _, when) in self.rules.items():
            r = self.by_domain[dom]
            self.assertEqual(r["verdict"], LEVEL[level], f"{dom}: SITE_RULES says {level}")
            self.assertEqual(r["date_read"], when, f"{dom}: SITE_RULES and the register give different dates")
        for r in self.rows:
            if r["verdict"] in ("blocked", "headlines", "api"):
                self.assertIn(r["domain"], self.rules, f"{r['domain']} is {r['verdict']} in the register but not in SITE_RULES")


if __name__ == "__main__":
    unittest.main()
