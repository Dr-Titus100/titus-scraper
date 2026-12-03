# The protocol, the query dictionary and the pilot

A study is only as good as the rules it set before the data came in. Writing them first stops the results from quietly reshaping the question. `init` writes a `protocol.md` template into the run folder. This file explains how to fill it in.

## What the protocol settles

Answer these in writing with the user before collecting:

1. The exact hashtag, topic or account, and its platform.
2. The window, in UTC.
3. Languages and places in scope. The analyze step keeps English unless you pass `--all-languages`.
4. The purpose: academic, journalistic, nonprofit or commercial. Some sources allow only non-commercial use.
5. What the conclusion is about. By default it is about the collected sample. A claim about a wider population needs a sampling design this skill doesn't provide.
6. The unit of analysis: post, comment, article or headline.
7. Whether replies and comments count, and how to treat reposts. The skill sets reposts aside from text analysis (they repeat someone else's words) and counts them in the descriptives.
8. Whether linked articles are read in full (`fetch-text`, for the domains approved in `sources.csv`) or as headlines.
9. Whether account names may appear in the published post. The default is no for ordinary users.
10. Whether ethics review is available or needed. Many institutions require it for sensitive topics or identifiable people.
11. The budget: API quotas, computing time, storage.

Commit the protocol to version control, or keep a dated copy, before large-scale collection. Log later changes under "Changes" instead of rewriting rules.

## The query dictionary

Searching only the literal hashtag misses most of a conversation. Searching loosely pulls in noise. The dictionary sits between the two, and every variant has a match type, so you can report results per type:

| Match type | What it means | Set with |
|---|---|---|
| hashtag | the exact tag, as a whole tag, in any case (`#BLM` and `#blm` match, `#BLMX` doesn't) | `--value` for a hashtag query (one tag or several, separated by commas), `--alias "#TAG"` |
| phrase | the words in the text without the tag, spacing and punctuation ignored | built from the hashtag's camel case or the topic sentence, `--alias "phrase"` |
| counter | opposing tags or phrases, collected and reported apart | `--counter "#TAG"` or `--counter "phrase"` |
| reply-to-match | a comment on a matched post, kept with its post | automatic |
| exclude | a phrase that marks a false match, so the item is dropped | `--exclude "phrase"` |

An example for Black Lives Matter:

```text
canonical concept:  Black Lives Matter
exact hashtags:     #BlackLivesMatter, #BLM
phrase:             black lives matter
counter-tags:       #AllLivesMatter, #BlueLivesMatter (reported separately)
exclusions:         bureau of land management (the other BLM)
translations:       only for languages in scope
misspellings:       reviewed by hand in the pilot
```

### Several hashtags for one topic

A movement often travels under several tags. List them all in `--value`, separated by commas or spaces:

```text
--value "#MakeAmericaGreatAgain,#MakeAmericanGreatAgain,#MAGA,#maga,#makeamericagreatagain,#MAKEAMERICAGREATAGAIN"
```

- Matching ignores case, so `#MAGA`, `#maga` and `#Maga` are one tag, searched once. The query dictionary in the protocol and the PDF lists each tag once with every spelling given, for example `#maga (given as #MAGA, #maga)`.
- A misspelling is a different string, so `#MakeAmericanGreatAgain` stays a tag of its own. Include common misspellings only after the pilot shows them in use, and report how many items each one brought in.
- Phrases come from CamelCase. `#MakeAmericaGreatAgain` also searches the phrase "make america great again". `#makeamericagreatagain` and `#MAKEAMERICAGREATAGAIN` can't be split into words, so give the CamelCase spelling at least once.
- Short tags such as `#MAGA` or `#BLM` match only as whole tags, so a word like "magazine" never counts.
- The first tag in the list names the topic in the protocol and the PDF.

### Comparing topics

When you plan to compare two topics, write one protocol per topic with the same window, sources, cleaning rules and models, and write each stance target in that topic's own terms. Decide before collecting what to compare (volume, tone, stance, vocabulary, overlap), so nobody can choose the comparison after seeing the results. The model measures stance toward each topic's own target, so stance shares say how divided each conversation is, and say nothing about which side is right.

For a topic sentence, list the core phrases, named people, organisations, places and events, synonyms and abbreviations, the slogans and hashtags that go with it, policy vocabulary, and words that mark common false matches. Note the events in the window (elections, court rulings) that will drive spikes.

For an account, give a platform-qualified identifier (`user@mastodon.social`, `name.bsky.social`, a YouTube @handle). The skill stores the platform's permanent account id (Bluesky DID, YouTube channel id, Mastodon account URL) next to the handle, because handles change. The `kind` field keeps originals, replies and reposts apart. Never treat the same name on two platforms as the same person without evidence from the platforms themselves.

## The pilot

1. Collect with `--limit 200` on each source.
2. Run `audit` and read `audit.md`. A source where most items were off topic has a search string problem.
3. Run `sample --tasks relevance --n 200` and have two people label each item relevant, partly or irrelevant. Then `agree` and `score --tasks relevance`.
4. If fewer than about 80% of items are relevant, tighten the dictionary: drop loose aliases, add exclusions, and repeat.
5. Record the final precision and the dictionary version in the protocol.

Nobody can know the true recall, because no one has the full set of posts. Report what the query covered (sources, variants, dates, counts) instead of claiming completeness.

## Known gaps to write down

- Platform search ranking is not random, and it changes.
- Mastodon has no single database. Each server sees the posts its users follow.
- GDELT and news feeds reach back weeks or months at most.
- Feeds carry only recent items. A long history needs collection on a schedule.
- Paywalled and blocked outlets stay as headlines.
- Sources the skill can't reach (X, LinkedIn, Facebook, TikTok) are absent.
