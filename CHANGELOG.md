# Changelog

## 2.7.0 (13 December 2026)

This release decides, step by step, what the tool may do with each item it collects. A permission table, `references/policy/permissions.csv`, says what counting, statistics, the local models, the embeddings, Claude, transcription and the source list may each do with an item, by the reasons the item has. `analyze` labels every item, and every step checks the label before it runs. Each approval in `sources.csv` now says what it rests on (`basis`) and which steps it covers (`purpose`). What the models and Claude see is unchanged, apart from transcription, which now leaves out videos from outlets whose terms or robots.txt forbid AI use, or whose AI use is unknown.

Before you upgrade: approvals in a run folder made with an older version stop counting until each approved row has a `basis`. Run `init` on the folder to add the `basis` and `purpose` columns (every decision is kept), then fill in `basis`. `policy-audit` lists each row that needs one.

- A permission table, `references/policy/permissions.csv`, now says what each step may do with an item: the local models, the embeddings behind the topic model, and what Claude reads. Each reason an item can have (blocked, terms, robots, claude, unknown, mastodon, publication, youtube) gets allow, deny or review in each column. The checks behind `analyze` and `digest` read the table, and an item can now carry several reasons. The table matches what the script did before, and a parity test checks the answers for every site and platform against 2.6.0.
- The embeddings behind BERTopic have their own check (`embed`), separate from the other models.
- `analyze` and `digest` stop when a policy file can't be read, as collecting already did.
- `policy-audit` lists what the permission table denies or sends for review.
- The permission table now has seven steps: `count`, `stats`, `model`, `embed`, `llm`, `transcribe` and `publish`. Counts, statistics, transcription and the report's source list each check it before they run.
- `analyze` labels every item with its permission reasons (the `permission_reasons` column of `posts_analyzed.parquet`). Each later step follows the label or the policy as it is now, whichever is stricter.
- `videos` and `transcribe` leave out videos posted by outlets whose terms or robots.txt forbid AI use, or whose AI use is unknown. Before, only the video host's approval was checked.
- `transcribe` stops when a policy file can't be read.
- Each `sources.csv` approval now needs a `basis`: `operator` (your own reading of the terms), `ethics`, `platform` or `licence`. Any basis but `operator` needs `approval_ref`, and restricted sources can't rest on `operator`. A row with no basis isn't approved, so an older run folder needs `init` run again to add the column, and a basis for each approved row. `init --approve` writes `operator` for the ready-made approvals.
- A new `purpose` column limits an approval to some steps, such as `count, stats, publish`. Items whose row's purpose leaves out a step skip it. Blank or `all` covers every step.
- `policy-audit` shows each row's basis and purpose.
- The parity test is gone. It checked that the move into the permission table changed no answer.

## 2.6.0 (13 December 2026)

This release moves the tool's policy out of the script into two files in `references/policy/`: `outlets.csv` for outlets and sites, and `platforms.json` for sources and platforms. What gets collected and held is the same as in 2.5.2. If you kept a copy of `references/terms_register.csv` or edited it, move your changes into `references/policy/outlets.csv`.

- The outlet register moved to `references/policy/outlets.csv` (it was `references/terms_register.csv`) and now holds every fact about outlets and sites. Two tables came out of the script and into it: the built-in outlet list, as a `builtin_order` column, and what each site's robots.txt said about AI use, as the `robots_ai`, `robots_claude`, `robots_reference` and `robots_date` columns. The script checks the new columns when it starts, like the others. Nothing about what gets collected or held changed: a parity test checked every site's answers against those of 2.5.2 while the move was under way.
- The platform rules moved out of the script into `references/policy/platforms.json`: the restricted and closed platforms, the preset approvals, each source's API hosts, docs, terms page and notes, each platform's register domain, and the outlet feeds. The script checks the file against its schema when it starts. If it can't be read, every request is refused and nothing is approved. The parity test covered these tables too, in their order.
- `policy-refresh` now compares what it reads with the outlet register and writes the differences to `policy_proposals.csv` in the run folder: new robots.txt signals or dates, terms to read again, and rows to add. It never edits `references/policy/`. `policy-audit` sums up the two policy files and lists this run's register reads that are more than 335 days old.
- The parity test came out now that the move is done.
- The docs call it the outlet register. `test_terms_register.py` is now `test_policy_outlets.py`, and it also fails when a robots.txt read is more than a year old.

## 2.5.2 (12 December 2026)

This release enforces the conditions written in `sources.csv`, adds dated terms rows for the social APIs, keeps outlets whose AI use is unknown out of the models, and makes each approval cover its exact host only. Any subdomain you read now needs its own approved row, for example `site:feeds.npr.org` for NPR's feed.

- The three Meta API rows of the terms register (graph.threads.com, graph.threads.net and graph.facebook.com) had an unquoted comma in their clause, so each row had 11 columns. Their clause is quoted now, and the register check refuses any row that doesn't have exactly 10 columns.
- The terms register has dated rows for the social APIs, read on 12 December 2026: `reddit.com` (Reddit Data API, `ai_use=forbidden`), `content.guardianapis.com` (Guardian Content API, `ai_use=forbidden`), `bsky.social` and `bsky.app` (Bluesky, `ai_use=allowed`) and `googleapis.com` (YouTube Data API, `ai_use=allowed`). `theguardian.com` now reads `ai_use=forbidden`. Reddit and Guardian items stay in the counts and out of the reading packet and the models.
- The models skip items whose outlet's AI use is unknown, as the reading packet already did. `analyze --include-unknown-ai` scores them. With the built-in outlets, 30 news sites now go through the models instead of 61.
- `allowed_fields` and `publication_rule` in `sources.csv` are enforced. `collect` empties or shortens the fields a source doesn't allow. `report` and `export` stop when the blog post leaves out a name to cite, quotes a source that allows no quotes, or the data holds items from a source that allows no publication. Items from a `counts only` source stay out of the reading packet and the report's source lists. A word or clause the script can't enforce makes the approval fail. A rule keeps governing the items its row let in after the approval expires, and an article whose text came through `fetch-text` follows its `fulltext:` row's rule too. Each item's `publisher` now holds its outlet's, server's or platform's domain, so the terms register still applies when `allowed_fields` drops the link.
- An approved row covers its exact host only, with or without `www.`. `site:example.com` no longer approves `news.example.com`: each subdomain needs its own approved row. collect, fetch-text and transcribe refuse a subdomain without one, and the refusal says so. The `decision=reject` rows that kept a subdomain out are no longer needed.

## 2.5.1 (11 December 2026)

This release checks the terms and robots.txt of all but 6 of the outlets the script knows, blocks Threads and Instagram completely, and makes the hold on outlets whose AI use is unknown visible. 78 of the 165 built-in outlets now give headlines only, 20 are never contacted, and 20 reach the text Claude reads by default.

AI use in the terms register.

- The terms of 81 news outlets and services were read for what they say about AI, machine learning, data mining and automated collection, and their rows were filled in in `references/terms_register.csv` (date read 11 December 2026).
- 31 news outlets and the four default Mastodon servers now read `allowed` and `ai_use=allowed`: their terms say nothing about AI or scraping. Their news items can reach the reading packet without `digest --include-unknown-ai`. They include Citi Newsroom, Premium Times, TheCable, Daily Maverick, IOL, The Independent, The Hindu, Euronews and ABC (Australia). Items can still be held back for what robots.txt says.
- 45 outlets moved from `unreviewed` to `headlines` and `ai_use=forbidden`, because their terms forbid AI use, data mining or automated collection. They include CNN, NPR, Fox News, NBC News, CBS News, ABC News, Politico, The Hill, The Atlantic, The Economist, The Telegraph, Sky News, RTE, France 24, RFI, CBC, The Globe and Mail, the Times of India, the South China Morning Post, RNZ and Stuff. The script now reads only their headlines and keeps them out of the reading packet.
- GhanaWeb stays `headlines` and now reads `ai_use=forbidden`, like the other headlines-only outlets.
- The three Meta API hosts (graph.threads.com, graph.threads.net and graph.facebook.com) keep `ai_use=unknown`. They are now blocked too (see below).
- 52 outlets were left `unreviewed` at first, because their terms page could not be found or read.
- A second pass the same day visited each of those outlets, plus Punch, and read its terms and its robots.txt:
  - 16 now read `headlines` and `ai_use=forbidden`, because their terms forbid scraping, data mining or reuse without permission: News24, NewsDay, Morocco World News, AllAfrica, Axios, the Tico Times, Kathimerini, the Express Tribune, the Inquirer, Japan Today, the Jakarta Post, the Global Times, the Korea Times, the Korea Herald, NDTV and USA Today.
  - L'Orient Today is now `blocked`, because its robots.txt disallows every crawler it does not name.
  - 3 now read `allowed` and `ai_use=allowed`, because their terms say nothing about scraping or AI: VnExpress, Hong Kong Free Press and the Japan Times.
  - 27 link no terms of use page, so there is nothing to read. They now read `allowed` with `ai_use=unknown`: their headlines and text are collected and counted, but their items stay out of the reading packet until someone finds their terms, or `digest --include-unknown-ai` lets them in. They include Punch, Vanguard, Channels TV, 3News, the Mail & Guardian, the Kyiv Independent, Arab News and Yle.
  - 6 stay `unreviewed`, because their sites answer automated readers with a bot challenge: The Herald (Zimbabwe), Addis Standard, Ahram Online, Sudan Tribune, Nation News and the Jordan Times.
- `references/sources.md` explains the rule used.
- The self-test now uses outlets that are still unreviewed for its "unknown AI use" checks.

The unknown-AI hold is now said out loud.

- `digest` warns in the terminal when it holds news and blog items because nobody has checked their outlets' AI use. The warning gives the number of items and outlets, the main outlets, how many news items are left to read, and the command that includes them.
- The reading packet opens with a "Held back" section that says the same and asks Claude to check with the user before writing.
- `outputs/held_out.json` records these numbers under `unknown_ai`.
- The report's "About the data" section says how many news items were held, from how many outlets, and how to include them. The full PDF report shows it too.
- `SKILL.md` tells Claude to stop before writing the blog post and ask the user whether to go ahead without these items, fill in the outlets' terms first, or run `digest --include-unknown-ai`.

Threads and Instagram are blocked, API included.

- The `threads` and `instagram` sources are closed. `check` and `collect --dry-run` say why, and `collect` no longer tries Threads by default.
- The terms register now blocks graph.threads.com, graph.threads.net and graph.facebook.com, so no request reaches the Threads or Instagram APIs. The websites were already blocked.
- Posts from Threads or Instagram in older run folders stay out of the reading packet and the sentiment, stance and topic models. They still count in the numbers.
- The Threads and Instagram setup steps, keys and API dates are gone from the README, `SKILL.md` and the sources guide.

## 2.5.0 (11 December 2026)

This release finishes the fixes from the two outside compliance reviews. They came in four parts, followed by the items a final review audit found still open. It adds the `policy-audit` and `policy-refresh` commands, one policy file for the blocked list and the terms register, provenance on each item, and stricter approvals.

Fixes for the items the review audit before 2.5.0 found still open.

- Size limits: a response over 50 MB is dropped and logged, and a compressed sitemap that unpacks to more than 200 MB is skipped. Compressed sitemaps are now unpacked from the bytes as received, which also fixes `.xml.gz` sitemaps that were read as broken text.
- `fetch-text` reads HTML pages only (other types are marked `blocked:not-html`), and `--keep-raw` saves a page only after it passes every check.
- RSL: a site whose robots.txt names a licence is refused on every route (feeds, sitemaps, article pages and videos) until its approved row names the licence in `approval_ref`.
- The reading packet and `summary.json` hold back news and blog items from outlets whose AI use nobody has checked (`ai_use=unknown`, or no row in the terms register). `digest --include-unknown-ai` reads them when the user asks.
- Approvals: a `site:`, `fulltext:` or video row for an outlet the terms register hasn't reviewed needs the https address of the terms page in `terms_url`. A `rate_limits` note that names a pace is enforced. A rejected row for a subdomain keeps it out under an approved parent. `policy-audit` lists `allowed_fields` and `publication_rule` as conditions to follow by hand.
- `recheck` contacts only Bluesky's public API and the Mastodon servers approved in `sources.csv`, and lists the links it couldn't check for opening by hand. `export` asks for a new recheck when the last one is more than 7 days old.
- `purge --expired` deletes everything past its storage limit, for a daily scheduled job, so a folder nobody opens is purged too.
- YouTube: the daily quota is counted in units (100 for a search, 1 for the other calls, 10,000 a day) on a Pacific-time day, as YouTube counts it.
- Crawl delays: each one robots.txt asks for is logged in `requests.jsonl` and listed in `access_report.md`. A delay over 60 seconds prints a warning.
- `references/sources.md` explains GDELT as the route for blocked and headlines-only outlets, and the new rules above.
- The self-test covers each of these.

- The local sentiment, emotion, stance, topic and entity models also skip items from sites whose robots.txt says no to AI use (`Content-Signal`, `Content-Usage`, `__usage_ai-training` or an RSL licence). Before, only outlets whose terms forbid AI use were skipped. The items still count everywhere else, and `summary.json` gives the number skipped for each reason.

Compliance fixes from two outside reviews, part 4 of 4: the bigger changes first planned for a later release.

- One policy file. `references/terms_register.csv` gains a `reason` column, and the script builds its blocked list (`SITE_RULES`) from the register's blocked, headlines and API rows. The table in the script is gone, so the two can't drift apart. The script checks every row when it starts, and refuses every request while a row is wrong.
- nation.africa and monitor.co.ug: I read Nation Media Group's terms, which cover both sites, on 10 December. They allow personal, non-commercial use only and forbid building a database of the material without written approval. Both are now headlines only, with `ai_use=forbidden`.
- Videos: the script downloads each video itself, through the same checks and request log as every other request, and ffmpeg reads only the local copy (`-protocol_whitelist file`). It takes the audio-only rendition of a stream when there is one, reads only the segments that cover `--max-minutes`, and skips encrypted and byte-range streams, streams with more than 600 segments, and downloads over 300 MB.
- Reddit: PRAW's calls go through the script's checks, budget and request log.
- Approvals: `date_checked` must be a real date written YYYY-MM-DD and not in the future. An approval ends 365 days after `date_checked`, or on the date in the new `expires` column. A `retention_rule` that names a period is enforced.
- Provenance: each item records `source_adapter`, `permission_id`, `expires_at`, `publisher` and `route`. Items are deleted when `expires_at` passes. Older run files load without these columns.
- New commands: `policy-audit` lists every source's approval, expiry, retention, hosts and policy verdict without sending a request. `policy-refresh` reads each site's robots.txt and each terms page again and records their dates and SHA-256 hashes in `sources.csv`, and lists the terms pages that changed.
- robots.txt comments: comment lines that mention scraping, AI, mining, licences or permission are collected and shown in `access_report.md`, `policy_audit.md` and `policy_refresh.md`. `collect` warns when an approved site has no robots.txt check recorded in the last 30 days.
- The daily call count (`usage.json`) is written under a file lock and through a temporary file, so two runs at once don't lose counts.
- Privacy: display names of social accounts aren't stored unless `collect --keep-display-names`, and then only in `identities/identities.parquet`, apart from the posts. `init --deletion-contact` records where people can ask for removal, and the report prints it. `report` stops when the blog post names or links to a social account in the data that isn't a recorded public figure (`init --public-account`, or `--names-checked` after checking).
- The self-test covers each of these.

Compliance fixes from two outside reviews, part 3 of 4.

- The sentiment, emotion, stance, topic and entity models skip items from outlets whose terms forbid AI use, and YouTube items. YouTube's developer policies (section III.E, item 8, and section L) forbid new or derived metrics from API data without YouTube's approval. A new restricted row, `youtube-metrics`, records that approval. Skipped items still count in volumes, keyness, networks and headlines, and `summary.json` says how many were skipped and why. The validation sample takes scored items only.
- What Claude reads besides the reading packet: `summary.json` lists only headlines Claude may read, `topics.csv` no longer carries BERTopic's sample posts, and SKILL.md names the files Claude shouldn't open.
- The Guardian: its Open Platform terms say to delete or re-request content at least every 24 hours. Guardian items are now deleted 24 hours after collection, every time a command loads the posts.
- Bluesky: posts from accounts with the `!no-unauthenticated` label are skipped and counted. The label asks apps not to show their posts to logged-out viewers.
- `collect` warns from 60 days before a dated API route closes: Reddit's Data API (access removal from 12 January 2027, closed in March 2027, per Reddit's r/redditdev post of 30 September 2026) and Instagram's Graph API v25.0 (29 July 2028).
- Threads: Meta's docs confirm that keyword search covers only the user's own posts until Meta approves `threads_keyword_search`. The comment now says so, with the date it was checked.
- `purge` lists the reports and blog drafts it doesn't change, and the docs no longer say it reaches every file.
- Docs: the README says what the checks do and that they don't settle whether a use is allowed. The ethics guide calls skipping `noindex` and `noarchive` pages a cautious choice. `references/methods.md` gains a methods paragraph to adapt for a thesis or paper.
- The self-test covers the model skip, the readable headlines, the date warnings, the Bluesky label, the Guardian deletion, and checks that a guessed `/feed` or `/rss` path that robots.txt forbids is never requested.

Compliance fixes from two outside reviews, part 2 of 4.

- I read the terms of the 17 publishers the second review named, and Medium's Rules, on 10 December. The terms register quotes each clause.
  - Blocked, because their terms forbid scraping or other automated collection: the Washington Post, ProPublica, The Irish Times, The Indian Express, ANSA, Nyasa Times, The New Times (Rwanda), The Fiji Times and Medium. The review had put the first four of these, plus The New Times, among the publishers that need permission. Their terms go further and forbid automated collection itself, so they are blocked like the others.
  - Headlines only, and kept out of the reading packet: Graphic Online, The Guardian Nigeria, The Local, El Pais English, The National, Gulf News, The Times of Israel and Dawn. MyJoyOnline stays headlines only and is now kept out of the packet too.
- `blogs` reads WordPress.com tag feeds only, now that Medium is blocked.
- robots.txt AI signals. The script reads `Content-Signal` (`ai-train=no`, `ai-input=no`, `use=reference`), `Content-Usage` (IETF aipref), `__usage_ai-training` groups, RSL licences (`License:` and now `X-RSL:`), and groups that block a Claude agent from the whole site. `ROBOTS_SIGNALS` holds what the files of the known outlets said on 10 December, and each run records what its own reads find in `robots_signals.json`. `access_report.md` lists those sites.
- The reading packet leaves out, and counts, items from sites whose robots.txt says no to AI use, items from sites whose robots.txt blocks Claude by name (unless `digest --include-claude-blocked`), and Mastodon posts (unless `digest --include-mastodon`). It also names the outlets that ask for reference-only use. The report gives the counts by reason (`outputs/held_out.json`).
- Mastodon: mstdn.social is blocked and leaves the default servers, since its terms forbid scrapers. Each server needs its own `mastodon:<server>` row in `sources.csv`, and `init --approve mastodon` approves the default servers together. Only posts with public visibility are kept. The default servers have rows in the terms register.
- Approved hosts only: each source reads only the hosts approved for it in `sources.csv`. A redirect, a feed found on a home page or a child sitemap that leads to another host is refused and logged.
- `--keep-raw` no longer saves the bodies of headlines-only sites, or any Mastodon response, since a page can hold posts by authors who opted out. The request log still records each body's SHA-256.
- The self-test covers the new blocks and headlines-only sites, the robots.txt signals, the run's signal record, the reading packet's holds and switches, approved hosts, raw bodies, Mastodon visibility and per-server approvals.

Compliance fixes from two outside reviews, part 1 of 4.

- robots.txt: a site whose file has two groups for every bot (`User-agent: *`), one saying `Allow: /` and the other `Disallow: /`, is now closed. The standard merges the groups and lets `Allow` win the tie, so such files read as open. The script now asks each `*` group on its own as well, unless the file has a group for `titus-scraper`. The reviewers found this layout on nation.africa and monitor.co.ug (Cloudflare's group plus the site's own). Their live files no longer have the site's group, so both stay open for now.
- robots.txt: a 451 answer, more than 5 redirects, or an HTML page in place of the file (a block or challenge page) now closes the site. Only a 404 or 410 means the site has no rules.
- The blocked list (`SITE_RULES`) gains nypost.com, dw.com and thestar.com.my, whose robots.txt bans automated collection without written permission, and thetimes.co.uk, whose robots.txt disallows every bot. It also gains x.com, twitter.com, linkedin.com, facebook.com and tiktok.com. Their collectors were already closed, and the new entries stop a `--site`, `--feed` or `--sitemap` from reaching them. graph.facebook.com is listed as `api`, so the `instagram` source still works.
- ft.com, smh.com.au, theage.com.au and nzherald.co.nz are headlines only, and `ai_use=forbidden` in the terms register, because their robots.txt bans any use of their content for machine learning or AI. China Daily gets the same treatment, because its site bars any use without written authorization. Their items count in the numbers and stay out of the reading packet.
- NYT: the API terms (section 1(e)) forbid commercial use, using the content to develop software or train AI, and giving cached data sets to anyone else. `nytimes` is now restricted (it needs `approval_ref`), it is no longer a default source, and NYT items stay out of the reading packet (`ai_use=forbidden`).
- The video check refuses a stream that points to more than 8 playlists, since it can't check all of it. Before, it stopped looking after 8 and passed the stream.
- The `instagram` source moves from Graph API v21.0, which Meta retires on 21 January 2027, to v25.0, which Meta keeps until 29 July 2028. It hasn't been tested against a live account.
- Reddit: the search window now follows `--since` (day, week, month, year or all time). Before, it was always the past year, so older posts were silently dropped. `REDDIT_USER_AGENT` is now required, in the form Reddit asks for.
- Retention: digest, report, export, compare, videos and the validation commands now delete expired items before they start, and stop if anything was deleted until analyze runs again. Before, only commands that loaded the raw posts did this.
- The PBS feed is gone (pbs.org refuses robots.txt, so it could never be read). observer.gm becomes thepoint.gm (The Point) and herald.co.zw becomes heraldonline.co.zw, where it now redirects. newsday.co.tt is gone, since the domain no longer resolves.
- The comment above `SITE_RULES` no longer says every collector goes through `Http`. Reddit (PRAW) and ffmpeg don't.
- The self-test checks the conflicting `*` groups, the 451, redirect-loop and HTML cases, the new blocked and headlines-only sites, the AI flag for NYT and the FT, the stream limit, the Reddit window and the retention check.

Other changes.

- The hashtag network map shows how often two hashtags are used together. A line's width grows with the number of posts that use both, from thin for the rarest pair on the map to thick for the most common, on a square-root scale so a few very common pairs don't flatten the rest. Strong links are drawn on top in a darker grey, and a key in the corner gives the post counts behind three line widths. Before, all lines looked about the same.
- The explanation under the map says what the line widths mean, gives the range of post counts and names the three pairs used together most often. The captions say thicker lines mean more posts use both.
- The word network of `--network post` gets the same line widths and key. Its explanation already said thicker lines meant more posts, but every line had the same width. Its lines stay thinner and lighter than the hashtag map's, since it has more of them.
- The self-test checks the width scale, the key and the explanation.
- threads.com, threads.net and instagram.com join the blocked list (`SITE_RULES`), with rows in the terms register. Their robots.txt disallows every bot without its own rules and says automated collection needs Meta's written permission, under Meta's Automated Data Collection Terms. The `threads` and `instagram` sources are unchanged: they use the official APIs (graph.threads.com, which is listed as `api`, and graph.facebook.com). Posts from those APIs stay in the reading packet. The self-test checks both.

## 2.4.0 (4 December 2026)

This release puts into practice the 16 changes suggested by two outside compliance reviews of the code. It came in three parts, and it also makes the repository a plugin for Codex and the ChatGPT desktop app.

Compliance fixes, part 1 of 3.

- `collect` reads only the sources approved in the run folder's `sources.csv`, and stops when the file is missing. A row is approved when `decision` is `approve` and `reviewer` and `date_checked` are filled in. Each news site needs its own `site:<domain>` row, and the manifest and `access_report.md` list every source and site that was skipped for want of an approval.
- `init --approve gdelt,mastodon,bluesky --reviewer NAME` writes ready-made approvals for those three, with their conditions. `init --country` writes a row for each outlet of that country, `init --fulltext DOMAIN` writes a row for `fetch-text`, and a rerun keeps every decision already made.
- `collect --dry-run` lists each source, whether it is approved and the hosts it would contact, and sends nothing.
- `news` no longer reads all 170 outlets by default. It needs `--country` or `--site`.
- A fixed blocked list (`SITE_RULES`), with a reason and a date for each entry, is checked before every request and every redirect: Google News, Reuters, AP, the BBC (feeds included), Al Jazeera, the NYT website and feeds (its APIs stay open) and The Guardian's website. Medium, GhanaWeb and MyJoyOnline are headlines only: feed items keep the title and at most 50 words of summary, and `fetch-text` never reads their pages. The Google News routes (`feeds --site`, `--google-news`, the Google-based `--outlet` names) are gone, and `--outlet` now knows only npr and pbs.
- robots.txt is read with protego, following RFC 9309 (wildcards, the longest rule wins). A 401, 403 or 429 answer, a server error or a network failure now closes the site for the run, where before it opened it. Redirects are followed by hand, at most 5, and each one is checked against the blocked list and robots.txt. The feeds collector is checked too, and robots rules are kept for at most 24 hours. Credentials are never sent on to another host.
- `fetch-text` reads only the sites with an approved `fulltext:<domain>` row. There is no "every domain" default any more, and `--all-domains` is gone. Cached text is used again only after robots.txt still allows the page.
- Response bodies are no longer saved by default. `collect --keep-raw` (and `fetch-text --keep-raw`) saves them as before. `requests.jsonl` still records each body's SHA-256, and now records refused requests with the reason.
- Reddit, YouTube and the Guardian API are restricted and out of the default sources. Each needs `approval_ref` in `sources.csv`: the Reddit for Researchers approval, who approved the YouTube use, or a licence from the Guardian. YouTube items are deleted automatically 30 days after collection, whenever a command loads the posts.
- `protego` joins the requirements.
- The self-test covers the blocked list, robots.txt failures, redirects to blocked or disallowed pages, raw capture, approvals, `init --approve`, the dry run, news without a country, Medium summaries and the YouTube expiry.

Compliance fixes, part 2 of 3.

- `purge` reaches every file built from the deleted posts: cached article text, transcripts and the video list, the cleaned and analysed tables, the coder sheets (`key.csv`, `coder_A.csv`, `coder_B.csv`, `adjudicate.csv`), the reading packet, the source list and the headlines. An author or post purge also deletes that platform's saved responses. `report` and `digest` refuse to run after a purge until `analyze` has run again. The manifest lists the files each purge changed.
- New `recheck` command, for use before publishing. It checks that the Mastodon and Bluesky posts the blog post links to (or, with `--all`, every social post) can still be read, deletes the ones that are gone or whose author has opted out since, and lists their links to remove. It writes `outputs/recheck.json`.
- Mastodon: authors who opt out are skipped and counted in the manifest. That covers accounts marked `noindex` or `indexable: false`, and bios, profile fields or posts with #nobot, #noindex, #nosearch or #noarchive. An account study of an author who opted out stops with a message.
- `collect`, `fetch-text` and `recheck` stop when `TITUS_SCRAPER_CONTACT` is not set. Before, only `fetch-text` needed it.
- `Retry-After` is read in both forms, seconds or an HTTP date. The wait applies to every worker calling that host, and a host that asks for more than 5 minutes is left alone for the rest of the run. Workers share one queue per host, so parallel reads never go faster than the host's interval.
- No run sends more than 2,000 requests to one host. `collect --max-requests-per-site` and `fetch-text --max-requests-per-site` change the number. Requests to private, local, loopback and link-local addresses, and to anything other than http and https, are refused.
- Daily limits are counted per day (UTC) in `~/.titus_scraper/usage.json` (or the file `TITUS_SCRAPER_USAGE` names), shared by every run folder: 500 calls for NYT and the Guardian, 100 searches and 10,000 calls for YouTube. A source that reaches its limit stops with the status `daily limit`.
- `transcribe` reads video only from hosts with an approved `video:<domain>` row in `sources.csv`. `init --video DOMAIN` adds one. For an HLS stream it reads the playlists first and skips the video when any playlist or segment comes from a host that isn't approved or that robots.txt disallows. `videos` marks the videos whose host isn't approved.
- `collect --type user` needs `--public-figure "why"`, the reason the account belongs to a public figure, an organisation or an outlet. The reason is kept in the manifest.
- The self-test covers both `Retry-After` forms, a long `Retry-After`, shared cooldowns, private addresses, the site budget, daily limits, Mastodon opt-outs, `--type user` without `--public-figure`, a run without a contact, purges reaching derived files, the stale-output check, stream checks and `recheck`. It keeps its daily counts in its own folder.

Compliance fixes, part 3 of 3.

- New terms register, `references/terms_register.csv`: one row for each of the 167 news outlets and each blocked site, with the terms page, the date read, the verdict, the clause behind it, whether the terms forbid AI use, and the reviewer. The 13 sites on the blocked and headlines-only lists are filled in. The rest say `unreviewed`. `init` copies the register's verdict into each `site:` row. A new test fails when an outlet has no row, when the register and `SITE_RULES` disagree, or when a review is more than a year old.
- `init --ethics approved|exempt|not-human-subjects|pending --ethics-ref TEXT` records the ethics review in the new `study.json` and in `protocol.md`. `collect`, `fetch-text` and `transcribe` stop until it is approved, exempt or not-human-subjects, with a reference. `init --compute` records where the work runs.
- `init --retain-days N` sets a retention period, 365 days by default. Every command that loads the posts deletes items collected longer ago, with their cached pages, transcripts, saved responses and the tables built from them, and logs it in the manifest.
- New `export` command. It writes `public/`, the only folder meant to be shared: the report files, posts per week and source, tone and stance by source, and the most used words and hashtags, with counts below `--min-count` (10) hidden and words or hashtags listed only when enough different accounts use them. It needs `recheck` first and refuses after a purge until `analyze` runs again.
- Sites that reserve text and data mining rights through TDMRep (`/.well-known/tdmrep.json` or a `tdm-reservation` header) are skipped by every source that reads websites. `fetch-text` also skips pages marked `noindex`, `noarchive`, `noai` or `none` (header or meta tag), and sites that name an RSL licence in robots.txt.
- Items from outlets whose terms forbid AI use (`ai_use=forbidden`: AP, the BBC, Reuters, Medium) stay out of the reading packet. The packet and the report say how many.
- The ethics guide now explains when the GDPR applies (Article 3), the Article 6 basis, the separate Article 9 condition for political opinions and other special categories, and the Article 89 safeguards. It also separates private files from public ones and asks for a record of where the work runs.
- The self-test covers the register, the AI-use flag, TDMRep files and headers, RSL licences, page opt-outs, the ethics gate, retention and `export`.

Plugin files.

- The repository is now a plugin for Codex and the ChatGPT desktop app as well as Claude Code. A new `plugin.json` at the top of the repository describes the plugin in OpenAI's format, and `.agents/plugins/marketplace.json` lists it, so `codex plugin marketplace add Dr-Titus100/titus-scraper` makes it available in Codex and in the ChatGPT desktop app. The README explains both, with the `/plugins` menu in Codex and the steps to add the marketplace in ChatGPT.
- A new test, `tests/test_plugin_files.py`, checks that the Claude and OpenAI plugin files give the same name, the same description and the script's version, that the CHANGELOG has a section for that version and that each marketplace entry leads to the skill. A release now changes the version in four places: `VERSION` in the script, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` and `plugin.json`.

## 2.3.2 (30 November 2026)

- `collect --max-posts N` caps the number of posts across all sources together. The budget is shared evenly among the sources that can run, a source that returns fewer passes the rest of its share on, and a source that returns more keeps posts spread across the window. It replaces the default cap of 5,000 posts per search string on each source, which still applies when no number is given. `manifest.jsonl` records each source's share. SKILL.md tells Claude to turn a number given in plain words ("I need 100 posts") into `--max-posts`.
- The blog post has a new section, "What it all adds up to", that synthesises everything in the scraped data after the evidence and before the caveats. SKILL.md describes it, and the report builder warns when a post has none.
- `report --format` chooses the file type: `pdf` (the default), `docx` for Microsoft Word, `md` for Markdown, `html` for one self-contained web page, or `tex` (also `latex`) for a LaTeX document that compiles with pdflatex, xelatex or lualatex. Several at once work too (`--format pdf,docx`). Every format holds the same Part 1: the post, the seven key figures with captions and explanations, "About the data" and the capped sources. Part 2 (`--full`) stays PDF only, so `--full` with another format also writes the PDF. `python-docx` joins the requirements for Word output.
- Shortened the summary at the top of SKILL.md from 1,306 to 907 characters. Claude, ChatGPT and Codex follow the open Agent Skills format, which allows at most 1,024, so a longer summary could stop the skill from loading. A test now fails if it grows past that.
- The summary at the top of SKILL.md is now in quotes. Before, the `#` in `#MAGA` started a YAML comment, so anything reading the header (GitHub, and likely Claude, ChatGPT and Codex) got only its first few words: "Studies a hashtag (or several spellings of one, such as". Every earlier version had this problem. A test now checks that the full summary survives parsing.
- The README explains how to install the skill in ChatGPT and Codex, as well as Claude and Claude Code.
- `environment.yml` for conda users, with the same packages as `requirements.txt`. The README explains both ways to install.
- CI also builds the conda environment and runs the self-test in it.
- The repository now has the same layout as titus-humanizer: the skill lives in `skills/titus-scraper/` (SKILL.md, scripts and references), `.claude-plugin/` makes the repository a Claude Code plugin marketplace (`/plugin marketplace add Dr-Titus100/titus-scraper`), `tests/` holds metadata checks and runs the self-test, and a release workflow builds `titus-scraper.zip` from the skill folder. The README explains how to install in Claude, Claude Code and on the command line, and CLAUDE.md sets out the rules for working on the repository.

## 2.3.1 (29 November 2026)

- Part 1 now always shows seven key figures, adding three to the four from 2.3.0: posts over time (`volume`), the word network (`network`) and the tone of coverage by platform (`sentiment`). Each comes with a caption and an explanation built from the data: the busiest periods for volume, the three strongest links for the word network, and the shares per platform with 95% intervals for tone.
- Posts over time uses the same bins as sentiment over time: days for windows under three weeks, weeks up to about six months, months beyond that.
- Key figures that the post doesn't place carry a caption as well as an explanation.
- The hashtag map keeps small clusters near the main one, spreads dense groups out and labels each tag with a halo.
- A heading that comes right before a figure stays on the same page as the figure.

## 2.3.0 (29 November 2026)

- The PDF holds Part 1 only by default: the blog post, its key figures, a short note on the data and the sources. `report --full` adds Part 2, the analysis report.
- Part 1 always shows four figures, each with an explanation written from the data: an oval word cloud, the most used words (counted as posts and articles that use each word), mean sentiment over time (by day, week or month, depending on the window) and the hashtag network map. The builder adds any figure the post doesn't place in a "Key figures" section.
- The sources list stops at the 10 most relevant, ranked by how strongly each item names the query and how many outlets ran its story, one per outlet first. `--max-sources N` changes the number, and `0` lists them all. `sources.csv` still keeps every one.
- SKILL.md asks the post to carry every important finding, since Part 2 is no longer there by default.
- `report --hide-word NAME` keeps a private person's name out of the word cloud, the word lists and the networks.
- Pieces of web links (https, www, com) no longer count as words.
- The hashtag network lowers its threshold step by step before giving up, and says why when it can't be drawn.

## 2.2.0 (29 November 2026)

- New `news` source: about 170 English-language news outlets in every region, read through their public sitemaps and feeds with no key (GhanaWeb, TV3 News, The New York Times, BBC News, Al Jazeera and many more). `--country` narrows it and `--site` adds any public site. Sites are read in parallel.
- New `blogs` source: Medium and WordPress.com tag feeds built from the query.
- `collect` tries every source by default. It skips sources without a key, and `access_report.md` explains each one and how to add its key.
- `fetch-text` reads article pages from every public site in the data by default, still with robots.txt, paywall and block checks.
- Main headlines: stories grouped across outlets and ranked by coverage, with links, in the reading packet and the PDF.
- A Sources section in the PDF and `sources.csv`, listing every outlet and article with links.
- The word network is now directed and built from all the collected text: arrows show which words follow which, and line width shows how often. `--network post` keeps the old version.
- New `videos` and `transcribe` commands: with the user's approval, faster-whisper transcribes English videos on the user's computer, and the transcripts join their posts' text for the analysis.

Fixes after the first real run:
- The word flow network no longer crashes when it has more words than arrows.
- The run now reads sitemaps that are not well-formed XML block by block. Before, it skipped them.
- `init` takes `--country` like `collect` does and writes the countries into the protocol.
- When the run can't delete a video's audio file, it empties the file instead.

## 2.1.0 (18 November 2026)

- Several hashtags for one topic: `--value "#MakeAmericaGreatAgain,#MAGA,#maga"`. Matching ignores case, the run searches each tag once, and the query dictionary lists the spellings given. CamelCase tags also add their phrase.
- New `compare` command for two to four topics, each studied in its own run folder: volume and peaks, sentiment, stance and emotion side by side with Newcombe 95% intervals for each difference (overall and per platform), keyness between topics, and overlap (items found by both searches, accounts and outlets active on both, shared hashtags, items that mention both).
- `report` on a comparison folder builds one PDF: the comparison post, the comparison tables and figures, then each topic's full report. Each topic's figures take the names `t1.NAME`, `t2.NAME`.
- SKILL.md has a "Comparing two topics" workflow with an outline for the comparison post.

## 2.0.0 (18 November 2026)

- New sources: Mastodon hashtag timelines and accounts (no key), news sitemaps for sites without an API such as GhanaWeb, outlet feeds and Google News site searches (`--outlet`, `--site`, `--google-news`), and NYT archive mode (`--nyt-mode archive`).
- New `fetch-text` command: article text for domains you allow, with robots.txt, paywall and terms checks, a 10-second gap per site, and a stop on any block.
- New `init` command: a study protocol and a source registry before collection.
- Query dictionary with match types: exact hashtag, phrase, counter-tag and reply-to-match, each reported separately.
- Every raw response kept unchanged, and a request log with checksums and rate-limit headers, with keys removed.
- Cleaning keeps raw, normalised and model text, merges near-duplicates with MinHash, sets reposts aside, and flags suspect accounts.
- New `audit` command and a data-quality section in the PDF.
- Wilson intervals on every share, keyness (log-odds with an informative Dirichlet prior), a hashtag network with Louvain communities, stance by sentiment, descriptives, an NMF topic baseline with a stability score, VADER as a sentiment fallback, and a robustness table.
- Two-coder validation: `sample`, `agree` (Cohen's kappa, Krippendorff's alpha) and `score` (macro-F1, per-class scores, corrected shares with bootstrap intervals, and query precision for relevance).
- New `purge` command for retention rules and deletion requests.
- Reproducibility record: package versions, models, seeds and the script's checksum.
- Removed: importing personal data exports and OCR of personal media. The skill now studies public posts only.

## 1.0.0

- First release: Bluesky, YouTube, Reddit, Threads, Instagram, GDELT, the Guardian, NYT Article Search and RSS feeds, with sentiment, emotion, stance, topics, word networks and a newsroom-style blog in one PDF.
