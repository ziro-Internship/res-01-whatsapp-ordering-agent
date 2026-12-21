# Agent Design – Day 5

## 1. Graph Architecture

```mermaid
flowchart TD
    A([START]) --> B[Agent Node]
    B --> C{Tool call required?}
    C -->|No| H([END])
    C -->|Yes| D[Approval Node]
    D --> E{Risky tool and not approved?}
    E -->|No| F[Tools Node]
    E -->|Yes| G[Save pending action]
    G --> H
    H -. Human approves and resumes .-> D
    F --> B
```

## 2. State

| Key | Type | What it holds |
|---|---|---|
| messages | List of messages | Conversation history |
| pending_action | Dictionary or None | Risky tool action waiting for human approval |
| approved | Boolean | Records whether a human has approved the action |

## 3. Tools

| Tool | What it does | Needs approval? |
|---|---|---|
| lookup_record | Searches synthetic records in data/sample.json using name or city | No |
| send_message | Demonstrates sending a message to a person | Yes |

## 4. Human Approval Points

The agent checks whether a requested tool is included in NEEDS_APPROVAL.

- lookup_record is a read-only tool, so it can run without approval.
- send_message can affect another person, so it requires human approval.
- If approval is not given, the action must not execute.
- If approval is given, the graph can continue to the tools node.

## 5. What the Agent Must Never Do

1. Never send a message without human approval.
2. Never invent records or pretend that missing data exists.
3. Never expose private customer information unnecessarily.
4. Never execute a risky action without checking approval.
5. Never claim that a demo message was actually sent.

## 6. Current Implementation

The project uses LangGraph StateGraph, an LLM agent node, an approval node, and LangGraph ToolNode.

The lookup_record tool searches synthetic sample data. The send_message tool is currently a demonstration only and is not connected to a real WhatsApp service.

The graph uses MemorySaver as its default in-memory checkpointer.

The approval process saves a pending action and ends the current graph invocation. A human can approve the action using update_state(), after which the graph is invoked again to continue processing.
