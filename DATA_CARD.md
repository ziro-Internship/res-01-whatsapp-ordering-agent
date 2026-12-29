
# Data Card — Restaurant Ordering Agent (Day 4)

## 1. What

This project uses synthetic data and demo configuration data for a WhatsApp Restaurant Ordering Agent.

The project contains:

- `sample.json`: Synthetic sample records containing IDs, names, cities, amounts, statuses, and creation dates.
- `menu.json`: Demo restaurant menu data for Tasty Bites, including item IDs, names, categories, prices, active status, and stock counts.
- `restaurant_knowledge.md`: Restaurant information and customer FAQs used by the knowledge retrieval system.
- `client.yaml`: Client-specific configuration, including delivery-zone and payment settings.

## 2. How the Data Was Created

- Synthetic sample records were generated using `scripts/generate_data.py`.
- Python Faker library was used with the `en_IN` locale.
- Random seed: `42`.
- Default generation size: 50 rows.
- No LLM was used to generate the sample records.
- Menu and restaurant knowledge data were manually configured as demo project data.
- Delivery-zone and payment settings were manually configured in `config/client.yaml`.

## 3. Data Size

| File | Records |
|---|---:|
| `sample.json` | 50 |
| `menu.json` | 7 menu items |
| `restaurant_knowledge.md` | Restaurant information and FAQs |
| `config/client.yaml` | Client, delivery, and payment configuration |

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

The delivery configuration in `config/client.yaml` contains:

- `enabled`: Enables or disables delivery-zone checking.
- `serviceable_pincodes`: List of configured serviceable PIN codes.

The payment configuration in `config/client.yaml` contains:

- `enabled`: Enables or disables payment-link creation.
- `mode`: Payment mode, currently set to `demo`.
- `currency`: Payment currency, currently INR.

## 5. Is This Real Data?

No. All sample records are synthetic.

The Tasty Bites restaurant, menu items, prices, and stock values are demo configuration data. They are not verified real-world restaurant or inventory records.

The delivery PIN codes are sample values for testing and must be replaced with restaurant-confirmed serviceable PIN codes.

Payment-link creation currently operates in demo mode. It generates simulated payment references and non-functional demo URLs. No real payment gateway is connected, and no real transactions are processed.

No real customer personal information is intentionally used.

## 6. Known Limitations and Gaps

- Sample records are generated for testing and demonstration.
- Menu prices and stock counts are demo values.
- No live restaurant inventory integration is configured.
- No real customer ordering history is included.
- Delivery PIN codes are demo values and require restaurant confirmation.
- Delivery charges are not configured.
- Payment-link creation is demo-only.
- No real payment gateway integration is configured.
- Restaurant opening hours and delivery policies are not fully specified.
- Production deployment would require verified restaurant data and appropriate data protection controls.

## 7. Responsible Data Usage

- Never add real customer names, phone numbers, addresses, or payment information to the sample dataset.
- Use synthetic data for development and testing.
- Verify menu prices and availability before processing real orders.
- Use restaurant-confirmed delivery zones before enabling production delivery.
- Never treat a simulated payment reference as proof of a completed payment.
- Integrate a secure payment gateway before accepting real payments.
