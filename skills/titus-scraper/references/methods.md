# Methods: what each step does and how to read it

## Evidence kept from collection

| File | What it holds |
|---|---|
| `raw_responses/<source>/*.gz` | every response body, gzipped and unchanged, only when collect ran with `--keep-raw` |
| `requests.jsonl` | one line per request: time, source, method, URL with keys replaced by `REDACTED`, status, bytes, SHA-256 of the body, rate-limit headers, attempt, records returned, each redirect, and the raw file when `--keep-raw` saved one. A request the script refused to send (blocked site, robots.txt) has status `refused` and the reason |
| `manifest.jsonl` | one line per source per collect run: query, search strings, window, status, rows, error, the hosts it contacted, the sites skipped because they weren't approved, Mastodon posts skipped because their authors opted out, and the `--public-figure` reason for an account study. A `purge` line lists the derived files it changed |
| `study.json` | the ethics review (status, reference, date recorded), the retention period in days, and where the work runs |
| `public/` | from `export`: the report files and aggregate tables with small counts hidden, and a README. The only folder meant to be shared |
| `outputs/recheck.json` | from `recheck`: how many linked posts were checked, the ones that were gone and deleted, and the links it could not check |
| `raw/*.parquet` | the normalised records, one row per item |

When the user approves transcription, the tool keeps the transcripts in `videos/transcripts.parquet` with the detected language and its probability, and the cleaning step adds each one to its post's text.

Each record keeps the platform, its id, URL, handle, permanent account id, display name, time, raw text, kind (post, comment, repost, headline, summary, article), parent, engagement counts, the query that found it, the endpoint, and for news the article text status. A post collected twice keeps its newest copy.

## Cleaning

The tool keeps three versions of each text: `text` (unchanged), `text_norm` (Unicode normalised, without invisible characters or extra spaces) and `text_clean` (for models and counting: links become `http` and handles become `@user`, the convention the sentiment model learned from). Hashtags, emoji and punctuation stay. The tool removes stop words only for word counts, never before a model.

The steps, in order, each counted per source in the audit:

1. It drops empty items.
2. It drops items outside the window.
3. It drops items that don't match the query dictionary (search APIs match loosely). Comments on matched posts stay.
4. It sets reposts aside.
5. It merges exact duplicates (after normalising case, links, handles and punctuation). The first copy stays and `copies` counts them.
6. It merges near-duplicates with MinHash: 5-character shingles, 64 hash functions in 16 bands, and a match at Jaccard similarity 0.85 or more. This catches syndicated articles and lightly edited copy-paste campaigns. Their copies count toward the first item.
7. It drops non-English items with lingua, and keeps posts under 3 words, since language detection fails on them.
8. It flags suspect items and keeps them: accounts in the top 1% by volume with 20 or more posts, link-only posts, and hashtag stuffing (6 or more tags making up half the words). The robustness table shows results without them. Don't call flagged accounts bots. The flags measure behaviour. They say nothing about who runs an account.

## The audit

`audit.md` is the collection report to read before any model result. It shows what each step removed per source, how items matched the query, dates per source, empty days or weeks, missing fields, failed requests and their status codes, posts per account (median, 90th percentile, top 1% and top 10 shares), news outlet concentration, article text status, and how often different sources found the same URL. Its warnings flag what can change a conclusion: a few accounts writing much of a platform's posts, a few outlets dominating the news, failed requests, empty stretches, and sources where most items were off topic. Don't take a conclusion to readers while an unresolved warning could change it.

## Analysis

**Descriptives.** Items, unique accounts or outlets, the share of posts, replies, reposts and news items, engagement median and quantiles, linked domains and the commonest hashtags. Engagement is skewed, and each platform counts it differently, so compare medians within a platform.

**Volume.** Daily bins for windows under three weeks, weekly otherwise. The first and last bins can be partial. Ten thousand posts on one platform and a thousand on another reflect API limits as much as attention, so compare shapes over time and leave raw totals across platforms aside.

**Sentiment, emotion and stance.** Shares come with 95% Wilson intervals, per platform and overall. Sentiment is tone. Stance is position. A furious post can support a movement, which is why the stance by sentiment table exists. Use stance for "where people stand" and sentiment only when the question is about tone. Both need validation before they go in the blog.

**Topics.** BERTopic (embeddings, clustering, class-based TF-IDF) runs on 200 or more posts when installed. An NMF baseline on TF-IDF always runs, refitted with three seeds. Each topic's stability is the overlap of its top words with the best match in the other fits. Name only stable topics (about 0.5 or more), read sample posts before naming any topic, and keep BERTopic's outlier group (topic -1) in mind. Topics are a tool for exploring. Don't report them as measurements.

**Keyness.** For each comparison (favor vs against, positive vs negative, each platform vs the rest, news vs social, later vs earlier half), the log-odds ratio with an informative Dirichlet prior (Monroe, Colaresi and Quinn 2008) gives each word a z-score. The prior shrinks rare words, so a word seen twice can't top the list. A z above 2 leans clearly to one side. Keyness shows how groups talk differently, and the reading packet shows why.

**Main headlines.** The tool groups news headlines into a story when they share most of their words (Jaccard 0.4 or more on content words, at least two shared) and appeared within five days of each other. It ranks stories by the number of outlets that ran them, then by items. `headlines.json` keeps up to six links per story. Wire stories reprinted by many outlets rank high, so say when a story's reach comes from syndication.

**Networks.** By default the tool builds a directed word network from all the collected text pooled together: posts, comments, headlines, article text, blog posts and video transcripts. An arrow from A to B counts how often B follows A within three words, once stop words are out, summed over the whole dataset, and the line width grows with that count. The network keeps the 80 most frequent words and the 220 strongest arrows, with modularity communities for colour. `word_flow_edges.csv` lists the arrows with their counts in both directions. Arrows show word order (how people phrase things). They say nothing about cause or time. `--network post` gives the older undirected network of words used in the same post, with NPMI on edges, where line width shows how many posts use both words and a key gives the post counts. The hashtag network links tags used together, with Louvain communities. On the map, a line's width shows how many posts use both tags, and a key gives the post counts. Hashtag communities often map to camps or sub-movements. Check by reading posts.

**Robustness.** The tool recomputes the headline shares on social posts only, original posts only, without suspect accounts, with each account capped at 5 posts, exact-hashtag matches only, phrase matches only, without counter-tag matches, without the top 5 outlets, and with every platform weighted equally. You can state a finding that holds across the rows plainly. One that moves a lot depends on that choice, so say which version you report and why.

## Comparing topics

`compare` reads the analysed posts of two to four run folders and writes `comparison.md` and `comparison.json` into its own folder.

- **Size and timing.** Items per topic and platform, the three busiest weeks for each, and the correlation of the two volume series. Volume across topics reflects search limits as much as attention, so compare shapes and peaks before totals.
- **Tone and stance.** For each label, each topic's share and the difference between topics with a 95% interval by Newcombe's method (built from the two Wilson intervals). The comparison runs overall, on every platform both topics share, and with platforms weighted equally. A difference is "clear" when its interval leaves out zero. A difference that is clear overall but on no single platform usually comes from the platform mix. The model measures stance toward each topic's own target, so compare how divided each conversation is.
- **Words.** Log-odds keyness of one topic against the other, with every query's own words removed so the tags don't top the list.
- **Overlap.** Items that both searches found (same platform and post id), accounts that posted on both topics (counted, never listed), outlets that covered both, hashtags used in both, and a sample of the items that mention both, which show how people connect or contrast the topics.

The PDF built on the comparison folder opens Part 2 with these tables and figures, then includes each topic's full report.

## Reproducibility

`run_meta.json` keeps the query dictionary, the window, package versions, model names, seeds, the script's version and SHA-256, and the command. Keep the protocol, `sources.csv`, `requests.jsonl`, the manifest, the codebook, the agreement and validation files, the aggregate tables behind each figure, and a limitations list with each published report.
