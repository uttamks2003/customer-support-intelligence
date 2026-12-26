# Day 5 Findings: Ticket EDA & Data Cleaning

## 1. Billing is the top ticket driver

`billing` has the most tickets (3 out of 10), followed by `account` (2) and `shipping` (2), while `product`, `technical`, and `promotions` have 1 each.

## 2. Urgent backlog skew

6 out of 10 tickets are still `open`, and **5 out of 6 open tickets are `high` priority** (every `low` priority ticket is already `closed`).

## 3. Data quality catch

`T009` (`promotions`) arrived with a missing `message` field, which was flagged via `has_message=False` and imputed with `"[no message provided]"` so downstream pipelines don't drop or crash on it.
