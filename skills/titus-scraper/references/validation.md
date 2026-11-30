# Validation: checking the labels against people

A model's label is a guess. Before a share such as "44% of posts support the movement" goes into the blog, check the guess against a few hundred items that two people labelled on their own. The check answers three questions. Do two people agree (is the task clear)? Does the model agree with them (is it good enough)? And what are the shares once you correct for the model's mistakes?

The same steps check the query itself: the `relevance` task measures how many collected items are really about the topic.

## 1. Write the codebook first

Freeze it before anyone labels, and don't change it after seeing the model's results. Save it as `validation/codebook.md`:

```markdown
# Codebook: <query>, version 1, <date>

Unit: one item as shown in the sheet. Judge only the text shown. Don't open
links or look up the author.

## Relevance
- relevant: the item is about <topic>.
- partly: it mentions <topic> in passing while being about something else.
- irrelevant: a false match (another meaning of the tag or phrase, spam).

## Stance toward <target>
- favor: the author supports <target>, including angry posts defending it.
- against: the author opposes or mocks <target>.
- none: news with no opinion, questions, off-topic uses, or unclear posts.
Rules:
- Quoting an opponent in order to criticise them is favor.
- Sarcasm: label the intended meaning, even when the surface words say the opposite.
- If you can't tell after 15 seconds, choose none.

## Sentiment (overall tone, not stance)
- positive, neutral or negative.
- "Furious that the officers walked free again" is negative in sentiment
  and favor in stance.

## Examples
<three to five paraphrased examples per label, with the right answer>
```

Watch for slang, sarcasm, emoji, quotation, headlines, slogans, local varieties of English such as Ghanaian English, and code-switching. These are where models fail most, so put examples of them in the codebook.

## 2. Draw the sample

```bash
python titus_scraper.py sample --data runs/blm --tasks stance,sentiment,relevance --n 300
```

`sample` stratifies by platform and by the model's label for the first task, so rare labels get checked too. Files in `validation/`:

- `coder_A.csv` and `coder_B.csv`: the same items in different orders, with empty label columns and no model labels.
- `key.csv`: item number, post id, model labels and sampling weights. Coders don't open it.
- `labels.json`: the allowed labels.

300 is a good default and 200 a floor. Go to 500 with more than three labels or a rare label. For the relevance pilot, run `sample --tasks relevance` after `audit`, before any model runs.

## 3. Label independently

Two people label their own sheet without talking about specific items. One coder alone gives no agreement figure, so a second person matters. Budget about 30 seconds an item.

## 4. Measure agreement

```bash
python titus_scraper.py agree --data runs/blm --tasks stance,sentiment,relevance
```

It reports percent agreement, Cohen's kappa and Krippendorff's alpha per task, and writes `adjudicate.csv` with both labels side by side.

| Kappa | Reading | What to do |
|---|---|---|
| 0.80 or more | almost perfect | go on |
| 0.60 to 0.80 | substantial | go on |
| 0.40 to 0.60 | moderate | sharpen the codebook with the disagreements as examples, then relabel |
| under 0.40 | poor | the task is unclear. Rewrite the codebook or drop the label |

If people can't agree, no model score means anything.

## 5. Settle the gold labels

`adjudicate.csv` already holds the agreed label in each `<task>_gold` column wherever the coders matched. For the blank rows, the two coders discuss and pick one label by the codebook. Keep a note of the rules the discussion produced, and add them to the codebook's next version.

## 6. Score

```bash
python titus_scraper.py score --data runs/blm --tasks stance,sentiment,relevance
```

`validation/validation_<task>.json` holds accuracy, macro-F1, per-class precision, recall and F1, macro-F1 by platform, the confusion matrix, the model's shares, the corrected shares with 95% bootstrap intervals, and a verdict:

| Macro-F1 | Verdict | In the blog |
|---|---|---|
| 0.70 or more | usable | corrected shares with intervals |
| 0.50 to 0.70 | weak | corrected shares with intervals and a plain warning |
| under 0.50 | don't report | leave the measure out and say why |

Report macro-F1 and per-class precision and recall alongside accuracy. Accuracy looks good when one label dominates.

**Corrected shares.** For each label the model gives, the gold labels in the sample show what those items really are. For example, 80% of the items the model called "against" are really against and 15% are really favor. Applying those rates to the model's shares on the full data gives corrected shares. This works because the sample was drawn at random within each model label.

**Relevance** has no model. Its score is the query's precision with a Wilson interval, strict (relevant only) and counting partly relevant, plus a version weighted by the sampling weights. Under about 80%, tighten the query.

## Going further

To train your own classifier on the gold labels, split by time, author or conversation. A random split lets near-identical posts from one author land on both sides. Keep a held-out test set that no one looks at until the end. SetFit suits a few hundred labels. A local instruction model can act as a third coder for comparison. It never replaces the human coders.
