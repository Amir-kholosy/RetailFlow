# Olist source profile

[Olist v2, CC BY-NC-SA 4.0 and method](source-model.md) · [KPI definitions](metrics.md)

Blank means an empty CSV field. Duplicate counts exclude the first occurrence.
All fields are read as text to preserve leading zeros.

| File | Rows | Columns | Tested key | Rows missing key | Duplicate keys | Exact duplicate rows |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| olist_orders_dataset.csv | 99,441 | 8 | order_id | 0 | 0 | 0 |
| olist_customers_dataset.csv | 99,441 | 5 | customer_id | 0 | 0 | 0 |
| olist_products_dataset.csv | 32,951 | 9 | product_id | 0 | 0 | 0 |
| olist_sellers_dataset.csv | 3,095 | 4 | seller_id | 0 | 0 | 0 |
| olist_order_items_dataset.csv | 112,650 | 7 | order_id order_item_id | 0 | 0 | 0 |
| olist_order_payments_dataset.csv | 103,886 | 5 | order_id payment_sequential | 0 | 0 | 0 |
| olist_order_reviews_dataset.csv | 99,224 | 7 | review_id order_id | 0 | 0 | 0 |
| product_category_name_translation.csv | 71 | 2 | product_category_name | 0 | 0 | 0 |
| olist_geolocation_dataset.csv | 1,000,163 | 5 | No declared key | n/a | n/a | 261,831 |

## Fields and blank counts

- **orders** `order_id` (0), `customer_id` (0), `order_status` (0), `order_purchase_timestamp` (0), `order_approved_at` (160), `order_delivered_carrier_date` (1,783), `order_delivered_customer_date` (2,965), `order_estimated_delivery_date` (0)
- **customers** `customer_id` (0), `customer_unique_id` (0), `customer_zip_code_prefix` (0), `customer_city` (0), `customer_state` (0)
- **products** `product_id` (0), `product_category_name` (610), `product_name_lenght` (610), `product_description_lenght` (610), `product_photos_qty` (610), `product_weight_g` (2), `product_length_cm` (2), `product_height_cm` (2), `product_width_cm` (2)
- **sellers** `seller_id` (0), `seller_zip_code_prefix` (0), `seller_city` (0), `seller_state` (0)
- **order_items** `order_id` (0), `order_item_id` (0), `product_id` (0), `seller_id` (0), `shipping_limit_date` (0), `price` (0), `freight_value` (0)
- **order_payments** `order_id` (0), `payment_sequential` (0), `payment_type` (0), `payment_installments` (0), `payment_value` (0)
- **order_reviews** `review_id` (0), `order_id` (0), `review_score` (0), `review_comment_title` (87,656), `review_comment_message` (58,247), `review_creation_date` (0), `review_answer_timestamp` (0)
- **translation** `product_category_name` (0), `product_category_name_english` (0)
- **geolocation** `geolocation_zip_code_prefix` (0), `geolocation_lat` (0), `geolocation_lng` (0), `geolocation_city` (0), `geolocation_state` (0)

## Relationship checks

Counts are child rows. Blank keys are separate from unmatched values. Postal prefixes test coverage only.

| Child field | Parent field | Blank | Unmatched |
| --- | --- | ---: | ---: |
| orders.customer_id | customers.customer_id | 0 | 0 |
| order_items.order_id | orders.order_id | 0 | 0 |
| order_payments.order_id | orders.order_id | 0 | 0 |
| order_reviews.order_id | orders.order_id | 0 | 0 |
| order_items.product_id | products.product_id | 0 | 0 |
| order_items.seller_id | sellers.seller_id | 0 | 0 |
| products.product_category_name | translation.product_category_name | 610 | 13 |
| customers.customer_zip_code_prefix | geolocation.geolocation_zip_code_prefix | 0 | 278 |
| sellers.seller_zip_code_prefix | geolocation.geolocation_zip_code_prefix | 0 | 7 |

## Order coverage

| Child | Orders with no row | Orders with multiple rows | Maximum rows per order |
| --- | ---: | ---: | ---: |
| order_items | 775 | 9,803 | 21 |
| order_payments | 1 | 2,961 | 29 |
| order_reviews | 768 | 547 | 3 |

## Findings

- Purchases span 2016-09-04 through 2018-10-17.
- 99,441 distinct order customer keys map to 96,096 distinct buyer IDs.
- 2,801 of 93,358 buyers with delivered orders had at least two.
- 6,534 of 96,470 dated deliveries were late. 8 delivered orders lack a usable date pair.
- 814 repeated review IDs beyond the first occurrence.
- 19,015 distinct postal prefixes.
- 275 orders have both multiple items and multiple payments.
- Recorded payments across all statuses total BRL 16,008,872.12. Joining payments to every item with a left join would overstate that by BRL 4,461,854.54.
