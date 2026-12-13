# Ethics and data care

Public posts are not the same as consent. In a survey of Twitter users (Fiesler and Proferes 2018), most didn't know researchers used their posts, most accepted analysis in aggregate, and many didn't want a post quoted with their name. A searchable quote can lead a stranger straight to a low-profile person. These rules follow from that. None of this is legal advice.

## Collecting

- Record the ethics review before collecting: `init --ethics approved|exempt|not-human-subjects --ethics-ref "board, number, date"`. `collect`, `fetch-text` and `transcribe` wait until it is recorded, and they never run while a review is pending.
- Use only the routes in `sources.md`. Never log in as someone to collect, rotate accounts or IP addresses, solve CAPTCHAs, or work around a rate limit, a paywall or a block.
- robots.txt says what a crawler may visit. It is not permission. Read the terms too, and record both in `sources.csv`. If permission is unclear, leave the source out or ask the site in writing. The script reads only the sources and sites approved there, and never the sites on its blocked list (`SITE_RULES`).
- Study hashtags, topics, public figures, organisations and outlets. Don't build a profile of a private individual.
- Set `TITUS_SCRAPER_CONTACT` so sites can see who is collecting and reach you. The script won't collect without it.
- Respect machine-readable opt-outs. The script skips sites that reserve text and data mining rights through TDMRep (`/.well-known/tdmrep.json` or a `tdm-reservation` header), and `fetch-text` skips pages marked `noindex`, `noarchive`, `noai` or `none`, and sites that name an RSL licence in robots.txt. `noindex` and `noarchive` are signals for search engines, not rules for research. Skipping them is a cautious choice the tool makes, not a legal need.
- Respect opt-outs. On Mastodon the script skips accounts marked `noindex` or not `indexable`, and authors whose bio, profile fields or post carry #nobot, #noindex, #nosearch or #noarchive.
- Read one account (`--type user`) only when it belongs to a public figure, an organisation or an outlet, and give the reason with `--public-figure`.
- When a source needs a key or login you don't have, skip it. Never borrow someone else's account or key.
- Transcribe videos only after the user approves, only English ones, only from hosts approved in `sources.csv` after reading their terms, on the user's own computer, and never from YouTube, whose terms bar downloading. Delete the audio after use. A transcript of an ordinary person follows the same quoting rules as their posts.
- Don't infer sensitive traits (health, sexuality, religion, immigration status, politics of a named private person) about identifiable people. Don't call accounts bots, or guess their demographics or location, from weak signals.

## Storing

- Keep run folders on your own computer or your institution's storage. Don't upload other people's posts to shared drives or cloud notebooks.
- Keep the minimum: the analysis needs only text, time, platform and counts. Leave out profile details.
- Keys stay in environment variables, never in files, notebooks or version control.
- Say whether any text was sent to an outside AI service. Prefer local models for sensitive topics. This skill runs inside an AI assistant, which reads the reading packet and the notes. Items from outlets whose terms forbid AI use (`ai_use=forbidden` in the outlet register, `references/policy/outlets.csv`) are kept out of what it reads, and the report counts them.
- Record where the commands run and where the data is stored (`init --compute`). A local model in a hosted notebook or on a cloud machine still processes the data there. Uploads, shared coder access and outside AI services each need the sources' permission and the study's privacy review.
- Items are deleted when the retention period in `study.json` runs out (365 days after collection by default, `init --retain-days` to change it). Every command enforces it when it runs. A folder nobody opens isn't purged, so run `purge --data <folder> --expired` once a day from a scheduled job for each run folder you keep.
- YouTube's developer policies limit how long you may keep API data. The script deletes YouTube items 30 days after collection, each time a command loads the posts.
- Deletion requests: `purge --author HANDLE`. It deletes the person's items and carries the deletion into every file built from them: cached text, transcripts, the cleaned and analysed tables, the coder sheets, the reading packet, the source list and the headlines. It doesn't edit or delete reports, web pages, Word files or blog drafts already written: rebuild them, and delete the old copies and any copy you shared. It also deletes the saved responses for that platform, which may hold the person's posts inside larger pages. Then rerun `audit`, `analyze` and `digest`. `report` waits until you do.
- A reasonable choice is to delete raw text a few months after publishing, and keep aggregates and post ids. Set `--retain-days` to match.
- EU and UK data protection law (the GDPR and the UK GDPR) can apply to an individual researcher. Whether it does depends on where you or your institution are established, and on whether the study monitors the behaviour of people in the EU or UK (Article 3). A person from the EU or UK in the data does not settle the question alone, so ask your institution's data protection office. Where the law applies:
  - Record a lawful basis under Article 6. For university research this is often public task or legitimate interests.
  - Record a separate Article 9 condition for special-category data. Political opinions, religious beliefs, health, sex life or sexual orientation, and racial or ethnic origin are special categories, and posts about a political movement often reveal political opinions. Conditions that may fit are data the person has manifestly made public (9(2)(e)) and research with safeguards (9(2)(j)), where national law provides for it.
  - Apply the research safeguards of Article 89: collect the minimum, keep identifiers apart from text, and pseudonymise where you can.
  - Default to aggregate analysis. Make no account-level inference about political views, health or other sensitive traits, above all for ordinary users and minors.
  - Publish a removal contact, and honour requests with `purge`.
  Write these down in `protocol.md` under "Ethics review".
- Have a plan for a leaked key, unexpected private data in a response, or a takedown request: who acts, and how fast.

## Publishing

- Lead with aggregates.
- Quote public figures, organisations and outlets word for word with attribution and a link, since their public statements are the point.
- For ordinary users: no handles, no embeds, no word-for-word quotes, because a platform search can find an exact quote. Paraphrase, check that a search can't trace the paraphrase back, or label a composite quote as composite.
- Don't quote ordinary users at all on health, sexuality, immigration status, or anything involving children.
- Before publishing, run `recheck`. It checks that every Mastodon and Bluesky post the blog post links to still exists, and deletes the ones that are gone. Remove their links and paraphrases from the post. Open the links from other platforms by hand.
- Quote news articles briefly with a link. Don't reproduce article text at length.
- Never publish the raw dataset. Share code, the protocol, the query dictionary, the `public/` folder and, where the platform allows, post ids, so deletions carry through.
- State the window, the sources and a removal contact in the post.

## Private and public outputs

Treat the whole run folder as private. The raw, cleaned and analysed tables, cached pages, transcripts, coder sheets, the reading packet, the source lists, saved responses and the request log can each identify people or lead a search back to them. `export` writes `public/`, the one folder meant to leave your computer: the report and aggregate tables with small counts hidden (`--min-count`, 10 by default), and words and hashtags only when enough different accounts use them. Share coder sheets only with the coders, under the same rules as the data. Keep a dated record of permissions, removals and the publication conditions each source sets.

Further reading: the AoIR Internet Research Ethical Guidelines 3.0 (aoir.org/ire30) and UKRI's guidance on internet-mediated research.
