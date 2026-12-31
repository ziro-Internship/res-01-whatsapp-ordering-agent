# RA - Restaurant AI Ordering Agent Design

## 1. Project Overview

RA is an AI-powered restaurant ordering assistant built with Python, FastAPI, LangGraph and LangChain.

Customers can interact with the restaurant through a web chat interface to explore menu items, check availability, calculate order totals and access restaurant information.

The system includes voice interaction, delivery-zone checking, simulated payment links and a human approval workflow for selected actions.

## 2. System Architecture

The following diagram shows the main application flow and its integrations.

```mermaid
flowchart TD
    A([Customer]) --> B[Web Chat Interface]
    B --> C[FastAPI Application]

    C --> D{API Endpoint}

    D -->|POST /chat| E[LangGraph StateGraph]
    D -->|POST /approve| E
    D -->|POST /tts| T[Edge TTS Service]
    T --> B

    E --> F[Agent Node]
    F --> G{Tool call required?}

    G -->|No| H[Return Assistant Response]
    G -->|Yes| I[Approval Node]

    I --> J{Needs human approval?}
    J -->|Yes| K[Save Pending Action]
    K --> L[Wait for Human Decision]
    L -->|Reject| H
    L -->|Approve| M[Tools Node]

    J -->|No| M

    M --> N[Registered Agent Tools]

    N --> O[Menu and Stock Data]
    N --> P[Customer Sample Records]
    N --> Q[Delivery Configuration]
    N --> R[Demo Payment Service]
    N --> S[Restaurant Knowledge Base]

    O --> F
    P --> F
    Q --> F
    R --> F
    S --> F

    F -.-> U[Optional Langfuse Tracing]
    E -.-> V[MemorySaver Checkpointer]

    H --> B
```

**Important:** Currently, `send_message` is the tool that requires human approval. Other registered tools do not currently require approval.

## 3. Conversation State

The LangGraph workflow maintains conversation state.

| State key | Type | Purpose |
|---|---|---|
| `messages` | List | Conversation history and tool interactions |
| `pending_action` | Dictionary or None | Action waiting for human approval |
| `approved` | Boolean | Records approval status |
| `assistant_response` | Dictionary | Structured assistant response and status |

The graph uses `MemorySaver` as an in-memory checkpointer.

## 4. Registered Agent Tools

Eight tools are registered in `app/tools/__init__.py`.

| Tool | Purpose | Approval required? |
|---|---|---|
| `lookup_record` | Searches synthetic customer records | No |
| `search_menu` | Searches restaurant menu items | No |
| `check_item_availability` | Checks menu item stock | No |
| `calculate_order_total` | Calculates order totals | No |
| `check_delivery_zone` | Checks delivery PIN codes | No |
| `create_payment_link` | Creates a simulated payment link | No |
| `send_message` | Demonstrates sending a message | Yes |
| `search_restaurant_knowledge` | Retrieves restaurant FAQ information | No |

## 5. Human Approval Workflow

The `NEEDS_APPROVAL` setting in `app/tools/__init__.py` identifies actions that require human approval.

Currently:

- `send_message` requires human approval.
- When approval is required, the graph saves the action as `pending_action`.
- The workflow pauses before executing the action.
- A human can approve or reject the pending action.
- The tool executes only after approval.

This prevents selected actions from being executed without human confirmation.

## 6. Delivery-Zone Checking

The delivery tool is implemented in `app/tools/delivery_tool.py`.

- Reads delivery settings from `config/client.yaml`.
- Validates the Indian PIN code format.
- Checks whether the PIN code is in the configured serviceable list.
- Returns whether delivery is available.

**Note:** Current PIN codes are demo values. They must be replaced with restaurant-confirmed delivery zones before production use.

## 7. Payment-Link Creation

The payment tool is implemented in `app/tools/payment_tool.py`.

- Reads payment settings from `config/client.yaml`.
- Validates the payment amount.
- Supports INR in demo mode.
- Generates a unique demo payment reference.
- Returns a simulated payment URL and pending status.

**Note:** It does not connect to a real payment gateway or process actual transactions.

## 8. Technology and Data Components

| Component | Implementation |
|---|---|
| Backend API | FastAPI |
| Agent framework | LangGraph and LangChain |
| Graph workflow | LangGraph StateGraph |
| Tool execution | LangGraph ToolNode |
| Conversation checkpointing | MemorySaver |
| Language model | Configured through project LLM settings |
| Restaurant menu | `data/menu.json` |
| Synthetic records | `data/sample.json` |
| Knowledge base | `data/restaurant_knowledge.md` |
| Retrieval | ChromaDB through `app/retriever.py` |
| Voice output | Edge TTS |
| Optional tracing | Langfuse through `app/tracing.py` |
| Client configuration | `config/client.yaml` |

## 9. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Opens the web chat interface |
| GET | `/health` | Checks application health |
| POST | `/chat` | Processes customer messages |
| POST | `/approve` | Approves or rejects pending actions |
| POST | `/tts` | Generates text-to-speech audio |

## 10. Safety and Limitations

1. Never execute an action requiring approval without human approval.
2. Never invent menu items, prices, stock counts or customer records.
3. Never expose private customer information unnecessarily.
4. Never claim that a demo message was actually sent.
5. Check item availability before confirming stock.
6. Never claim that a simulated payment represents a completed real payment.
7. Never promise delivery outside configured serviceable PIN codes.
8. Protect API credentials and never commit `.env` files.

## 11. Future Improvements

1. Send confirmed bills to the kitchen.
2. Add staff approval for orders above INR 2,000.
3. Integrate a real payment gateway.
4. Replace demo delivery PIN codes with restaurant-confirmed delivery zones.
5. Improve production monitoring and deployment.
