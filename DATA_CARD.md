# Data Card — Restaurant Ordering Agent (Day 4)

## 1. What

This project uses synthetic data for a WhatsApp Restaurant Ordering Agent.

The project contains:

- `sample.json`: Synthetic sample records containing IDs, names, cities, amounts, statuses, and creation dates.
- `menu.json`: Demo restaurant menu data for Tasty Bites, including item IDs, names, categories, prices, active status, and stock counts.
- `restaurant_knowledge.md`: Restaurant information and customer FAQs used by the knowledge retrieval system.

## 2. How the Data Was Created

- Synthetic sample records were generated using `scripts/generate_data.py`.
- Python Faker library was used with the `en_IN` locale.
- Random seed: `42`.
- Default generation size: 50 rows.
- No LLM was used to generate the sample records.
- Menu and restaurant knowledge data were manually configured as demo project data.

## 3. Data Size

| File | Records |
|---|---:|
| `sample.json` | 50 |
| `menu.json` | 7 menu items |
| `restaurant_knowledge.md` | Restaurant information and FAQs |

## 4. Data Fields

The sample records contain:

- `id`
- `name`
- `city`
- `amount_inr`
- `status`
- `created_on`

The menu records contain:

- `item_id`
- `item_name`
- `category`
- `price`
- `is_active`
- `stock_count`

## 5. Is This Real Data?

No. All sample records are synthetic.

The Tasty Bites restaurant, menu items, prices, and stock values are demo configuration data. They are not verified real-world restaurant or inventory records.

No real customer personal information is intentionally used.

## 6. Known Limitations and Gaps

- Sample records are generated for testing and demonstration.
- Menu prices and stock counts are demo values.
- No live restaurant inventory integration is configured.
- No real customer ordering history is included.
- Delivery zones, delivery charges, and payment information require additional configuration.
- Restaurant opening hours and delivery policies are not fully specified.
- Production deployment would require verified restaurant data and appropriate data protection controls.

## 7. Responsible Data Usage

- Never add real customer names, phone numbers, addresses, or payment information to the sample dataset.
- Use synthetic data for development and testing.
- Verify menu prices and availability before processing real orders.
