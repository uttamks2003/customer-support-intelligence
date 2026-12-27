# Day 6 Classifier Notes

Uttam Kumar · Customer Support Intelligence Platform · Synthetic data

## Results

The model reached 0.633 accuracy on held-out phrasings, against a 0.167 most-frequent baseline. The test set uses wording the model never saw in training, so this measures generalisation to new phrasing, not performance on real customer tickets.

The test set is smaller than its 120 rows suggest. Each category has 4 test phrasings, repeated about 5 times with different order numbers, so the 120 rows are really 24 distinct sentences. One failing sentence moves accuracy by about 4 percentage points, so 0.633 is a rough estimate, not a stable measurement.

## Where the errors come from

The 44 errors come from 9 distinct phrasings, and each one fails across most of its repeated copies.

| Actual to predicted | Count | Test phrasing | Likely cause |
|---|---|---|--- |
| account to promotions | 8 | unable to sign in since yesterday, it says invalid credentials | Shares generic words such as "says" with a promotions training sentence. "sign in", "invalid" and "credentials" are unseen. |
| account to technical | 4 | i got logged out and cant get back in | "logged" and "cant" are unseen. Training only has "log in". |
| promotions to product | 8 | where is the reward points bonus I was promised | "reward points" and "bonus" are unseen, so common words decide the class. |
| promotions to technical | 4 | promo code ignored at checkout even though its still in date | "checkout" appears in technical training. "promo" is unseen. |
| promotions to shipping | 3 | is the black friday deal still on for my order | "order" appears in shipping training. "black friday" is unseen. |
| billing to promotions | 5 | got a double payment taken from my account | "from my account" matches a promotions training sentence. "double payment" is unseen. |
| shipping to account | 5 | pls reroute delivery of N to my office | "to my" resembles account training. "reroute" and "office" are unseen. |
| technical to account | 4 | search results do not load and the spinner just spins | "load" does not match "loading" in training, since TF-IDF does no stemming. |
| product to technical | 3 | will the air fryer fit under a standard kitchen cabinet | "air fryer" and "fit" are unseen. |

## Why the model guesses

The per-word explanation script shows what drives each prediction.

For "unable to sign in since yesterday, it says invalid credentials", the model predicted promotions with confidence 0.25. Only 4 known words matched. The top signals were "it" (+0.350) and "says" (+0.216). Neither is a meaningful category signal. "it" appears across many training sentences, and "says" appears in a promotions sentence.

For "where is the reward points bonus I was promised", the model predicted product with confidence 0.49. Again only 4 words matched. The top signals were "is the" (+0.876) and "is" (+0.560). "was" (-0.189) pulled the score away from promotions, which produced the wrong answer.

In both cases the content words that carry meaning are unknown to the model, so it falls back on function words.

## Findings

The model treats frequent common words such as "it", "is", "says" and "was" as category signals. It does not handle new vocabulary: most content words in unseen tickets contribute nothing. Confidence is not a reliable sign of correctness. A 0.49 score came from function words alone.

This is a more useful conclusion than the headline accuracy.

## Next experiments

Change one thing at a time, re-train, and compare each report with the current 0.633 result.

1. Add `stop_words="english"` to the vectorizer, to ignore filler words such as "it", "is" and "was". If accuracy rises, the common-word problem is real. Words like "says" and "in" are not in the default list.
2. Switch to `analyzer="char_wb"` with `ngram_range=(3, 5)`, which handles word-form variation such as logged/log and loading/load. It will not help with entirely new words such as "reward".

Before changing the model, keep the current results and the confidence finding in this file. Adding training sentences copied from failing test sentences would make the test meaningless.

## Limitations

The data is synthetic, generated from templates, and the test set is small. These scores describe this sample only and should not be presented as real-world accuracy.


## Experiment 1: stop words removed

Setting: `TfidfVectorizer(ngram_range=(1, 2), stop_words="english")`.

Accuracy 0.600, against 0.633 for the baseline. Billing recall rose to 1.000 because "from" and "my" no longer linked a double-payment ticket to promotions. Product recall fell to 0.300, because "is", "does" and "what" were product signals. The change moved errors between categories and did not improve overall accuracy. Stop-word removal was not adopted.

## Experiment 2: character n-grams

Setting: `TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), lowercase=True)`.

Accuracy 0.783, against 0.633 for the baseline. Technical recall rose to 1.000 and the account/technical confusion disappeared, so word-form variation ("logged"/"log", "loading"/"load") was a real cause of errors. Promotions remained the weakest class (F1 0.486), with 11 promotions tickets predicted as billing.

The test set has 24 distinct sentences, so one sentence moves accuracy by about 4 points. Treat 0.783 as a rough estimate. The character n-gram version is kept as the working model.

## Remaining errors: vocabulary coverage

After Experiment 2, the 26 errors come from four test phrasings, plus the account sentence:

- "where is the reward points bonus I was promised" (6 errors, predicted billing): "reward points" and "bonus" are not in training.
- "is the black friday deal still on for my order" (4 errors, predicted billing): "black friday" and "deal" are unseen.
- "the box for N came crushed and the item is broken" (4 errors, predicted product): "crushed" is unseen.
- "will the air fryer fit under a standard kitchen cabinet" (2 errors, predicted technical): "air fryer" and "fit" are unseen.
- "unable to sign in since yesterday, it says invalid credentials" (8 errors, predicted promotions): "sign in", "invalid" and "credentials" are unseen, and "says" overlaps with a promotions training sentence.

The main cause is vocabulary the training data does not cover, not the method. A character model can match "logged" to "log" because they share fragments, but it cannot learn "reward points" means promotions unless training contains that idea.

## Explanation output: corrected findings

The explain script was run on two of these errors.

- Black friday ticket, predicted billing (confidence 0.53). The strongest signal is "for", which appears in billing training templates such as "refund for order N" and "invoice for order N". The earlier guess that "still" caused this error was wrong. "still" does not appear in the top features.
- Box ticket, predicted product (confidence 0.21). The top signal is fragments of "came" ("cam", "ame"), which overlap with "camera" in product training ("is this camera waterproof"). The confidence is barely above the 0.167 chance level, so the model is close to guessing.

With character n-grams, the explain script can repeat the same word several times in its top-5 list, and its "matched features" count now counts fragments, not words. Compare runs with care, or update the script to sum contributions by word.

## Next step

Both causes sit in the training templates. For the next run:

- Add billing training phrasings that do not rely on "for order N" as the only way to refer to an order.
- Add shipping training phrasings that describe damage without the word "box".
- Add promotions and shipping phrasings on the same themes as the failing test sentences, but with different wording. Do not copy the test sentences.
- Keep the held-out test phrasings unchanged, so the score still measures generalisation.

Re-run training and compare the per-category numbers with Experiment 2 (0.783). Only a clear, consistent improvement across categories should count as real, given the small test set.
