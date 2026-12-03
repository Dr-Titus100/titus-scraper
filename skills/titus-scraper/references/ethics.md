# Ethics and data care

Public posts are not the same as consent. In a survey of Twitter users (Fiesler and Proferes 2018), most didn't know researchers used their posts, most accepted analysis in aggregate, and many didn't want a post quoted with their name. A searchable quote can lead a stranger straight to a low-profile person. These rules follow from that. None of this is legal advice.

## Collecting

- Use only the routes in `sources.md`. Never log in as someone to collect, rotate accounts or IP addresses, solve CAPTCHAs, or work around a rate limit, a paywall or a block.
- robots.txt says what a crawler may visit. It is not permission. Read the terms too, and record both in `sources.csv`. If permission is unclear, leave the source out or ask the site in writing. The script reads only the sources and sites approved there, and never the sites on its blocked list (`SITE_RULES`).
- Study hashtags, topics, public figures, organisations and outlets. Don't build a profile of a private individual.
- Set `TITUS_SCRAPER_CONTACT` so sites can see who is collecting and reach you. The script won't collect without it.
- Respect opt-outs. On Mastodon the script skips accounts marked `noindex` or not `indexable`, and authors whose bio, profile fields or post carry #nobot, #noindex, #nosearch or #noarchive.
- Read one account (`--type user`) only when it belongs to a public figure, an organisation or an outlet, and give the reason with `--public-figure`.
- When a source needs a key or login you don't have, skip it. Never borrow someone else's account or key.
- Transcribe videos only after the user approves, only English ones, only from hosts approved in `sources.csv` after reading their terms, on the user's own computer, and never from YouTube, whose terms bar downloading. Delete the audio after use. A transcript of an ordinary person follows the same quoting rules as their posts.
- Don't infer sensitive traits (health, sexuality, religion, immigration status, politics of a named private person) about identifiable people. Don't call accounts bots, or guess their demographics or location, from weak signals.

## Storing

- Keep run folders on your own computer or your institution's storage. Don't upload other people's posts to shared drives or cloud notebooks.
- Keep the minimum: the analysis needs only text, time, platform and counts. Leave out profile details.
- Keys stay in environment variables, never in files, notebooks or version control.
- Say whether any text was sent to an outside AI service. Prefer local models for sensitive topics.
- YouTube's developer policies limit how long you may keep API data. The script deletes YouTube items 30 days after collection, each time a command loads the posts.
- Deletion requests: `purge --author HANDLE`. It deletes the person's items and carries the deletion into every file built from them: cached text, transcripts, the cleaned and analysed tables, the coder sheets, the reading packet, the source list and the headlines. It also deletes the saved responses for that platform, which may hold the person's posts inside larger pages. Then rerun `audit`, `analyze` and `digest`. `report` waits until you do.
- A reasonable default is to delete raw text a few months after publishing, and keep aggregates and post ids.
- If the data includes people in the EU or UK, data protection law applies even to an individual researcher. Write a short note on your lawful basis (usually legitimate interest), keep identifiers apart from text, and publish a removal contact.
- Have a plan for a leaked key, unexpected private data in a response, or a takedown request: who acts, and how fast.

## Publishing

- Lead with aggregates.
- Quote public figures, organisations and outlets word for word with attribution and a link, since their public statements are the point.
- For ordinary users: no handles, no embeds, no word-for-word quotes, because a platform search can find an exact quote. Paraphrase, check that a search can't trace the paraphrase back, or label a composite quote as composite.
- Don't quote ordinary users at all on health, sexuality, immigration status, or anything involving children.
- Before publishing, run `recheck`. It checks that every Mastodon and Bluesky post the blog post links to still exists, and deletes the ones that are gone. Remove their links and paraphrases from the post. Open the links from other platforms by hand.
- Quote news articles briefly with a link. Don't reproduce article text at length.
- Never publish the raw dataset. Share code, the protocol, the query dictionary, aggregate tables and, where the platform allows, post ids, so deletions carry through.
- State the window, the sources and a removal contact in the post.

Further reading: the AoIR Internet Research Ethical Guidelines 3.0 (aoir.org/ire30) and UKRI's guidance on internet-mediated research.
