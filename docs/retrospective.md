# Retrospective: Customer Support Intelligence Platform

## What it does
Two sentences: a ticket API with validation and persistence, plus three AI components (classifier, LLM triage with fallback, and help-article Q&A) and a dashboard.

## Decisions that mattered
- Held-out split by phrasing, after a first run scored 1.00 because templated sentences leaked between training and test.
- Character n-grams over word n-grams, which raised held-out accuracy from 0.63 to 0.78 by matching word forms such as "logged" and "log".
- Citation margin: cite only articles near the best match, after one answer credited an unrelated article.
- Threshold of 0.35 kept as a starting value, because it cannot separate a related topic from an answer the articles do not contain.

## What failed
- Stop-word removal lowered accuracy from 0.63 to 0.60 and moved errors between categories.
- Explanations initially blamed the wrong word ("still"). The per-word output showed "for" and "came" were the real causes, so the notes were corrected.
- The first LLM call timed out on a cold model, so the fallback path had to be proven, not assumed.

## What production would need
- Real ticket data, with labels reviewed by support staff.
- A labelled evaluation set of about 40 questions for retrieval, to tune the threshold.
- Grounding checks on generated answers, not only the model's own "not found" reply.
- Authentication and rate limiting on the API.
- Monitoring of fallback rates and classifier accuracy over time.
- A deployment target, since Docker was not verified.

## Limitations
Synthetic data throughout. Five retrieval questions and 24 distinct classifier test sentences are too few to draw firm conclusions.
