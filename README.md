# RES-01 · WhatsApp Ordering Agent

> An AI agent that takes food orders from customers on WhatsApp and helps restaurant staff handle them faster.

Built in the **Ziro.digital 20-Day Agent Internship**.

## Who uses it
Restaurant customers who want to order on WhatsApp, and restaurant staff who currently read and enter these orders by hand. Manual order-taking is slow and easy to get wrong during busy hours. Full detail in PROBLEM.md.

## What it does
- Chats with the customer on WhatsApp to understand what they want to order
- Answers menu questions and builds the order
- Waits for a human "yes" before any risky action, such as sending messages or payments

## How it works
The agent is built with LangGraph. Risky actions go through a human approval step. The full graph diagram will be added in DESIGN.md.

START -> agent -> (tool call?) -> approval -> tools -> agent -> END

## Run it
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # add your model + key (optional: works offline without)
python scripts/generate_data.py --rows 200
python -m app.graph             # chat in the terminal
uvicorn app.api:app --reload    # or run the API on http://localhost:8000

## Tests and evals
pytest -q
python evals/run_evals.py       # writes evals/report.md

## Deploy
docker compose up --build
Live demo: coming soon · Demo video: coming soon

## Status
Day 1: repo set up, agent spec read, Python environment ready. Work in progress.

## Rules
- Never commit `.env`, API keys or real people's data.
- Risky actions (messages, payments) wait for a human "yes".