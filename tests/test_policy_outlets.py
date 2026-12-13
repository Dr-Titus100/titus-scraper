"""The outlet register (skills/titus-scraper/references/policy/outlets.csv) holds every fact about outlets
and sites: the script builds its blocked list (SITE_RULES), its built-in outlet list (WORLD_NEWS) and its
robots.txt notes (ROBOTS_SIGNALS) from it. This test checks the columns, that the built-in list is complete
and in order, that every blocked, headlines-only or API row gives its reason, that the script keeps none of
those tables itself, and that no review or robots.txt read is older than a year. A read that goes out of
date fails this test until someone reads the terms or the robots.txt again and updates the row."""
import ast
import csv
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "titus-scraper"
REGISTER = SKILL / "references" / "policy" / "outlets.csv"
COLUMNS = ["domain", "outlet", "country", "verdict", "ai_use", "terms_url", "date_read", "clause", "reviewer", "reason",
           "builtin_order", "robots_ai", "robots_claude", "robots_reference", "robots_date"]
VERDICTS = {"unreviewed", "allowed", "headlines", "blocked", "api"}
AI_USE = {"unknown", "allowed", "forbidden"}
RULE_VERDICTS = {"blocked", "headlines", "api"}
MAX_AGE = timedelta(days=365)


def script_values() -> dict:
    """The names the script assigns at the top, and whether each is a literal table, read from its source
    without importing it."""
    tree = ast.parse((SKILL / "scripts" / "titus_scraper.py").read_text(encoding="utf-8"))
    out = {"names": set(), "literal": set()}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            name = getattr(node.targets[0], "id", "")
            out["names"].add(name)
            if isinstance(node.value, (ast.List, ast.Dict, ast.Tuple)):
                out["literal"].add(name)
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
        cls.names, cls.literal = vals["names"], vals["literal"]
        cls.world = sorted((r for r in cls.rows if r["builtin_order"]), key=lambda r: int(r["builtin_order"]))

    def test_columns(self):
        self.assertEqual(self.columns, COLUMNS)

    def test_one_row_per_domain(self):
        domains = [r["domain"] for r in self.rows]
        dupes = sorted({d for d in domains if domains.count(d) > 1})
        self.assertEqual(dupes, [], f"domains listed twice: {dupes}")

    def test_builtin_list(self):
        order = [int(r["builtin_order"]) for r in self.world]
        self.assertEqual(order, list(range(1, len(order) + 1)), "builtin_order must run 1, 2, 3 ... with no gap or repeat")
        for r in self.world:
            self.assertTrue(r["outlet"].strip() and r["country"].strip(), f"{r['domain']}: a built-in outlet needs its name and country")

    def test_robots_columns(self):
        today = date.today()
        for r in self.rows:
            if not r["robots_date"]:
                self.assertFalse(r["robots_ai"] or r["robots_claude"] or r["robots_reference"],
                                 f"{r['domain']}: robots_ columns without robots_date")
                continue
            self.assertIn(r["robots_reference"], ("yes", "no"), r["domain"])
            read = date.fromisoformat(r["robots_date"])
            self.assertLessEqual(today - read, MAX_AGE,
                                 f"{r['domain']}: its robots.txt was read on {read}, more than a year ago. Read it again and update the row.")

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

    def test_one_policy_store(self):
        """The blocked list, the built-in outlets and the robots.txt notes live only in the register, and the
        platform rules only in platforms.json. A table written into the script could drift from them."""
        self.assertNotIn("SITE_RULES", self.names, "SITE_RULES must come from load_policy(), not a table in the script")
        for name in ("WORLD_NEWS", "ROBOTS_SIGNALS"):
            self.assertNotIn(name, self.literal, f"{name} must be built from the outlet register, not written into the script")
        for name in ("RESTRICTED", "PRESET_APPROVALS", "API_HOSTS", "CLOSED", "PLATFORM_DOMAINS", "SOURCE_REGISTRY", "OUTLET_FEEDS"):
            self.assertNotIn(name, self.literal, f"{name} must come from references/policy/platforms.json, not a table in the script")
        src = (SKILL / "scripts" / "titus_scraper.py").read_text(encoding="utf-8")
        self.assertIn("_POLICY, SITE_RULES = load_policy()", src)
        self.assertIn("PERMISSIONS = load_permissions()", src)
        self.assertNotIn("PERMISSIONS", self.literal, "PERMISSIONS must come from references/policy/permissions.csv")


if __name__ == "__main__":
    unittest.main()
