# titus-scraper

titus-scraper is a skill for Claude, ChatGPT, and a command-line tool for anyone, that studies a hashtag, a topic or a public account across public social posts and news, or compares two to four topics side by side. Give it `#BlackLivesMatter`, a list of spellings such as `#MakeAmericaGreatAgain,#MAGA,#maga`, "Make America Great Again" or `user@mastodon.social`, and it collects public posts and articles through official APIs, feeds and sitemaps, audits the data, analyses the text, and produces one PDF: a news-style blog post on what people said and what the news reported, with seven key figures, every important finding and the ten most relevant sources. `report --full` adds the full analysis report behind it.

It reads public material only, through the routes each source offers for machines, and only from the sources you approve in the study's source registry (`sources.csv`) after reading their terms. It doesn't log in on anyone's behalf, get around a paywall, a rate limit or a block, or use scraping tools such as snscrape. These checks lower the risk. They don't settle it: a page you can reach is not a page you may use. You still read each source's terms, approve it in `sources.csv`, and decide what the study may do with the material.

## Sources

| Kind | Sources |
|---|---|
| Social | Bluesky, Mastodon (several servers). YouTube and Reddit with the approval each one needs. Threads and Instagram are blocked, API included |
| News APIs | GDELT, The New York Times (Article Search and Archive API, metadata only). The Guardian API only under a licence from the Guardian |
| World news | the outlets of the countries you name, from a list of about 170 English-language outlets (GhanaWeb, TV3 News, Punch, The Hindu, ABC Australia and more), plus any site with `--site`, through their public sitemaps and feeds, with no key |
| Blogs | WordPress.com tag feeds built from the query, and any RSS or Atom feed: personal sites, Substack. Medium is blocked |

Every source needs an approved row in `sources.csv`. `init` writes the file, and `init --approve gdelt,mastodon,bluesky --reviewer NAME` fills in ready-made approvals for those three. Approve the rest by hand after reading each one's terms. An approved row needs:

- `decision` set to `approve`, plus `reviewer` and `date_checked` (YYYY-MM-DD)
- `basis`: what the approval rests on. `operator` is your own reading of the terms, `ethics` an ethics board's decision, `platform` the platform's written approval and `licence` the rightsholder's. Any basis but `operator` needs `approval_ref` naming it, and restricted sources (Reddit, YouTube, the Guardian, NYT) can't rest on `operator`
- `purpose` (optional): the steps the approval covers, such as `count, stats, publish`. Blank or `all` covers every step

Each row covers its exact host only, with or without `www.`. A subdomain such as `feeds.npr.org` needs its own approved row. `collect --dry-run` lists what would run and which hosts it would contact, without sending anything. The blocked list in the outlet register keeps out Google News, Reuters, AP, the BBC, Al Jazeera, the NYT website and feeds and The Guardian's website, and keeps Medium, GhanaWeb and MyJoyOnline to headlines. The platform rules in `platforms.json` keep out Threads and Instagram by any route, their APIs included.

Article text from news sites comes through `fetch-text`, only for the sites you approve as `fulltext:<domain>` after reading their terms. The tool checks each page and each redirect against robots.txt (and treats a site whose robots.txt can't be read as closed), checks for paywalls, spaces requests to a site at least 10 seconds apart, and a block stops all requests to that site.

When a source needs a key or login that isn't set, the run skips it and carries on with the other approved sources. `access_report.md` lists each skipped source, why, and how to add the key. X, LinkedIn, Facebook and TikTok have no free official route to public posts, so they are left out and the report says so.

## What the analysis covers

- A written protocol and source registry before collection (`init`)
- A query dictionary that keeps exact hashtags, phrases and counter-tags apart, so you can report results per match type. One topic can take many hashtags in any case (`#MAGA`, `#maga`, `#MakeAmericaGreatAgain`), merged case-insensitively
- `compare` for two to four topics: volume and peaks, tone and stance side by side with 95% intervals for each difference, distinctive words, and overlap (shared posts, accounts active on both, shared hashtags), in one PDF with a comparison post
- A request log with a checksum for every response and no secrets, and the raw responses themselves with `--keep-raw`
- Cleaning that keeps raw, normalised and model versions of the text, merges exact and near-duplicates (MinHash), sets reposts aside and flags suspect accounts
- A data-quality audit before any model runs: exclusions per source, gaps, failed requests, account and outlet concentration, source overlap
- Sentiment, emotion and stance with 95% intervals, topics (BERTopic plus an NMF baseline with a stability score), keyness, word and hashtag networks, entities and descriptives
- Main headlines: the stories the most outlets ran, grouped across outlets, with links
- A directed word network built from all the collected text: arrows show which words follow which, and line width shows how often
- English video transcripts (with your approval, on your own computer) added to their posts before analysis
- `collect --max-posts N` for a total number of posts across all sources, which replaces the default cap of 5,000 posts per search string on each source
- A blog post that ends its evidence with a synthesis section, "What it all adds up to"
- A report that holds the blog post by default, as a PDF or, with `report --format`, as Microsoft Word (.docx), Markdown, a self-contained HTML page or LaTeX (.tex), with seven key figures and their explanations (posts over time, an oval word cloud, the most used words, the word network, the hashtag network, the tone of coverage by platform and sentiment over time) and the 10 most relevant sources linked. `report --full` adds the analysis report, and `--max-sources` changes the number of sources
- Robustness checks that recompute the headline numbers on other reasonable versions of the data
- Two-coder validation with Cohen's kappa, Krippendorff's alpha, macro-F1, per-class scores and error-corrected shares
- `purge` for platform retention rules and deletion requests, reaching the tables, packets and caches built from the deleted posts. Reports and blog drafts already written must be rebuilt
- `recheck` before publishing, to drop posts that were deleted since collection
- `export`, which writes the only folder meant to be shared: the report and aggregate tables with small counts hidden
- An ethics review recorded at setup (`init --ethics`), and a retention period that every command enforces when it runs. `purge --expired` applies it from a daily scheduled job, so a folder nobody opens is purged too
- An outlet register for the news outlets, and checks for machine-readable opt-outs (TDMRep, RSL licences, `noai` and `noindex`)
- Three policy files in `references/policy/`, kept apart from the code:
  - `outlets.csv`, the outlet register: each outlet's terms verdict, AI use, robots.txt notes and the dates they were read, plus the blocked list, so the two can't disagree
  - `platforms.json`: the rules for each source and platform, such as restricted and closed platforms and the hosts each API may contact
  - `permissions.csv`: the permission table
- A permission table with seven steps: `count`, `stats`, `model`, `embed`, `llm` (what Claude reads), `transcribe` and `publish` (the report's source list). For each reason an item can have, such as terms that forbid AI use or unknown AI use, it says whether each step may use the item. `analyze` labels every item with its reasons, and each step checks the label before it runs
- `policy-audit`, which lists every source's approval, basis, purpose, expiry, retention and hosts without sending a request, and what the permission table denies or holds for review, and `policy-refresh`, which reads robots.txt and the terms pages again, records their dates and hashes, and proposes changes to the outlet register in `policy_proposals.csv` for you to check
- Provenance on each item (the collector, the approval behind it, when it expires, the publisher and the route), and approvals that expire after a year

## Install

The simplest way to install is to copy this repository's link, https://github.com/Dr-Titus100/titus-scraper.git, into Claude, Claude Code, ChatGPT or Codex and ask it to help you install the skill. It will handle the installation for you, or walk you through any step it can't do itself. To install it yourself, follow the steps below.

Each release on the [Releases page](https://github.com/Dr-Titus100/titus-scraper/releases) includes `titus-scraper.zip`, which holds the skill folder. The same zip works in claude.ai, the Claude desktop app and ChatGPT. Upload it as it is, without unzipping it.

### Claude (claude.ai and the desktop app)

1. In Settings, open Capabilities, and turn on Create and edit files ("Code execution and file creation" in older layouts).
2. Open [Plugins > Skills](https://claude.ai/plugins), choose "Skills", click "Add" > "Upload plugin" and select `titus-scraper.zip`.
3. Turn the skill on in your skills list. Then ask Claude, for example, "Use titus-scraper to study #BlackLivesMatter on Bluesky, Mastodon, GDELT and GhanaWeb over the last six months".

Claude's code sandbox can limit which websites the tool reaches. For a full study, Claude Code, Codex or the command line on your own computer works best.

### Claude Code

Add this repository as a plugin marketplace and install the plugin:

```
/plugin marketplace add Dr-Titus100/titus-scraper
/plugin install titus-scraper@titus-scraper
```

You can also copy the skill folder in by hand:

```
git clone https://github.com/Dr-Titus100/titus-scraper.git
cp -r titus-scraper/skills/titus-scraper ~/.claude/skills/
```

### ChatGPT

ChatGPT has two ways in.

- **Upload the skill.** In the sidebar, select Plugins, open the Skills tab, select Add, then select "Upload from your computer" and choose `titus-scraper.zip`. OpenAI lists skills for Business, Enterprise, Healthcare and Edu workspaces, and a workspace admin may need to turn them on. OpenAI's guide is [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt).
- **Install the plugin in the desktop app.** In Work mode, open the Plugins Directory, select Add, then Add Marketplace, and enter `Dr-Titus100/titus-scraper`. Titus Scraper then appears under its own source, ready to install. If you already ran the Codex command below, the source is there already. Restart the app if it doesn't appear.

The plugin isn't in OpenAI's public Plugins Directory, so ChatGPT on the web can't install it from a search.

As in claude.ai, ChatGPT's code environment can limit which websites the tool reaches, so the tool may miss some sources there. Codex or the command line on your own computer runs a full study.

### Codex

Add this repository as a plugin marketplace and install the plugin:

```
codex plugin marketplace add Dr-Titus100/titus-scraper
codex plugin add titus-scraper@titus-scraper
```

The second command installs the plugin. To install it from a menu instead, after the first command:

1. Run `codex` in your terminal to start a Codex session.
2. Type `/plugins` in that session to open the plugin browser, which lists plugins by marketplace.
3. Find Titus Scraper in the list, under its own marketplace of the same name, and install it.

To update it later, run `codex plugin marketplace upgrade titus-scraper`. OpenAI's guide is [Package your plugin](https://developers.openai.com/plugins/build/plugins).

To copy the skill folder in by hand instead, put it in `~/.agents/skills` in your home folder, or in `.agents/skills` inside a project:

```
git clone https://github.com/Dr-Titus100/titus-scraper.git
mkdir -p ~/.agents/skills
cp -r titus-scraper/skills/titus-scraper ~/.agents/skills/
```

Either way, install the Python packages next, as in the Command line section below. The collectors read websites, so Codex needs network access when it runs them. If its sandbox blocks the network, allow access when Codex asks, or change the sandbox setting for the session. OpenAI's guide is [Build skills](https://developers.openai.com/codex/build-skills).

### Command line

Clone the repository and install the Python packages with pip or with conda. `requirements.txt` and `environment.yml` list the same packages, so use whichever you already work with.

With pip (Python 3.10 or newer), in a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate` instead.

With conda (Anaconda, Miniconda or Miniforge):

```bash
conda env create -f environment.yml
conda activate titus-scraper
```

After a new release, update the environment with `pip install -r requirements.txt` or `conda env update -f environment.yml --prune`.

Then run the self-test:

```bash
python skills/titus-scraper/scripts/titus_scraper.py selftest --data runs/selftest
```

The self-test runs every collector against canned responses and every offline step on synthetic data, and writes a sample PDF. The transformer models, Reddit and video transcription are optional, and both files list them as comments. Uncomment the ones you need and run the install or update command again. Without the transformer models the tool still runs the lexical analysis, VADER sentiment and NMF topics.

## A study from start to finish

```bash
export TITUS_SCRAPER_CONTACT="you@example.org"   # identifies your requests to sites
Q=(--type hashtag --value BlackLivesMatter --alias "#BLM" --counter "#AllLivesMatter" --exclude "bureau of land management")

python skills/titus-scraper/scripts/titus_scraper.py init     "${Q[@]}" --platforms bluesky,mastodon,gdelt,sitemaps --site ghanaweb.com \
                                            --approve gdelt,mastodon,bluesky --reviewer "Your Name" --data runs/blm
# read the terms of sitemaps and of ghanaweb.com, then set decision=approve, basis, reviewer and date_checked on their rows in runs/blm/sources.csv
python skills/titus-scraper/scripts/titus_scraper.py collect  "${Q[@]}" --platforms bluesky,mastodon,gdelt,sitemaps --site ghanaweb.com \
                                            --since 2026-05-01 --until 2026-11-01 --data runs/blm --dry-run   # what would run
python skills/titus-scraper/scripts/titus_scraper.py collect  "${Q[@]}" --platforms bluesky,mastodon,gdelt,sitemaps --site ghanaweb.com \
                                            --since 2026-05-01 --until 2026-11-01 --data runs/blm
python skills/titus-scraper/scripts/titus_scraper.py audit    "${Q[@]}" --since 2026-05-01 --until 2026-11-01 --data runs/blm
python skills/titus-scraper/scripts/titus_scraper.py analyze  "${Q[@]}" --since 2026-05-01 --until 2026-11-01 --stance-target "the Black Lives Matter movement" --data runs/blm
python skills/titus-scraper/scripts/titus_scraper.py digest   --data runs/blm
python skills/titus-scraper/scripts/titus_scraper.py sample   --data runs/blm --tasks stance,sentiment --n 300   # two people label, then:
python skills/titus-scraper/scripts/titus_scraper.py agree    --data runs/blm --tasks stance,sentiment
python skills/titus-scraper/scripts/titus_scraper.py score    --data runs/blm --tasks stance,sentiment
python skills/titus-scraper/scripts/titus_scraper.py report   --data runs/blm --blog runs/blm/outputs/blog.md   # add --format docx, md, html or tex for Word, Markdown, a web page or LaTeX
```

To compare two topics, run the steps above for each topic in its own folder with the same window and sources, then:

```bash
python skills/titus-scraper/scripts/titus_scraper.py compare --runs runs/blm runs/maga --labels "Black Lives Matter" "Make America Great Again" --data runs/blm-vs-maga
python skills/titus-scraper/scripts/titus_scraper.py report  --data runs/blm-vs-maga --blog runs/blm-vs-maga/outputs/blog.md
```

### Upgrading to 2.7.0

Run folders made with an older version have no `basis` column in `sources.csv`, so their approvals stop counting. Run `init` on the folder again with the same options. It adds the `basis` and `purpose` columns and keeps every decision. Then fill in `basis` for each approved row. `policy-audit --data FOLDER` lists each row that still needs one.

With Claude, the skill writes `blog.md` itself after reading the material. Without Claude, write it yourself from `reading_packet.md`, `audit.md` and `summary.json`. [SKILL.md](skills/titus-scraper/SKILL.md) describes the newsroom approach the skill follows.

## How many posts

By default, every search on every source stops at 5,000 posts. A search here is one hashtag or phrase on one source, such as #BlackLivesMatter on Mastodon, so a study with five hashtags and phrases can still collect up to 25,000 posts from one source. Most sources list their newest posts first, so a busy hashtag that passes 5,000 loses the start of the window. The audit shows that as empty early weeks.

To set the number yourself, use `--max-posts`. It is a total across all sources together, and it replaces the default cap:

```bash
python skills/titus-scraper/scripts/titus_scraper.py collect --type hashtag --value BlackLivesMatter --max-posts 100 --since 2026-05-01 --until 2026-11-01 --data runs/blm
```

The run shares the total evenly among the sources that can run (sources without a key or an approval don't count). A source that returns fewer than its share passes the rest to the sources after it. A source that returns more keeps posts spread evenly across the window, from the earliest to the latest. `manifest.jsonl` records each source's share.

With Claude, ask in plain words, such as "I need 100 posts" or "get about 2,000 posts from all sources", and the skill passes the number as `--max-posts`. `--limit N` changes the per-search cap from 5,000 to N, for example to collect more from one busy hashtag without setting a total.

## Keys

Set these as environment variables for the sources you use: `BSKY_HANDLE` and `BSKY_APP_PASSWORD`, `YOUTUBE_API_KEY`, `GUARDIAN_API_KEY`, `NYT_API_KEY`, `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` and `REDDIT_USER_AGENT` (in Reddit's form `<platform>:<app id>:<version> (by /u/<username>)`). Mastodon, GDELT, feeds and sitemaps need none. Every source, with a key or without, also needs its approval in `sources.csv`. `python skills/titus-scraper/scripts/titus_scraper.py check` shows which sources are ready.

## Using it responsibly

Read [references/ethics.md](skills/titus-scraper/references/ethics.md) before publishing. In short: lead with aggregates, name and quote public figures and organisations but not ordinary users, never publish the raw dataset, honour deletion requests with `purge`, run `recheck` before publishing, share only the `public/` folder that `export` writes, and follow each source's terms. YouTube items are deleted automatically 30 days after collection, and Guardian items after 24 hours. Display names of social accounts aren't stored by default, and `report` stops when the blog post names an account that isn't recorded as a public figure. Platform rules change often, so check each source's terms before each study and record the check in `sources.csv`.

**Your responsibility as a user.** Sites marked as allowed in the outlet register were allowed on the release date of this version, based on their terms and robots.txt on the date each row shows. Terms, robots.txt files and AI-use rules change. Before you collect from a site, confirm that it still allows automated collection. If it doesn't, get written permission from the site or the rightsholder first. The author of this skill takes no responsibility for collection from sites that don't allow it, or for any other misuse of the tool.

## Repository layout

```
titus-scraper/
├── .claude-plugin/
│   ├── plugin.json            the plugin manifest for Claude Code
│   └── marketplace.json       lets /plugin marketplace add install it
├── .agents/plugins/
│   └── marketplace.json       lets Codex and the ChatGPT desktop app install it
├── plugin.json                the plugin manifest for Codex and ChatGPT
├── skills/titus-scraper/      the skill, and the contents of the release zip
│   ├── SKILL.md               the skill's instructions for Claude
│   ├── scripts/
│   │   └── titus_scraper.py   the tool, one Python file
│   └── references/            protocol, sources, methods, validation, ethics
│       └── policy/            outlets.csv, platforms.json and permissions.csv
├── tests/                     metadata, plugin file and policy file checks, and the offline self-test
├── .github/workflows/         tests on every push and pull request, and the release zip
├── requirements.txt           Python packages for pip
├── environment.yml            the same packages for conda
├── CHANGELOG.md
├── CLAUDE.md                  rules for working on this repository
└── LICENSE                    MIT
```

## Licence

MIT. See `LICENSE`.
