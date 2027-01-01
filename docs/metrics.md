# RetailFlow · Business requirements

[Source ERD](source-model.md) · [Measured findings](olist-profile.md)

These are proposed reporting rules. Use BRL, dates as supplied and calendar months by purchase date unless specified. Return an undefined rate for an empty denominator. Mark incomplete boundary months and recent cohorts that have had less time to complete delivery.

| Business question | KPI and calculation | Scope and guardrail |
| --- | --- | --- |
| How much merchandise sold each day? | Delivered merchandise value = sum of item price, by purchase day | Delivered orders only. Exclude freight. Report missing item coverage. This is gross merchandise value, not net revenue. |
| Which products sell most? | Rank product IDs by item row count | Delivered items. Break ties by product ID. Do not join raw payments. |
| What is the average order value? | Delivered merchandise value divided by distinct delivered orders with items | Aggregate items by order first. Exclude freight consistently. |
| How often do orders get canceled? | Distinct canceled orders / all distinct orders | Include unavailable orders only in the denominator. Use order status, not a missing delivery date. |
| Which sellers appear on canceled orders? | Per seller, canceled seller-order pairs / all seller-order pairs | Deduplicate seller and order pairs first. No seller attribution for missing items. Association does not establish fault. |
| How often are deliveries late? | Delivered orders arriving after the estimated calendar date / delivered orders with both dates | Compare dates, ignoring time of day. 6,534 / 96,470 in the snapshot. Exclude and flag 8 unusable date pairs. |
| How many buyers returned? | Buyers with at least two distinct delivered orders / buyers with at least one | Use customer_unique_id over the full observation window. 2,801 / 93,358. Purchases outside the window are unknown. |
| How much money was recorded? | Sum payment_value once per payment key, grouped by payment type and order status | Includes all statuses for reconciliation. No assumption about refunds or net receipts. |

## What the source cannot answer

Olist contains purchases but no complete browsing history. A future simulated funnel will divide distinct sessions with a product view followed by a purchase of that product by distinct viewing sessions. Attribute by view date and count a session once. Show this separately from observed Olist metrics.
