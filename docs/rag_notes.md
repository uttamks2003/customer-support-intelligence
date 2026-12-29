# Day 8 RAG notes

Uttam Kumar · Customer Support Intelligence Platform · Synthetic help articles

## Threshold

MIN_SCORE = 0.35 is a starting value, not a tuned one. It rejects unrelated questions (Paris weather scored 0.05) and passes clearly matching ones (0.71 to 0.83). It does not separate "related topic" from "answered by the text": the payment-method question scored 0.42, above the threshold, because it shares the topic "refund" with the refunds article. The threshold therefore cannot be the only protection against unanswered questions. The LLM's "not found" reply is the second check, and it depends on model behaviour.

The value should be tuned on a larger labelled set (about 20 answerable and 20 unanswerable questions) before it is treated as a decision. Five questions are not enough to choose a value.

## Evaluation (5 questions)

| Question | Top source | Score | Found | Expected | Result |
|---|---|---|---|---|---|
| how long do refunds take to reach my bank | refunds | 0.73 | True | True | OK |
| how do I reset my password if the email never arrives | password_reset | 0.71 | True | True | OK |
| how long does express delivery take | shipping_times | 0.83 | True | True | OK |
| can I change my payment method for a refund | refunds | 0.42 | False | False | OK, but only via LLM refusal |
| what is the weather in Paris | shipping_times | 0.05 | False | False | OK, threshold rejected it |

## Finding

The payment-method question scored 0.42, above the threshold, because it shares the topic "refund" with the refunds article. The threshold did not reject it. The LLM refused to answer from the passages, so the correct result depends on the model. A question that is on-topic but unanswered will pass the threshold, and the system relies on the model to say "not found".

## Next step

Options to consider, one at a time:
- Raise the threshold, which would also reject some real answers.
- Ask the LLM to answer only when the passages contain the specific fact asked for, and test the refusal rate.
- Add more articles, so the topic is covered by text that actually answers the question.

## Limitations

Five questions is too few to measure reliability. The articles are synthetic and short. These results show the design works on these examples, not that it is robust.

## Citation margin

Sources are limited to articles within 0.10 of the best match score. Before this change, every article above the 0.35 threshold was cited, so the answer about bank credit times was credited to both refunds and password_reset. The margin is a heuristic chosen from one example and should be tested on the labelled set.

A stronger approach is to label each passage with an ID, ask the model to list the IDs it used, and cite only those. That needs a structured response, which is the next step if the margin proves unreliable.

