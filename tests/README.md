# Tests

Run them from the repository root:

```bash
python -m unittest discover -s tests -v
```

- `test_metadata.py` checks that SKILL.md, the plugin files and the script agree on the skill's name and version, that the script is plain ASCII, and that `requirements.txt` and `environment.yml` list the same core packages.
- `test_plugin_files.py` checks that the plugin files for Claude Code, Codex and ChatGPT give the same name, description and version as the script, that the CHANGELOG has a section for that version, and that each marketplace entry leads to the skill.
- `test_terms_register.py` checks that `references/terms_register.csv`, the one policy file, has a row for every news outlet the script knows, that every blocked, headlines-only or API row gives its reason, that the script builds `SITE_RULES` from it and holds no table of its own, and that no review is older than a year. When it fails for an old review, read that outlet's terms again and update the row.
- `test_selftest.py` runs the script's built-in `selftest`: every collector against canned web responses, and every offline step on synthetic data, ending with sample PDFs. It makes no network calls and takes a few minutes. Set `SELFTEST_DIR` to keep its output.

Install the packages in `requirements.txt` (or `environment.yml`) and `pypdf` first.
