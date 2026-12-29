# Day 8 RAG notes

Uttam Kumar · Customer Support Intelligence Platform · Synthetic help articles

## Threshold

MIN_SCORE = 0.35. Chosen so that the three answerable questions score 0.71 to 0.83, and the weather question scores 0.05.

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
