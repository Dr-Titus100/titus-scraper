"""The terms register (skills/titus-scraper/references/terms_register.csv) is the one policy file: the
script builds its blocked list (SITE_RULES) from it. This test checks that it covers every news outlet the
script knows, that every blocked, headlines-only or API row gives its reason, and that no review is older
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
COLUMNS = ["domain", "outlet", "country", "verdict", "ai_use", "terms_url", "date_read", "clause", "reviewer", "reason"]
VERDICTS = {"unreviewed", "allowed", "headlines", "blocked", "api"}
AI_USE = {"unknown", "allowed", "forbidden"}
RULE_VERDICTS = {"blocked", "headlines", "api"}
MAX_AGE = timedelta(days=365)


def script_values() -> dict:
    """WORLD_NEWS read from the script's source, without importing it, and the names it assigns at the top."""
    tree = ast.parse((SKILL / "scripts" / "titus_scraper.py").read_text(encoding="utf-8"))
    out = {"names": set()}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            name = getattr(node.targets[0], "id", "")
            out["names"].add(name)
            if name == "WORLD_NEWS":
                out[name] = ast.literal_eval(node.value)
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
        cls.world, cls.names = vals["WORLD_NEWS"], vals["names"]

    def test_columns(self):
        self.assertEqual(self.columns, COLUMNS)

    def test_one_row_per_domain(self):
        domains = [r["domain"] for r in self.rows]
        dupes = sorted({d for d in domains if domains.count(d) > 1})
        self.assertEqual(dupes, [], f"domains listed twice: {dupes}")

    def test_every_outlet_and_rule_has_a_row(self):
        wanted = [d for d, _, _ in self.world]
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

    def test_rule_rows_give_a_reason(self):
        for r in self.rows:
            if r["verdict"] in RULE_VERDICTS:
                self.assertTrue(r["reason"].strip(), f"{r['domain']}: a {r['verdict']} row needs a reason")
            else:
                self.assertFalse(r["reason"].strip(), f"{r['domain']}: only blocked, headlines and api rows take a reason")

    def test_one_policy_file(self):
        """The blocked list lives only in the register. A SITE_RULES table written into the script could drift from it."""
        self.assertNotIn("SITE_RULES", self.names, "SITE_RULES must come from load_policy(), not a table in the script")
        src = (SKILL / "scripts" / "titus_scraper.py").read_text(encoding="utf-8")
        self.assertIn("_POLICY, SITE_RULES = load_policy()", src)


if __name__ == "__main__":
    unittest.main()
