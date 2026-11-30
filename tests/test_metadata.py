"""The plugin files, SKILL.md and the script agree on the skill's name and version."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "titus-scraper"


def frontmatter() -> dict:
    """The SKILL.md header read the way a YAML parser reads it. Claude, ChatGPT and Codex parse it as YAML,
    so a plain value is cut at " #" (a comment) and breaks at ": ". This reader follows those rules for the
    flat key: value lines a skill header uses, so a value that a YAML parser would cut shows up shorter here."""
    head = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
    out = {}
    for line in head.strip().splitlines():
        key, _, val = line.partition(":")
        val = val.strip()
        if val.startswith('"'):
            m = re.match(r'"((?:[^"\\]|\\.)*)"\s*(#.*)?$', val)
            assert m, f"unterminated quoted value for {key}"
            val = m.group(1).replace('\\"', '"').replace("\\\\", "\\")
        elif val.startswith("'"):
            m = re.match(r"'((?:[^']|'')*)'\s*(#.*)?$", val)
            assert m, f"unterminated quoted value for {key}"
            val = m.group(1).replace("''", "'")
        else:
            val = re.split(r"\s#", val, 1)[0].rstrip()
            assert ": " not in val, f"plain value for {key} contains ': ', which YAML can't read"
        out[key.strip()] = val
    return out


class MetadataTest(unittest.TestCase):
    def test_skill_name(self):
        head = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
        self.assertRegex(head, r"(?m)^name: *titus-scraper *$")
        self.assertRegex(head, r"(?m)^description: *\S")

    def test_frontmatter_fits_the_agent_skills_limits(self):
        # The open Agent Skills format, used by Claude, ChatGPT and Codex, allows a name of up to 64 characters
        # and a description of up to 1,024. Longer ones can be rejected on upload.
        fm = frontmatter()
        name, desc = fm["name"], fm["description"]
        self.assertLessEqual(len(name), 64)
        self.assertLessEqual(len(desc), 1024, f"description is {len(desc)} characters")
        self.assertRegex(name, r"^[a-z0-9]+(-[a-z0-9]+)*$")

    def test_description_survives_yaml_parsing(self):
        # A plain description with " #" in it (such as "#MAGA") is cut there, because YAML reads the rest as a
        # comment. Quoting the value keeps it whole. Check that the parsed description is the full sentence.
        desc = frontmatter()["description"]
        self.assertGreater(len(desc), 400, f"description parsed as only {desc!r}")
        self.assertTrue(desc.endswith("."), f"description parsed as {desc[-80:]!r}")
        self.assertIn("#MAGA", desc)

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
