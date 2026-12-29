
# Agent Design — WhatsApp Restaurant Ordering Agent

## 1. Graph Architecture

The agent uses LangGraph StateGraph to manage conversations, tool execution, and human approval.

```mermaid
flowchart TD
    A([START]) --> B[Agent Node]
    B --> C{Tool call required?}
    C -->|No| H([END])
    C -->|Yes| D[Approval Node]
    D --> E{Risky tool and not approved?}
    E -->|Yes| G[Save pending action]
    G --> H
    E -->|No| F[Tools Node]
    F --> B
```

## 2. State

| Key | Type | What it holds |
|---|---|---|
| messages | List of messages | Conversation history and tool interactions |
| pending_action | Dictionary or None | Risky tool action waiting for human approval |
| approved | Boolean | Records whether a human has approved the action |
| assistant_response | Dictionary | Structured assistant response, intent, and approval status |

## 3. Registered Agent Tools

The following eight tools are registered in `app/tools/__init__.py`.

| Tool | What it does | Needs approval? |
|---|---|---|
| `lookup_record` | Searches synthetic records in `data/sample.json` | No |
| `search_menu` | Searches restaurant menu items | No |
| `check_item_availability` | Checks whether a menu item is available based on stock | No |
| `calculate_order_total` | Calculates the total price of requested menu items | No |
| `check_delivery_zone` | Checks whether an Indian PIN code is in the configured delivery zones | No |
| `create_payment_link` | Creates a simulated payment reference and demo URL; does not process real payments | No |
| `send_message` | Demonstrates sending a message | Yes |
| `search_restaurant_knowledge` | Retrieves information from restaurant FAQ and knowledge documents | No |

## 4. Human Approval Workflow

The project uses `NEEDS_APPROVAL` in `app/tools/__init__.py` to identify actions that require human approval.

Currently:

- `send_message` requires human approval.
- Other registered tools do not currently require approval.
- When a risky tool is requested without approval, the graph saves it as `pending_action`.
- The graph pauses before executing the risky action.
- A human can approve or reject the pending action.
- The tool executes only after approval.

## 5. Delivery-Zone Checking

The `check_delivery_zone` tool is implemented in `app/tools/delivery_tool.py`.

- Reads delivery settings from `config/client.yaml`.
- Validates Indian PIN code format.
- Checks whether the PIN code is in the configured serviceable list.
- Returns whether delivery is available for that PIN code.
- Current PIN codes are demo values and must be replaced with restaurant-confirmed delivery zones before production use.

## 6. Payment-Link Creation

The `create_payment_link` tool is implemented in `app/tools/payment_tool.py`.

- Reads payment settings from `config/client.yaml`.
- Validates the payment amount.
- Supports INR in demo mode.
- Generates a unique demo payment reference.
- Returns a simulated payment URL and pending status.
- Does not connect to a real payment gateway or process transactions.

A real payment gateway integration is still required for production use.

## 7. What the Agent Must Never Do

1. Never execute a risky action without the required human approval.
2. Never invent menu items, prices, stock counts, or customer records.
3. Never expose private customer information unnecessarily.
4. Never claim that a demo message was actually sent.
5. Never assume an item is available without checking its current stock.
6. Never claim that a simulated payment link represents a completed real payment.
7. Never promise delivery outside confirmed serviceable PIN codes.

## 8. Current Implementation

- Framework: LangGraph and LangChain.
- Graph: LangGraph StateGraph.
- Nodes: Agent, Approval, and Tools.
- Tool execution: LangGraph ToolNode.
- Memory: MemorySaver in-memory checkpointer.
- Language model: Configured through the project's LLM settings.
- Restaurant menu: `data/menu.json`.
- Synthetic records: `data/sample.json`.
- Knowledge base: `data/restaurant_knowledge.md`.
- Retrieval: ChromaDB through `app/retriever.py`.
- Tracing: Optional Langfuse integration through `app/tracing.py`.
- Delivery configuration: `config/client.yaml`.
- Payment configuration: `config/client.yaml`.

## 9. Planned Improvements

The following features are not yet implemented as completed functionality:

1. Sending confirmed bills to the kitchen.
2. Requiring staff approval for orders above ₹2,000.
3. Integrating a real payment gateway.
4. Replacing demo delivery PIN codes with restaurant-confirmed delivery zones.
