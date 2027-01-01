# RetailFlow · Understanding Olist

[Measured profile](olist-profile.md) · [Business metrics](metrics.md) · [Project](../README.md)

## Start with one order

Imagine an order with three items and two payments of BRL 70 and BRL 30. A row in the orders file represents a purchase. In the items file it represents one item on that purchase. In the payments file it represents one payment against the purchase. This is the **grain** of each file.

| Item | Payment sequence | Amount repeated by a direct join |
| --- | --- | ---: |
| 1 | 1 | 70 |
| 1 | 2 | 30 |
| 2 | 1 | 70 |
| 2 | 2 | 30 |
| 3 | 1 | 70 |
| 3 | 2 | 30 |

The correct payment total is 100. The joined result sums to 300. Even a single payment gets repeated when an order has several items. In Olist v2 a payment-to-item left join takes the total from BRL 16,008,872.12 to BRL 20,470,726.66 across all statuses.

Aggregate each child independently before comparing at order level. This example assumes staging tables named after the files.

```sql
WITH item_totals AS (
    SELECT order_id, SUM(price) AS merchandise, SUM(freight_value) AS freight
    FROM order_items GROUP BY order_id
), payment_totals AS (
    SELECT order_id, SUM(payment_value) AS paid
    FROM order_payments GROUP BY order_id
)
SELECT o.order_id, i.merchandise, i.freight, p.paid
FROM orders o
LEFT JOIN item_totals i ON i.order_id = o.order_id
LEFT JOIN payment_totals p ON p.order_id = o.order_id;
```

Keep missing child totals visible. SUM(DISTINCT payment_value) would discard a legitimate second payment of the same amount.

## Source ERD

A primary key identifies one row. A foreign key points to another table. Here PK means a candidate key verified against the CSV snapshot. The files enforce no database constraints. The dotted postal links are many-to-many lookups, not foreign keys.

```mermaid
erDiagram
    CUSTOMERS ||--|| ORDERS : places
    ORDERS ||--o{ ORDER_ITEMS : contains
    ORDERS ||--o{ ORDER_PAYMENTS : receives
    ORDERS ||--o{ ORDER_REVIEWS : receives
    SELLERS ||--o{ ORDER_ITEMS : fulfills
    PRODUCTS ||--o{ ORDER_ITEMS : appears_in
    TRANSLATION |o--o{ PRODUCTS : translates
    GEOLOCATION }o..o{ CUSTOMERS : shares_prefix
    GEOLOCATION }o..o{ SELLERS : shares_prefix
    CUSTOMERS {
        string customer_id PK
        string customer_unique_id
        string customer_zip_code_prefix
    }
    ORDERS {
        string order_id PK
        string customer_id FK
        string order_status
    }
    ORDER_ITEMS {
        string order_id PK, FK
        int order_item_id PK
        string product_id FK
        string seller_id FK
    }
    ORDER_PAYMENTS {
        string order_id PK, FK
        int payment_sequential PK
        decimal payment_value
    }
    ORDER_REVIEWS {
        string review_id PK
        string order_id PK, FK
        int review_score
    }
    PRODUCTS {
        string product_id PK
        string product_category_name
    }
    TRANSLATION {
        string product_category_name PK
        string product_category_name_english
    }
    SELLERS {
        string seller_id PK
        string seller_zip_code_prefix
    }
    GEOLOCATION {
        string geolocation_zip_code_prefix
        decimal geolocation_lat
        decimal geolocation_lng
    }
```

## Grain and quality decisions

| File | One row represents | Decision for later phases |
| --- | --- | --- |
| Orders | One order and its status timestamps | Keep all statuses. Report the 775 orders without items separately. |
| Customers | A customer record for an order | Join via customer_id. Group by customer_unique_id to recognize returning buyers. |
| Items | One numbered item within one order | Pair order_id with order_item_id. Retain repeated products. |
| Payments | One payment sequence within an order | Pair order_id with payment_sequential. Installments describe a payment. Never multiply the value by that count. Flag the one order without a payment. |
| Reviews | One review and order pairing | review_id alone repeats 814 times. Keep the pair. A missing comment does not invalidate the score. |
| Products | One catalog product | Keep 610 missing categories and 13 unmatched categories in separate quality buckets. Retain the Portuguese label where available. |
| Sellers | One seller | Join through items. An order can involve multiple sellers. |
| Translation | One Portuguese category mapped to English | Left join on product_category_name to preserve products. |
| Geolocation | A coordinate observation for a prefix | No verified primary key. Retain raw data. Deduplicate identical observations and derive one lookup row per prefix before joining. Flag 278 customer and 7 seller rows without matches. |

## Reproduce the analysis

Source: [Olist, Brazilian E-Commerce Public Dataset, version 2](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce/versions/2). Kaggle lists [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). This educational analysis publishes aggregate results under the same terms. The raw CSVs are excluded.

Extract all nine files directly into `data/raw/olist/`. From the project root in Windows PowerShell, run these commands. Skip the first command if you already have a virtual environment here.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-profile.txt
.\.venv\Scripts\python.exe scripts/profile_olist.py
```

The script prints a report without rewriting any source files. Compare the results to the [reference profile](olist-profile.md). Different counts can indicate a different snapshot. Use a CSV reader because reviews may contain embedded line breaks.

This is a static extract. A purchase timestamp cannot reveal later changes to an old order. For a future batch demo, compare snapshots by key and changed values. Simulated events must remain identifiable separately.
