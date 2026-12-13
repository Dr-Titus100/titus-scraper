# Sources: what each one gives, its limits and how to reach it

Platform rules change often. The limits below come from official pages as last read. Recheck any marked "check", because no official page confirmed them for this release. Before each study, open the terms and docs links that `init` puts in `sources.csv`, and fill in the date checked. When a call fails in a way that contradicts this file, trust the error and tell the user.

## Approvals and blocked sites

`collect` and `fetch-text` read only what `sources.csv` approves. A row is approved when `decision` is `approve` and `reviewer` and `date_checked` are filled in. Rows come in three kinds:

| Row | Covers | Example |
|---|---|---|
| a source name | one collector | `gdelt`, `mastodon`, `news` |
| `site:<domain>` | one site's sitemaps and feeds, for `news`, `sitemaps` and `feeds` | `site:3news.com` |
| `fulltext:<domain>` | one site's article pages, for `fetch-text` | `fulltext:citinewsroom.com` |

`init --approve gdelt,mastodon,bluesky --reviewer NAME` writes ready-made approvals for those three, with the conditions in the notes column. For Mastodon it also approves a `mastodon:<server>` row for each default server, except a blocked one. Approve every other row by hand after reading the terms. `collect --dry-run` shows what is approved and which hosts each source would contact, without sending a request.

## The outlet register

`references/policy/outlets.csv` has one row for each news outlet the script knows and each site on the blocked list: the terms page, the date the terms were read, the verdict (`allowed`, `headlines`, `blocked`, `api` or `unreviewed`), the clause behind it, whether the terms forbid AI use (`ai_use`), and who read them. `init` copies what the register says into each `site:` row of `sources.csv`. The register is the one place for facts about outlets and sites, so nothing can drift apart. The script builds three things from it:

- **The blocked list** (`SITE_RULES`): the rows whose verdict is `blocked`, `headlines` or `api`, with the reason in the `reason` column.
- **The built-in outlet list**: the rows with a `builtin_order`, in that order. To add a built-in outlet, give its row the next number.
- **What each site's robots.txt said about AI use**: `robots_ai` (the lines that say no to AI use), `robots_claude` (the Claude user agents it blocks from the whole site, in lower case), `robots_reference` (`yes` when it asks for reference-only use) and `robots_date` (the day it was read).

Edit the file in a spreadsheet or a text editor, and keep values with commas in double quotes.

The script checks every row when it starts. If one is wrong (an unknown verdict, a date not written YYYY-MM-DD or in the future, a missing clause, reviewer or reason), it refuses every request until the row is fixed. A test fails when an outlet has no row, when a blocked, headlines or API row has no reason, or when a review is more than a year old. To clear an outlet, read its terms and fill in its row. 6 outlets are still `unreviewed`, because their sites answer automated readers with a bot challenge. Their `site:` rows can be approved only after you read their terms yourself.

On 11 December 2026 the terms of 81 outlets and services were read, and a second pass the same day read the terms and robots.txt of 53 more outlets, for what they say about AI and automated collection, with this rule:

- Terms that forbid AI or machine-learning use, training, or text and data mining: `headlines` and `ai_use=forbidden`.
- Terms that forbid scraping, bots or automated copying without permission, and say nothing about AI: also `headlines` and `ai_use=forbidden`, the same choice as for the other outlets whose terms need permission.
- Terms that say nothing about either: `allowed` and `ai_use=allowed`. Silence is not a licence. It only means the terms raise no objection, so check them again before a published study.
- A site that links no terms of use page, and has none at the usual addresses: `allowed` with `ai_use=unknown`, and a clause that says so. Its items are collected and counted, and stay out of the reading packet like any outlet whose AI use nobody has checked.
- Terms that could not be read (a bot challenge): left `unreviewed` and `ai_use=unknown`.
- A robots.txt that disallows every crawler it does not name: `blocked`.

Items from outlets with `ai_use=forbidden` stay in the counts and out of the reading packet, the only file of collected text the AI assistant reads.

The social APIs have rows too, read on 12 December 2026, with the verdict `api`:

- `reddit.com` (Reddit Data API): `ai_use=forbidden`. The Data API Terms forbid training a machine learning or AI model on User Content without its rightsholders' permission. Reddit posts stay in the counts and out of the reading packet and the models.
- `content.guardianapis.com` (Guardian Content API): `ai_use=forbidden`. Clause 6(g) forbids any machine learning or AI use of its content. `theguardian.com` reads `ai_use=forbidden` too, so Guardian items stay out of the reading packet and the models.
- `bsky.social` and `bsky.app` (Bluesky): `ai_use=allowed`. Bluesky's terms and developer guidelines say nothing about AI.
- `googleapis.com` (YouTube Data API): `ai_use=allowed`. The developer policies say nothing about AI, and the `youtube` and `youtube-metrics` approvals handle their limits on aggregation and new metrics.

The register check (`load_policy`) refuses a row that doesn't have exactly 10 columns, the usual sign of a comma in an unquoted field.

### What robots.txt says about AI use

Besides what a crawler may fetch, a robots.txt file can say how the content may be used. The script reads these signals (`robots_signals`):

| Signal | Example | Effect |
|---|---|---|
| Content-Signal (Cloudflare) | `Content-Signal: search=yes, ai-train=no, use=reference` | `ai-train=no` or `ai-input=no` keeps the site's items out of the reading packet. `use=reference` asks for short, linked quotes only |
| Content-Usage (IETF aipref) | `Content-Usage: train-ai=n` | out of the reading packet |
| `__usage_ai-training` group | `User-agent: __usage_ai-training` then `Disallow: /` | out of the reading packet |
| RSL licence | `License: https://site/license.xml` or `X-RSL:` | out of the reading packet, and `fetch-text` refuses the site until you take the licence |
| A group for a Claude agent | `User-agent: ClaudeBot` then `Disallow: /` | out of the reading packet unless `digest --include-claude-blocked`. These groups don't bind titus-scraper, but they say what the publisher wants |

`ROBOTS_SIGNALS` in the script holds what the files of the known outlets and Mastodon servers said when they were last read (10 December 2026, plus five files that refused that read, from the 6 December audit). Each run adds what its own reads find to `robots_signals.json` in the run folder, and `access_report.md` lists those sites. Mastodon posts also stay out of the packet unless `digest --include-mastodon`.

## The platform rules

`references/policy/platforms.json` holds the rules for each source rather than each site. The script checks the file when it starts. If it can't be read, or breaks its schema, every request is refused and nothing is approved until it is fixed. It has seven sections, and each keeps its own order:

- `restricted`: the sources that need `approval_ref` in `sources.csv`, with the reason.
- `preset_approvals`: the conditions `init --approve` writes for GDELT, Mastodon and Bluesky.
- `api_hosts`: the hosts each API source may contact.
- `closed`: the platforms the tool can't collect, with the reason.
- `platform_domains`: the outlet register domain of each platform, used when an item has no link left.
- `sources`: each source's docs, terms page and notes. In the notes, `{restricted}` stands for the source's text under `restricted`, so it is written once.
- `outlet_feeds`: the feeds `--outlet` can name.

Every restricted, preset and `api_hosts` source must also be under `sources`, and no closed platform may be. A change to this file changes what the tool may collect, so read the platform's current terms first.

## The permission table

`references/policy/permissions.csv` says what each step may do with an item, by the reasons the item has. It has one row per reason and one column per step:

| Step | What it covers |
|---|---|
| `count` | volumes and descriptives |
| `stats` | term counts, keyness, networks, main headlines and robustness checks |
| `model` | the local sentiment, emotion, stance, entity and topic models |
| `embed` | the sentence embeddings behind the BERTopic topic model |
| `llm` | what Claude reads, through the reading packet and the report's source lists |
| `transcribe` | the speech-to-text model run on a post's video |
| `publish` | the report's list of sources |

Nothing in the skill trains a model, so there is no training step.

Each cell is `allow`, `deny` or `review`. `review` keeps the item out unless the run passes the switch for it:

| Reason | review switch |
|---|---|
| `unknown` | `analyze --include-unknown-ai` (models and embeddings), `digest --include-unknown-ai` (Claude) |
| `claude` | `digest --include-claude-blocked` (Claude only) |
| `mastodon` | `digest --include-mastodon` (Claude only) |

The reasons are found by the script, and an item can have several. They are `blocked`, `terms`, `robots`, `claude`, `unknown`, `mastodon`, `publication` and `youtube`. A step leaves an item out when any of its reasons says `deny`, or says `review` without the switch. The script reports the first such reason, in that order.

`analyze` writes each item's reasons to the `permission_reasons` column of `posts_analyzed.parquet`. Every later step checks both that label and the policy as it is now, and follows whichever is stricter. So a site whose terms changed to forbid AI use is held back at once, and a site that was relaxed stays held until you run `analyze` again.

The table can't add a reason, and it can't use `review` where no switch exists: the script checks the table when it starts and refuses it. If it can't be read, every request is refused, and `analyze`, `digest` and `transcribe` stop. A change to the table changes what the models and Claude see, so read the terms behind a reason before you relax its row.

## Basis and purpose

Every approved row in `sources.csv` says what it rests on, in `basis`:

| basis | What it means | approval_ref |
|---|---|---|
| `operator` | the reviewer's own reading of the source's terms | optional |
| `ethics` | an ethics board's decision | required |
| `platform` | the platform's written approval | required |
| `licence` | a licence from the rightsholder | required |

A row with a blank or unknown basis isn't approved. Restricted sources can't rest on `operator`.

`purpose` names the steps the approval covers, from `count`, `stats`, `model`, `embed`, `llm`, `transcribe` and `publish`. Blank or `all` covers every step the permission table allows. An item skips a step when the purpose of a row that governs it (the row that let it in, and the `fulltext:` row when `fetch-text` filled in its text) leaves the step out. A purpose with a word the script doesn't know makes the approval fail, and covers no step for items already collected. `policy-audit` shows each row's basis and purpose.

## Restricted sources

Restricted sources need `approval_ref` and a basis other than `operator`, and none of them is in the default list:

| Source | Why it is restricted | What goes in `approval_ref` |
|---|---|---|
| `reddit` | Reddit's Responsible Builder Policy says research use needs approval through Reddit for Researchers | the approval's reference |
| `youtube` | the YouTube API Services terms limit storage. The script deletes YouTube items 30 days after collection | who approved the use (an ethics board or a supervisor) |
| `youtube-metrics` | the YouTube Developer Policies (section III.E, item 8) forbid new or derived metrics from API data, and section L allows more only for audited developers YouTube has approved. Without this row the models skip YouTube items | YouTube's approval |
| `guardian` | the Guardian Open Platform terms (clause 6(g)) forbid text and data mining, and say to delete or re-request content at least every 24 hours. The script deletes Guardian items 24 hours after collection | the written licence from the Guardian that allows this study |

The register's blocked, headlines and API rows make up `SITE_RULES`, checked before every request and every redirect, whatever `sources.csv` says:

| Site | Rule |
|---|---|
| news.google.com | blocked: its robots.txt disallows the feeds, and Google's terms bar automated queries |
| reuters.com, apnews.com | blocked: their terms restrict automated collection and text and data mining |
| bbc.co.uk, bbc.com, bbci.co.uk | blocked, feeds included |
| aljazeera.com | blocked |
| nytimes.com | blocked, feeds included. The NYT APIs (api.nytimes.com) stay open |
| theguardian.com | blocked, feeds included. The Guardian API is the restricted `guardian` source |
| ghanaweb.com, myjoyonline.com | headlines only: titles and short summaries from feeds and sitemaps, never the article page or the full feed text |
| medium.com | blocked: Medium's Rules forbid any software, script, robot, spider or crawler that accesses the service, including to scrape or copy content |
| washingtonpost.com, propublica.org, irishtimes.com, indianexpress.com, ansa.it, nyasatimes.com, newtimes.co.rw, fijitimes.com.fj | blocked: their terms forbid scraping or other automated collection, or building a database by systematic downloading |
| mstdn.social | blocked: the Mastodon server's terms forbid scrapers, data mining and other automated access |
| graphic.com.gh, guardian.ng, thelocal.se, english.elpais.com, thenationalnews.com, gulfnews.com, timesofisrael.com, dawn.com | headlines only, and `ai_use=forbidden`: their terms allow personal use only, or forbid copying, cataloguing or AI use without permission |
| threads.com, threads.net, instagram.com | blocked: their robots.txt disallows every bot without its own rules, and Meta's Automated Data Collection Terms bar automated collection without Meta's written permission |
| graph.threads.com, graph.threads.net, graph.facebook.com | blocked: the repository owner decided on 11 December 2026 not to collect Threads or Instagram by any route, the official APIs included. The `threads` and `instagram` sources are closed, and posts from them in older run folders stay out of the reading packet and the models |
| nypost.com, dw.com, thestar.com.my | blocked: their robots.txt says collecting or scraping their content by automated means is prohibited without written permission |
| thetimes.co.uk | blocked: its robots.txt disallows every bot without its own rules |
| x.com, twitter.com, linkedin.com, facebook.com, tiktok.com | blocked: their robots.txt or terms bar automated collection. The collectors for these platforms are closed too, and this stops a `--site`, `--feed` or `--sitemap` from reaching them |
| ft.com, smh.com.au, theage.com.au, nzherald.co.nz | headlines only: their robots.txt bans any use of their content for machine learning or AI. The outlet register marks them `ai_use=forbidden`, so their items stay out of the reading packet |
| nation.africa, monitor.co.ug | headlines only: Nation Media Group's terms, which cover both sites, allow personal, non-commercial use only, and forbid building a database of all or part of its material without written approval |
| chinadaily.com.cn | headlines only: its site says its content may not be republished or used in any form without written authorization. Also `ai_use=forbidden` |

Each row has its reason and the date its terms were read. Change one only after reading that site's current terms.

## Approvals, expiry and provenance

- **Dates.** `date_checked` and the optional `expires` column in `sources.csv` are written YYYY-MM-DD. `date_checked` can't be in the future. Without `expires`, an approval lasts 365 days after `date_checked`. An expired approval counts as no approval: read the terms again and update the date.
- **Retention.** A `retention_rule` that names a period (`delete after 30 days`, `24 hours`, `6 months`) is enforced. Each item records its `expires_at`, the shortest of the study's retention, the source's rule, YouTube's 30 days and the Guardian's 24 hours, and every command that loads the posts deletes the expired ones first. A folder nobody opens is not purged, so run `purge --data <folder> --expired` once a day from a scheduled job (cron, Task Scheduler) for each run folder you keep.
- **Unreviewed outlets.** A `site:`, `fulltext:` or video row for an outlet the outlet register marks `unreviewed`, or doesn't list, is approved only when its `terms_url` holds the https address of the terms page you read.
- **Pace.** A `rate_limits` note that names a pace (`1 request every 10 seconds`, `6 per minute`, `100 per hour`) is enforced: requests to that site, or to that source's API hosts, are spaced at least that far apart. A Crawl-delay in robots.txt is enforced too, logged in `requests.jsonl`, and listed in `access_report.md`. A delay over 60 seconds also prints a warning.
- **Fields.** `allowed_fields` limits what `collect` keeps from a source. Use words from: text, summary, headline, url, date, author, display name, metrics, media, thread. A blank cell means no limit. Without `text`, the text is cut to its first 1,000 characters (`summary`) or its first line (`headline`), or emptied. Fields not named are emptied, and the date is always kept. A `fulltext:` or video row needs `text`. A word the script doesn't know makes the approval fail, so a condition is never written down and then ignored.
- **Publication.** `publication_rule` takes clauses separated by `;`: `cite NAME` (the blog post must name NAME), `no quotes` (the post may not copy 8 or more words in a row from the source's items), `counts only` (no quotes, and the source's items stay out of the reading packet and the report's source lists) and `no publication` (`report` and `export` refuse while the data holds its items). A blank cell means no rule. Any other clause makes the approval fail. `report` and `export` stop when the blog post breaks a rule, and `policy-audit` lists the rules for each approved row. A rule keeps governing the items its row let in after the approval expires or is withdrawn. An article whose text came through `fetch-text` follows its `fulltext:` row's rule as well as the rule of the row that found it.
- **Subdomains.** A row covers its exact host only, with or without `www.`: `site:example.com` approves `example.com` and `www.example.com`, and not `news.example.com`. Each subdomain you read needs its own row, read and approved like any other (`init --site news.example.com`). A subdomain can have its own terms, belong to a partner, or hold pages that readers write, so one approval never covers it. NPR's feed, for example, is on `feeds.npr.org`, so `--outlet npr` needs a `site:feeds.npr.org` row.
- **Licences named in robots.txt.** When a site's robots.txt names a licence for its content (RSL `License:`), no request goes to it until its approved `site:` or `fulltext:` row names that licence in `approval_ref`. This covers feeds, sitemaps and article pages.
- **Response size.** A response over 50 MB, or a compressed sitemap that unpacks to more than 200 MB, is dropped and not kept. `fetch-text` reads HTML pages only, and saves a page with `--keep-raw` only after it passes every check.
- **Provenance.** Each item records the collector that read it (`source_adapter`), the `sources.csv` row that approved it (`permission_id`), its `expires_at`, the `publisher` (the domain of the outlet, server or platform, kept even when `allowed_fields` drops the link) and the `route` (official API, publisher feed, publisher sitemap or GDELT index).
- **`policy-audit --data runs/blm`** lists every row of `sources.csv` without sending a request: whether it is approved and why not, when the approval ends, how many days its items may be kept, the hosts it may contact, what the outlet register says, and when its robots.txt check was recorded. A "Policy files" section sums up `outlets.csv` and `platforms.json`: rows, built-in outlets, sources, and the oldest reads. It also lists this run's sites whose terms or robots.txt were last read more than 335 days ago, before the register test fails at a year. It writes `policy_audit.md`.
- **`policy-refresh --data runs/blm`** reads the robots.txt of every site in `sources.csv` and every terms page it names again, through the usual checks and the request log. It records the date and a SHA-256 of each in `sources.csv` (`robots_checked`, `robots_sha256`, `terms_fetched`, `terms_sha256`) and lists in `policy_refresh.md` the terms pages that changed since the last refresh. It approves nothing. It also writes `policy_proposals.csv`, one row per suggested change to the outlet register (`domain`, `column`, `register_value`, `proposed_value`, `reason`, `seen`):
  - new `robots_` values when a site's robots.txt says something different about AI use, or a new `robots_date` alone when it says the same
  - `date_read` to read again when a terms page changed or its read is more than 335 days old
  - a row to add for a site the register doesn't have

  It never edits `references/policy/`. Check each proposal, copy the ones you accept into `outlets.csv`, and open a pull request. A changed page needs reading again. The hash covers the page's visible text, so a page that changes its menus or dates can show as changed when its terms didn't.
- **Dated robots check.** `collect` warns when an approved site has no robots.txt check recorded in the last 30 days. It still reads each robots.txt live during the run.
- **robots.txt comments.** Some sites write their rules as comments ("scraping is prohibited without permission"). A program can't follow those, so the script collects the comment lines that mention scraping, crawling, AI, mining, licences or permission, and shows them in `access_report.md`, `policy_audit.md` and `policy_refresh.md` for you to read.
- **Reddit.** PRAW, the Reddit library, sends its calls through the script's own checks: the approved hosts, the blocked list, the per-host budget and the request log.

robots.txt is read as RFC 9309 sets out (with the protego parser). A 404 or 410 answer means the site has no rules. Any other error (401, 403, 429, 451, a server error, more than 5 redirects or a network failure) means the site counts as closed for the run, because its rules can't be read. So does an HTML page served in place of robots.txt, such as a block or challenge page. Each redirect is checked against `SITE_RULES` and robots.txt before it is followed, up to 5 in a row. Each source also reads only the hosts approved for it in `sources.csv` (its API hosts, or its approved `site:`, `mastodon:` or `fulltext:` rows), so a redirect, a feed found on a home page or a child sitemap that leads to another host is refused and logged. `--keep-raw` never saves the bodies of headlines-only sites.

One rule is stricter than the standard. RFC 9309 merges all the groups for every bot (`User-agent: *`), and a tie between `Allow` and `Disallow` goes to `Allow`. Some sites behind a CDN end up with two such groups, the CDN's saying `Allow: /` and the site's own saying `Disallow: /`, which the standard reads as open. The script also asks each `*` group on its own, and refuses a URL that any of them disallows, unless the file has a group for `titus-scraper` itself.

## Social platforms

| Source (`--platforms`) | What it gives | Limits | Access | Account format for `--type user` |
|---|---|---|---|---|
| Bluesky (`bluesky`) | keyword and hashtag search, author feeds with reposts kept apart | 100 posts a call. Search ranking affects coverage. Posts from accounts labelled `!no-unauthenticated` are skipped | app password: `BSKY_HANDLE`, `BSKY_APP_PASSWORD` | `name.bsky.social` |
| Mastodon (`mastodon`) | public hashtag timelines from several servers, public account statuses (public visibility only) | 40 posts a call. Each server sees only what reaches it. Some servers require login for hashtag timelines and are skipped | none | `user@server` |
| YouTube (`youtube`, restricted) | video search, comment threads, a channel's uploads | 100 `search.list` calls a day plus 10,000 units for other calls. Items are deleted 30 days after collection. The models skip its items unless `youtube-metrics` is approved | API key: `YOUTUBE_API_KEY`, and `approval_ref` | `@handle` |
| Reddit (`reddit`, restricted) | subreddit search, submissions and comments | about 100 queries a minute. Reddit starts removing Data API access on 12 January 2027 and ends it in March 2027, and `collect` warns from 60 days before | research use needs Reddit for Researchers approval, named in `approval_ref` | username |

Mastodon servers have their own rules. Some forbid research collection. Each server needs its own `mastodon:<server>` row approved in `sources.csv`. The outlet register holds the default servers: mastodon.social and mastodon.online share terms that don't restrict reading public posts through the API, fosstodon.org and journa.host publish no terms, and mstdn.social is blocked because its terms forbid scrapers. Read each server's terms and drop servers that refuse with `--mastodon-server`. Only posts with public visibility are kept, and raw responses are never saved for Mastodon. The script skips the posts of authors who opt out (an account marked `noindex` or not `indexable`, or #nobot, #noindex, #nosearch or #noarchive in the bio, profile fields or post) and counts them in the manifest.

Every source stops at its stated daily limit: 500 calls for NYT and the Guardian, 100 searches and 10,000 calls for YouTube. The count is kept per day (UTC) in `~/.titus_scraper/usage.json`, shared by every run folder. Every host gets at most 2,000 requests in one run (`--max-requests-per-site`), and the run honours `Retry-After` in both its forms.

## News

### World news sites (`news`, no key)

`news` knows about 170 English-language outlets from every region (the list is `WORLD_NEWS` in the script, and `check` prints its size). It reads only the outlets of the countries you name with `--country` and the sites you add with `--site`, and only those whose `site:<domain>` row is approved. `init --country Ghana` writes a row for each Ghanaian outlet. Outlets on the blocked list are skipped. Examples:

- Ghana: GhanaWeb, TV3 News (3news.com), MyJoyOnline, Citi Newsroom and Graphic Online
- Nigeria: Punch, Premium Times and Channels TV
- Kenya: Nation and The Standard
- South Africa: News24 and Daily Maverick
- United States: The Washington Post, CNN, Fox News and NPR (AP and the NYT website are blocked)
- United Kingdom: The Independent (BBC News and The Guardian's website are blocked)
- Middle East: Arab News and The Times of Israel (Al Jazeera is blocked)
- Asia: The Hindu, Dawn, The Straits Times, The Japan Times and the South China Morning Post
- Pacific: ABC and RNZ
- Americas: CBC, The Gleaner and Trinidad Guardian
- Europe: DW, France 24 and The Kyiv Independent

For each site it reads the sitemaps that robots.txt lists (news sitemaps first, up to `--sitemaps-per-site` files) and the RSS or Atom feeds the home page announces, then keeps items that match the query. `access_report.md` lists the sites that block automated readers, list no sitemap and announce no feed, or fail. Sitemaps and feeds hold recent items, often the last few days to months, so run collect on a schedule for long windows and use GDELT, the Guardian and NYT archive mode for older news.

### Other news sources

| Source | What it gives | Limits | Access |
|---|---|---|---|
| GDELT DOC 2.0 (`gdelt`) | headlines, URLs, outlets and dates from news sites worldwide | about the last 3 months, 250 a call, one call every 5 seconds or more | no key |
| The Guardian (`guardian`, restricted) | full article text through the API, back to 1999 | its terms forbid text and data mining, and say to delete or re-request content at least every 24 hours. The script deletes Guardian items 24 hours after collection. Use only under a written licence | `GUARDIAN_API_KEY` and `approval_ref` |
| The New York Times (`nytimes`) | Article Search (`--nyt-mode search`) or the Archive API (`--nyt-mode archive`, every article of a month in one call): headline, abstract, lead paragraph, URL, date | NYT's FAQ has stated 5 calls a minute and 500 a day (check). The collector waits 12.5 seconds and stops at 500 | free key, `NYT_API_KEY`, and `approval_ref` (restricted). Metadata only. Pages and feeds are blocked. The API terms forbid commercial use, using the content to develop software or train AI, and giving cached data sets to anyone else, so NYT items stay out of the reading packet |
| News sitemaps (`sitemaps`) | every URL a site lists for search engines, with headline and date in Google News sitemaps, and a headline read from the URL otherwise | reads up to `--max-sitemaps` files, newest first, skipping those last changed before the window | an approved `site:<domain>` row. robots.txt is checked for every sitemap |
| Outlet feeds (`feeds --outlet NAME`) | an outlet's own RSS feed (npr) | recent items only | an approved `site:<domain>` row |
| Blogs, Substack (`feeds --feed URL`) | the site's own feed (`/feed`) | recent items, often 10 to 100. Medium's feeds are blocked | an approved `site:<domain>` row |

The Google News search routes (`--site` for feeds, `--google-news`) were removed, because Google News is blocked. Report coverage by outlet so readers can see the mix.

### GhanaWeb and other sites without an API

1. Read the site's terms of use and robots.txt (`https://www.ghanaweb.com/robots.txt`). robots.txt says which paths a crawler may visit. It is not permission to reuse the content. Record both in `sources.csv`, and approve the `site:ghanaweb.com` row only if the terms allow it.
2. Collect headlines with `--platforms sitemaps --site ghanaweb.com`. The collector reads the sitemaps that robots.txt lists, skips disallowed paths, and keeps headlines that match the query.
3. GhanaWeb and MyJoyOnline are headlines only (`SITE_RULES`). For another site, fill in article text with `fetch-text` only when its terms allow it and its `fulltext:<domain>` row is approved. If they don't, or they are unclear, keep the headlines only.
4. To cross-check coverage, collect the same dates through GDELT (`--platforms gdelt`), and compare the "Same URL found by several sources" table in the audit. Disagreement is evidence about coverage, and belongs in the limits.

### GDELT for blocked and headlines-only outlets

For an outlet that is blocked or headlines only, GDELT is the route that stays open. It gives the headline, the link, the outlet and the date, read from GDELT's own index, so the outlet's site is never contacted. Use it to count coverage and to find which stories ran. It gives no article text. A GDELT link to a blocked outlet is never fetched, and a link to any other outlet is fetched only when that outlet has its own approved `fulltext:<domain>` row. Say in the limits that these outlets appear as headlines from GDELT.

### Full article text

| Route | Outlets |
|---|---|
| API | The Guardian, only under a written licence (restricted source) |
| `fetch-text` | only the sites with an approved `fulltext:<domain>` row, or the `--domains` listed among them. robots.txt, paywall and block checks apply to every page and every redirect |
| never | the blocked sites and the headlines-only sites in `SITE_RULES` |

## Blogs (`blogs`, no key)

WordPress.com tag feeds (`wordpress.com/tag/<tag>/feed/`), built from each hashtag and phrase. Medium is blocked: its Rules forbid automated access. Feeds carry recent posts only. Add any blog or Substack with `--feed URL`.

## Videos

`videos` lists posts with a video. `transcribe --approved` reads the audio of direct video files and streams (Mastodon attachments, Bluesky videos, links to .mp4 files) and transcribes it on the user's computer with faster-whisper, English only. It reads only from hosts with an approved `video:<domain>` row in `sources.csv` (add one with `init --video DOMAIN`). The script downloads each video itself, through the same checks and request log as every other request, so the approved hosts, the blocked list, robots.txt and the per-host budget apply to every playlist and segment. ffmpeg then reads only the local copy (`-protocol_whitelist file`) and never sends a request of its own. For a stream the script takes the audio-only rendition when there is one, or else the lowest-bandwidth variant, and only the segments that cover `--max-minutes`. It skips encrypted and byte-range streams, streams with more than 600 segments or more than 8 nested playlists, and downloads over 300 MB. The download is deleted once the audio is written. YouTube videos are not transcribed, because YouTube's terms bar downloading them and its caption download needs the channel owner's permission.

## Keys: how to add them

| Source | Environment variables | Where to get it |
|---|---|---|
| Bluesky | `BSKY_HANDLE`, `BSKY_APP_PASSWORD` | Bluesky app, Settings, Privacy and security, App passwords |
| YouTube | `YOUTUBE_API_KEY` | Google Cloud Console: enable YouTube Data API v3, then create an API key |
| The Guardian | `GUARDIAN_API_KEY` | open-platform.theguardian.com/access |
| The New York Times | `NYT_API_KEY` | developer.nytimes.com: create an app with Article Search and Archive |
| Reddit | `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, `REDDIT_USER_AGENT` (required, in Reddit's form `<platform>:<app id>:<version> (by /u/<username>)`) | reddit.com/prefs/apps, plus Reddit for Researchers approval (restricted) |

Set them with `export NAME=value` in the terminal (Mac or Linux), or add that line to `~/.zshrc`. On Windows use `setx NAME value`. In a cloud environment, add them in the environment's settings. Then run `check`.

Expect large outlets to stay headline-only. Paywalls and blocks are a finding about access to report. Never work around them.

## Discovery aids, not datasets

- **Search engines** rank, personalise and cap results. Use them to find sources and feeds, never as the sample.
- **Common Crawl** (commoncrawl.org) keeps a large archive of web pages with a public URL index. It is a sample of the web, and the original sites' terms still apply. It can help find old URLs on a domain, which the sitemaps collector can't reach. The skill doesn't read it directly.

## Not reachable for free

| Platform | Why |
|---|---|
| X | API search is paid, and the free tier doesn't cover research search |
| LinkedIn | reading member posts is limited to approved partners |
| Facebook | public-post access goes through Meta's approved research programs |
| TikTok | the Research API is for approved researchers at eligible organisations |

When a study needs one of these, the honest options are: leave it out and say so, apply for the official research program, buy a licensed dataset, or ask account owners to donate their own data exports.
