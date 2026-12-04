# Working on titus-scraper

## Branches
- Push every change to the `dev` branch. Don't create a new branch for each change.
- Before you start, bring `dev` up to date with `main`.
- Never push to `main`. Open a pull request from `dev` to `main`, assign it to the repository owner, and let the owner review and merge it. Don't merge it yourself and don't turn on auto-merge.
- `main` is protected: changes reach it only through a pull request, and the `selftest` check must pass. Never force-push.
- The repository owner publishes releases.

## Layout
- The skill is `skills/titus-scraper/`: `SKILL.md`, `scripts/titus_scraper.py` and `references/`. The release zip holds that folder and nothing else.
- `.claude-plugin/` makes the repository a Claude Code plugin marketplace, and `plugin.json` with `.agents/plugins/marketplace.json` makes it one for Codex and the ChatGPT desktop app. Keep the version in `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `plugin.json` and `VERSION` in the script the same. `tests/test_plugin_files.py` checks them.
- `requirements.txt` and `environment.yml` list the same packages. Change both together.
- The skill has to load in Claude, ChatGPT and Codex. Keep SKILL.md in the open Agent Skills format: a `name` of up to 64 characters (lower case and hyphens) and a `description` of up to 1,024 characters. `tests/test_metadata.py` checks both.

## Writing
- Everything you write here follows the titus-humanizer rules: no em dashes, no semicolons, no "not X, but Y" framing and no slogans.

## Checks before you push
- `python -m unittest discover -s tests -v` (the offline self-test takes a few minutes).
- `titus_scraper.py` stays plain ASCII. Write special characters as `\u` escapes.
- Never commit collected data: run folders, outputs, raw responses or PDFs made from real studies.
- Remove `__pycache__` folders before you commit.
- A change to the script needs a CHANGELOG entry under "Unreleased".
