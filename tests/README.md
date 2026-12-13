# Tests

Run them from the repository root:

```bash
python -m unittest discover -s tests -v
```

- `test_metadata.py` checks that SKILL.md, the plugin files and the script agree on the skill's name and version, that the script is plain ASCII, and that `requirements.txt` and `environment.yml` list the same core packages.
- `test_plugin_files.py` checks that the plugin files for Claude Code, Codex and ChatGPT give the same name, description and version as the script, that the CHANGELOG has a section for that version, and that each marketplace entry leads to the skill.
- `test_policy_outlets.py` checks `references/policy/outlets.csv`, the outlet register: its columns, a row for every outlet in the built-in list and that list's order, a reason on every blocked, headlines-only or API row, and that the script builds `SITE_RULES`, `WORLD_NEWS` and `ROBOTS_SIGNALS` from it, takes its platform tables from `platforms.json`, and holds no table of its own. It fails when a terms review or a robots.txt read is older than a year: read that outlet's terms or robots.txt again and update the row.
- `test_policy_parity.py` checks that moving the policy into `references/policy/` changed no answer: for every site in the register, the script's rules, holds and robots.txt notes, and the platform tables in their order, must match those recorded from version 2.5.2. It goes once the move is finished.
- `test_selftest.py` runs the script's built-in `selftest`: every collector against canned web responses, and every offline step on synthetic data, ending with sample PDFs. It makes no network calls and takes a few minutes. Set `SELFTEST_DIR` to keep its output.

Install the packages in `requirements.txt` (or `environment.yml`) and `pypdf` first.
