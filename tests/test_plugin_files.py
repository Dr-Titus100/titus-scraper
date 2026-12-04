"""The plugin files for Claude Code, Codex and the ChatGPT desktop app: valid JSON, one name, one version,
the same version as the script, and paths that lead to the skill."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "titus-scraper"
SKILL_MD = Path("skills") / NAME / "SKILL.md"

CLAUDE_PLUGIN = ".claude-plugin/plugin.json"
CLAUDE_MARKETPLACE = ".claude-plugin/marketplace.json"
OPENAI_PLUGIN = "plugin.json"
OPENAI_MARKETPLACE = ".agents/plugins/marketplace.json"

# The fields the Agent Plugins 1.0.0 schema allows at the top of plugin.json. It rejects any other key.
AGENT_PLUGIN_KEYS = {"$schema", "name", "version", "description", "author", "homepage",
                     "repository", "license", "keywords", "extensions"}
AGENT_PLUGIN_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"


def load(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def leads_to_skill(path: str) -> bool:
    """True when a marketplace path, read from the repository root, holds the skill."""
    return (ROOT / path / SKILL_MD).is_file()


class SameNameAndVersion(unittest.TestCase):
    def test_every_file_names_the_plugin_the_same(self):
        self.assertEqual(load(CLAUDE_PLUGIN)["name"], NAME)
        self.assertEqual(load(OPENAI_PLUGIN)["name"], NAME)
        self.assertEqual([p["name"] for p in load(CLAUDE_MARKETPLACE)["plugins"]], [NAME])
        self.assertEqual([p["name"] for p in load(OPENAI_MARKETPLACE)["plugins"]], [NAME])

    def test_every_file_gives_the_script_version(self):
        script = (ROOT / "skills" / NAME / "scripts" / "titus_scraper.py").read_text(encoding="utf-8")
        version = re.search(r'^VERSION = "([^"]+)"', script, re.M).group(1)
        versions = {
            CLAUDE_PLUGIN: load(CLAUDE_PLUGIN)["version"],
            CLAUDE_MARKETPLACE: load(CLAUDE_MARKETPLACE)["plugins"][0]["version"],
            OPENAI_PLUGIN: load(OPENAI_PLUGIN)["version"],
        }
        self.assertEqual(set(versions.values()), {version}, versions)
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")

    def test_the_changelog_has_a_section_for_the_version(self):
        version = load(OPENAI_PLUGIN)["version"]
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertRegex(changelog, r"(?m)^## " + re.escape(version) + r" \(")

    def test_both_manifests_give_the_same_description(self):
        self.assertEqual(load(OPENAI_PLUGIN)["description"], load(CLAUDE_PLUGIN)["description"])


class OpenAIPlugin(unittest.TestCase):
    def test_the_manifest_uses_only_agent_plugins_fields(self):
        manifest = load(OPENAI_PLUGIN)
        self.assertEqual(manifest["$schema"], AGENT_PLUGIN_SCHEMA)
        self.assertLessEqual(set(manifest), AGENT_PLUGIN_KEYS)
        self.assertRegex(manifest["name"], r"^[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?$")

    def test_the_listing_text_fits(self):
        interface = load(OPENAI_PLUGIN)["extensions"]["com.openai"]["interface"]
        self.assertLessEqual(len(interface["shortDescription"]), 125)
        for key in ("displayName", "developerName", "category", "longDescription"):
            self.assertTrue(interface[key], key)
        self.assertTrue(interface["defaultPrompt"])

    def test_the_marketplace_entry_is_complete_and_leads_to_the_skill(self):
        for entry in load(OPENAI_MARKETPLACE)["plugins"]:
            source = entry["source"]
            self.assertEqual(source["source"], "local")
            self.assertTrue(source["path"].startswith("./"), source["path"])
            self.assertTrue(leads_to_skill(source["path"]), source["path"])
            self.assertIn("installation", entry["policy"])
            self.assertIn("authentication", entry["policy"])
            self.assertTrue(entry["category"])


class ClaudePlugin(unittest.TestCase):
    def test_the_marketplace_entry_leads_to_the_skill(self):
        for entry in load(CLAUDE_MARKETPLACE)["plugins"]:
            self.assertTrue(leads_to_skill(entry["source"]), entry["source"])


if __name__ == "__main__":
    unittest.main()
