"""The plugin files, SKILL.md and the script agree on the skill's name and version."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "titus-scraper"


class MetadataTest(unittest.TestCase):
    def test_skill_name(self):
        head = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
        self.assertRegex(head, r"(?m)^name: *titus-scraper *$")
        self.assertRegex(head, r"(?m)^description: *\S")

    def test_frontmatter_fits_the_agent_skills_limits(self):
        # The open Agent Skills format, used by Claude, ChatGPT and Codex, allows a name of up to 64 characters
        # and a description of up to 1,024. Longer ones can be rejected on upload.
        head = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
        name = re.search(r"(?m)^name: *(.+?) *$", head).group(1)
        desc = re.search(r"(?m)^description: *(.+?) *$", head).group(1)
        self.assertLessEqual(len(name), 64)
        self.assertLessEqual(len(desc), 1024, f"description is {len(desc)} characters")
        self.assertRegex(name, r"^[a-z0-9]+(-[a-z0-9]+)*$")

    def test_versions_agree(self):
        script = (SKILL / "scripts" / "titus_scraper.py").read_text(encoding="utf-8")
        version = re.search(r'^VERSION = "([^"]+)"', script, re.M).group(1)
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["name"], "titus-scraper")
        self.assertEqual(plugin["version"], version)
        self.assertEqual([p["version"] for p in market["plugins"] if p["name"] == "titus-scraper"], [version])

    def test_script_is_plain_ascii(self):
        raw = (SKILL / "scripts" / "titus_scraper.py").read_bytes()
        self.assertTrue(all(b < 128 for b in raw), "titus_scraper.py must stay plain ASCII")

    def test_requirement_files_list_the_same_core_packages(self):
        req = {re.split(r"[<>=]", l.strip())[0].lower() for l in (ROOT / "requirements.txt").read_text().splitlines()
               if l.strip() and not l.lstrip().startswith("#")}
        env = (ROOT / "environment.yml").read_text().lower()
        missing = [p for p in req if not re.search(rf"(?m)^\s*- {re.escape(p)}\b", env)]
        self.assertEqual(missing, [], "packages in requirements.txt but not in environment.yml")


if __name__ == "__main__":
    unittest.main()
