# WhatsApp Ordering Agent – Data Schema (Day 3)

## 1. Introduction

This document defines the data structure for our WhatsApp Ordering Agent.

All sample data in this document is synthetic (fictional). No real customer information or personal data is used.

The database helps manage restaurants, customers, food menus, stock availability, delivery zones, orders, kitchen preparation, and payments.

## 2. Tables and Fields

### Table 1: restaurants

Stores restaurant information.

| Field | Type | Example | Notes |
|---|---|---|---|
| restaurant_id | TEXT | R001 | Primary Key |
| restaurant_name | VARCHAR(100) | Tasty Bites | Fictional name |
| city | VARCHAR(50) | Hyderabad | City |
| address | VARCHAR(200) | Madhapur, Hyderabad | Fictional address |

Sample row:

| restaurant_id | restaurant_name | city | address |
|---|---|---|---|
| R001 | Tasty Bites | Hyderabad | Madhapur, Hyderabad |

### Table 2: customers

Stores fictional customer details.

| Field | Type | Example | Notes |
|---|---|---|---|
| customer_id | TEXT | C001 | Primary Key |
| customer_name | VARCHAR(100) | Rahul Kumar | Fictional name |
| phone | VARCHAR(20) | 9000000001 | Synthetic number |
| city | VARCHAR(50) | Hyderabad | City |

Sample row:

| customer_id | customer_name | phone | city |
|---|---|---|---|
| C001 | Rahul Kumar | 9000000001 | Hyderabad |
| C002 | Priya Sharma | 9000000002 | Hyderabad |

### Table 3: menu

Stores restaurant food items and prices.

| Field | Type | Example | Notes |
|---|---|---|---|
| item_id | TEXT | M001 | Primary Key |
| restaurant_id | TEXT | R001 | Foreign Key |
| item_name | VARCHAR(100) | Chicken Biryani | Food name |
| category | VARCHAR(50) | Biryani | Food category |
| price | DECIMAL(10,2) | 160.00 | Price in INR |
| is_active | BOOLEAN | TRUE | Menu availability |

Sample rows:

| item_id | restaurant_id | item_name | category | price | is_active |
|---|---|---|---|---:|---|
| M001 | R001 | Chicken Biryani | Biryani | 160.00 | TRUE |
| M002 | R001 | Veg Biryani | Biryani | 120.00 | TRUE |
| M003 | R001 | Paneer Fried Rice | Rice | 140.00 | TRUE |

### Table 4: stock_today

Tracks daily food availability.

| Field | Type | Example | Notes |
|---|---|---|---|
| stock_id | TEXT | S001 | Primary Key |
| item_id | TEXT | M001 | Foreign Key |
| stock_date | DATE | 2026-12-16 | Stock date |
| stock_count | INTEGER | 20 | Available quantity |
| is_available | BOOLEAN | TRUE | Sold-out status |

Sample rows:

| stock_id | item_id | stock_date | stock_count | is_available |
|---|---|---|---:|---|
| S001 | M001 | 2026-12-16 | 20 | TRUE |
| S002 | M002 | 2026-12-16 | 15 | TRUE |
| S003 | M003 | 2026-12-16 | 0 | FALSE |

### Table 5: delivery_zones

Stores delivery coverage and charges.

| Field | Type | Example | Notes |
|---|---|---|---|
| zone_id | TEXT | D001 | Primary Key |
| restaurant_id | TEXT | R001 | Foreign Key |
| pincode | VARCHAR(10) | 500081 | Delivery pincode |
| delivery_fee | DECIMAL(10,2) | 30.00 | Fee in INR |
| min_order_value | DECIMAL(10,2) | 100.00 | Minimum order |
| is_active | BOOLEAN | TRUE | Zone status |

Sample rows:

| zone_id | restaurant_id | pincode | delivery_fee | min_order_value | is_active |
|---|---|---|---:|---:|---|
| D001 | R001 | 500081 | 30.00 | 100.00 | TRUE |
| D002 | R001 | 500082 | 40.00 | 150.00 | TRUE |

### Table 6: orders

Stores customer order information.

| Field | Type | Example | Notes |
|---|---|---|---|
| order_id | TEXT | O001 | Primary Key |
| customer_id | TEXT | C001 | Foreign Key |
| restaurant_id | TEXT | R001 | Foreign Key |
| zone_id | TEXT | D001 | Foreign Key |
| order_date | TIMESTAMP | 2026-12-16 12:30:00 | Order time |
| subtotal | DECIMAL(10,2) | 320.00 | Item total |
| delivery_fee | DECIMAL(10,2) | 30.00 | Delivery charge |
| total_amount | DECIMAL(10,2) | 350.00 | Final amount |
| order_status | VARCHAR(30) | confirmed | Order status |

Sample row:

| order_id | customer_id | restaurant_id | zone_id | subtotal | delivery_fee | total_amount | order_status |
|---|---|---|---|---:|---:|---:|---|
| O001 | C001 | R001 | D001 | 320.00 | 30.00 | 350.00 | confirmed |

### Table 7: order_items

Stores individual food items in each order.

| Field | Type | Example | Notes |
|---|---|---|---|
| order_item_id | TEXT | OI001 | Primary Key |
| order_id | TEXT | O001 | Foreign Key |
| item_id | TEXT | M001 | Foreign Key |
| quantity | INTEGER | 2 | Number of items |
| unit_price | DECIMAL(10,2) | 160.00 | Price per item |
| line_total | DECIMAL(10,2) | 320.00 | Quantity × price |

Sample row:

| order_item_id | order_id | item_id | quantity | unit_price | line_total |
|---|---|---|---:|---:|---:|
| OI001 | O001 | M001 | 2 | 160.00 | 320.00 |

### Table 8: kot (Kitchen Order Ticket)

Tracks kitchen preparation and order progress.

| Field | Type | Example | Notes |
|---|---|---|---|
| kot_id | TEXT | K001 | Primary Key |
| order_id | TEXT | O001 | Foreign Key |
| kot_status | VARCHAR(30) | preparing | Kitchen status |
| special_instructions | VARCHAR(255) | Less spicy | Customer request |
| created_at | TIMESTAMP | 2026-12-16 12:35:00 | Creation time |

Sample row:

| kot_id | order_id | kot_status | special_instructions |
|---|---|---|---|
| K001 | O001 | preparing | Less spicy |

### Table 9: payments

Tracks order payment details.

| Field | Type | Example | Notes |
|---|---|---|---|
| payment_id | TEXT | P001 | Primary Key |
| order_id | TEXT | O001 | Foreign Key |
| payment_method | VARCHAR(30) | UPI | Payment method |
| amount | DECIMAL(10,2) | 350.00 | Amount in INR |
| payment_status | VARCHAR(30) | paid | Payment status |
| transaction_reference | VARCHAR(100) | TXN001 | Fictional reference |

Sample row:

| payment_id | order_id | payment_method | amount | payment_status | transaction_reference |
|---|---|---|---:|---|---|
| P001 | O001 | UPI | 350.00 | paid | TXN001 |

## 3. How Tables Connect

The tables are connected using Primary Keys (PK) and Foreign Keys (FK).

1. restaurants.restaurant_id → menu.restaurant_id
2. restaurants.restaurant_id → delivery_zones.restaurant_id
3. customers.customer_id → orders.customer_id
4. restaurants.restaurant_id → orders.restaurant_id
5. delivery_zones.zone_id → orders.zone_id
6. menu.item_id → stock_today.item_id
7. orders.order_id → order_items.order_id
8. menu.item_id → order_items.item_id
9. orders.order_id → kot.order_id
10. orders.order_id → payments.order_id

## 4. Sample Ordering Workflow

Example customer message:

"I want two chicken biryanis."

1. The agent identifies Chicken Biryani and quantity 2.
2. The system checks the menu price.
3. The system checks today's stock availability.
4. The system checks the customer's delivery pincode.
5. An order record is created.
6. The order items are stored in order_items.
7. A Kitchen Order Ticket is created for food preparation.
8. Payment status is recorded in the payments table.

For the sample order:

- Food item: Chicken Biryani
- Quantity: 2
- Unit price: ₹160
- Subtotal: ₹320
- Delivery fee: ₹30
- Total: ₹350

## 5. Synthetic Data and Privacy

- All customer names are fictional.
- All phone numbers are synthetic examples.
- All restaurant details are fictional.
- All transaction references are sample values.
- No real API keys, payment credentials, or personal customer records are included.

This schema is a proposed data design for the WhatsApp Ordering Agent. It does not claim that these tables have already been implemented in a database.