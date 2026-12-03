# Tests

Run them from the repository root:

```bash
python -m unittest discover -s tests -v
```

- `test_metadata.py` checks that SKILL.md, the plugin files and the script agree on the skill's name and version, that the script is plain ASCII, and that `requirements.txt` and `environment.yml` list the same core packages.
- `test_terms_register.py` checks that `references/terms_register.csv` has a row for every news outlet the script knows and every blocked site, agrees with `SITE_RULES`, and holds no review older than a year. When it fails for an old review, read that outlet's terms again and update the row.
- `test_selftest.py` runs the script's built-in `selftest`: every collector against canned web responses, and every offline step on synthetic data, ending with sample PDFs. It makes no network calls and takes a few minutes. Set `SELFTEST_DIR` to keep its output.

Install the packages in `requirements.txt` (or `environment.yml`) and `pypdf` first.
