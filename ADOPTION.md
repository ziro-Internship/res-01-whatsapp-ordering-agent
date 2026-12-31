# Client Adoption Kit — Day 17

## 1. Purpose

Configure the restaurant ordering agent for different businesses using client configuration.

## 2. Client Configuration

Edit `config/client.yaml` to update:

- Client name
- Business type
- City
- Language
- Timezone
- Contact hours
- Currency
- Delivery PIN codes
- Payment settings
- Approval requirements

## 3. Restaurant Data

Prepare restaurant menu and business information using `DATA_SCHEMA.md`.

## 4. Environment Setup

Configure the required model and API credentials in `.env`.

Never commit `.env` or share API keys.

## 5. Run with Docker

Build and start the application:

```powershell
docker compose up --build -d
```

Open http://127.0.0.1:8000/

## 6. Client Swap Test

### Client 1: Tasty Bites
- Business type: Restaurant
- City: Hyderabad
- Currency: INR

### Client 2: Demo Cafe
- Business type: Restaurant
- City: Bengaluru
- Currency: INR

Steps:
1. Back up the original client configuration.
2. Change the configuration to Demo Cafe.
3. Update the demo delivery PIN codes.
4. Test the second client configuration.
5. Test delivery and demo payment tools.
6. Restore the Tasty Bites configuration.

## 7. Safety Notes

- Demo PIN codes are not verified delivery areas.
- Payment links are simulated; no real payments are processed.
- Customer messages requiring approval must remain behind human approval.
- Each real business must verify its own information before launch.