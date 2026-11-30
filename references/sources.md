# Sources: what each one gives, its limits and how to reach it

Platform rules change often. The limits below come from official pages as last read, and the ones marked "check" could not be confirmed for this release. Before each study, open the terms and docs links that `init` puts in `sources.csv`, and fill in the date checked. When a call fails in a way that contradicts this file, trust the error and tell the user.

## Social platforms

| Source (`--platforms`) | What it gives | Limits | Access | Account format for `--type user` |
|---|---|---|---|---|
| Bluesky (`bluesky`) | keyword and hashtag search, author feeds with reposts kept apart | 100 posts a call. Search ranking affects coverage | app password: `BSKY_HANDLE`, `BSKY_APP_PASSWORD` | `name.bsky.social` |
| Mastodon (`mastodon`) | public hashtag timelines from several servers, public account statuses | 40 posts a call. Each server sees only what reaches it. Some servers require login for hashtag timelines and are skipped | none | `user@server` |
| YouTube (`youtube`) | video search, comment threads, a channel's uploads | 100 `search.list` calls a day plus 10,000 units for other calls | API key: `YOUTUBE_API_KEY` | `@handle` |
| Reddit (`reddit`) | subreddit search, submissions and comments | about 100 queries a minute | new apps need Reddit's approval, and its access rules have changed several times (check) | username |
| Threads (`threads`) | keyword search back to July 2023 | 2,200 queries a day | searching other people's posts needs Meta's approval of `threads_keyword_search` | `me`, or `handle:keyword` |
| Instagram (`instagram`) | hashtag media from the last 24 hours, Business and Creator accounts | 30 hashtags per 7 days | Business or Creator account and Public Content Access review | username |

Mastodon servers have their own rules. Some forbid research collection. Read each server's about page and drop servers that refuse with `--mastodon-server`.

## News

### World news sites (`news`, no key)

`news` reads about 170 English-language outlets from every region (the list is `WORLD_NEWS` in the script, and `check` prints its size). Examples: GhanaWeb, TV3 News (3news.com), MyJoyOnline, Citi Newsroom and Graphic Online in Ghana; Punch, Premium Times and Channels TV in Nigeria; Nation and The Standard in Kenya; News24 and Daily Maverick in South Africa; AP, The New York Times, The Washington Post, CNN, Fox News and NPR in the United States; BBC News, The Guardian and The Independent in the United Kingdom; Al Jazeera, Arab News and The Times of Israel in the Middle East; The Hindu, Dawn, The Straits Times, The Japan Times and the South China Morning Post in Asia; ABC and RNZ in the Pacific; CBC, The Gleaner and Trinidad Guardian in the Americas; DW, France 24 and The Kyiv Independent in Europe.

For each site it reads the sitemaps that robots.txt lists (news sitemaps first, up to `--sitemaps-per-site` files) and the RSS or Atom feeds the home page announces, then keeps items that match the query. `--country` narrows the list, and `--site DOMAIN` adds any other public site. Sites that block automated readers, list no sitemap and announce no feed, or fail are listed in `access_report.md`. Sitemaps and feeds hold recent items, often the last few days to months, so run collect on a schedule for long windows and use GDELT, the Guardian and NYT archive mode for older news.

### Other news sources

| Source | What it gives | Limits | Access |
|---|---|---|---|
| GDELT DOC 2.0 (`gdelt`) | headlines, URLs, outlets and dates from news sites worldwide | about the last 3 months, 250 a call, one call every 5 seconds or more | no key |
| The Guardian (`guardian`) | full article text through the API, back to 1999 | free developer key, non-commercial use | `GUARDIAN_API_KEY` |
| The New York Times (`nytimes`) | Article Search (`--nyt-mode search`) or the Archive API (`--nyt-mode archive`, every article of a month in one call): headline, abstract, lead paragraph, URL, date | NYT's FAQ has stated 5 calls a minute and 500 a day (check). The collector waits 12.5 seconds and stops at 500 | free key, `NYT_API_KEY`. Metadata only. Pages are never fetched |
| News sitemaps (`sitemaps`) | every URL a site lists for search engines, with headline and date in Google News sitemaps, and a headline read from the URL otherwise | reads up to `--max-sitemaps` files, newest first, skipping those last changed before the window | none. robots.txt is checked for every sitemap |
| Outlet feeds (`feeds --outlet NAME`) | an outlet's own RSS feed (bbc, npr, guardian, nytimes, aljazeera, pbs) | recent items only | none |
| Outlet search (`feeds --outlet NAME`, `--site DOMAIN`, `--google-news`) | headline, outlet and date from a Google News feed, optionally limited to one site | about the last 30 days, about 100 items a feed. Discovery only: links point to Google | none. Google's terms apply |
| Blogs, Medium, Substack (`feeds --feed URL`) | the site's own feed (`/feed`, `medium.com/feed/@author`, `medium.com/feed/tag/<tag>`) | recent items, often 10 to 100 | none |

`--outlet` knows these names: ap, reuters, nytimes, washingtonpost, wsj, usatoday, latimes, cnn, foxnews, msnbc, nbc, cbs, abc, npr, pbs, politico, thehill, axios, bloomberg, newsweek, time, theatlantic, propublica, nationalreview, bbc, guardian, aljazeera, independent, cbc, abc-au, dw, france24, ghanaweb, myjoyonline, citinewsroom, graphic, modernghana, punch, premiumtimes, nation-ke, dailymaverick, news24. Any other outlet works with `--site DOMAIN`. Report coverage by outlet so readers can see the mix.

### GhanaWeb and other sites without an API

1. Read the site's terms of use and robots.txt (`https://www.ghanaweb.com/robots.txt`). robots.txt says which paths a crawler may visit. It is not permission to reuse the content. Record both in `sources.csv`.
2. Collect headlines with `--platforms sitemaps --site ghanaweb.com`. The collector reads the sitemaps that robots.txt lists, skips disallowed paths, and keeps headlines that match the query.
3. If the terms allow it, fill in article text with `fetch-text --domains ghanaweb.com`. If they don't, or they are unclear, keep the headlines only.
4. To cross-check coverage, collect the same dates through `feeds --site ghanaweb.com` and GDELT (`--platforms gdelt`), and compare the "Same URL found by several sources" table in the audit. Disagreement is evidence about coverage, and belongs in the limits.

### Full article text

| Route | Outlets |
|---|---|
| API | The Guardian, automatically |
| `fetch-text` | every public news site and blog in the data, or only the `--domains` listed. robots.txt, paywall and block checks apply to every page |
| never | nytimes.com (its terms bar automated collection, so use the APIs), Google News links |

Check each site's terms before publishing, and leave out with `--domains` any site whose terms forbid automated reading.

## Blogs (`blogs`, no key)

Medium tag feeds (`medium.com/feed/tag/<tag>`) and WordPress.com tag feeds (`wordpress.com/tag/<tag>/feed/`), built from each hashtag and phrase. Feeds carry recent posts only. Add any blog, Substack or Medium author with `--feed URL`.

## Videos

`videos` lists posts with a video. `transcribe --approved` reads the audio of direct video files and streams (Mastodon attachments, Bluesky videos, links to .mp4 files) with ffmpeg and transcribes it on the user's computer with faster-whisper, English only. YouTube videos are not transcribed, because YouTube's terms bar downloading them and its caption download needs the channel owner's permission.

## Keys: how to add them

| Source | Environment variables | Where to get it |
|---|---|---|
| Bluesky | `BSKY_HANDLE`, `BSKY_APP_PASSWORD` | Bluesky app, Settings, Privacy and security, App passwords |
| YouTube | `YOUTUBE_API_KEY` | Google Cloud Console: enable YouTube Data API v3, then create an API key |
| The Guardian | `GUARDIAN_API_KEY` | open-platform.theguardian.com/access |
| The New York Times | `NYT_API_KEY` | developer.nytimes.com: create an app with Article Search and Archive |
| Reddit | `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, `REDDIT_USER_AGENT` | reddit.com/prefs/apps, plus Reddit's approval |
| Threads | `THREADS_ACCESS_TOKEN` | a Meta app with `threads_keyword_search` approval |
| Instagram | `IG_USER_ID`, `IG_ACCESS_TOKEN` | a Business or Creator account and Public Content Access approval |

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
