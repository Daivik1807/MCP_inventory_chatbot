"""
Claude API-powered agent for the inventory chatbot.
Uses tool use (manual agentic loop) so Claude decides which inventory
tool to call and returns a natural language answer.
"""

import os
import json
from typing import Dict, Any

import anthropic

from .tool_registry import registry, ToolError

# --------------------------------------------------------------------------- #
# Tool definitions in Claude API format (mirrors the registry)
# --------------------------------------------------------------------------- #
TOOLS = [
    {
        "name": "list_products",
        "description": "List all products in the inventory with their quantity, price, and supplier.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "show_product",
        "description": "Get details for a single product by its name or SKU code.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name_or_sku": {
                    "type": "string",
                    "description": "The product name (e.g. 'Widget A') or SKU (e.g. 'WID-A').",
                }
            },
            "required": ["name_or_sku"],
        },
    },
    {
        "name": "low_stock",
        "description": "List products whose quantity is at or below the given threshold. Useful for restocking alerts.",
        "input_schema": {
            "type": "object",
            "properties": {
                "threshold": {
                    "type": "integer",
                    "description": "Maximum quantity to consider low stock (default: 10).",
                }
            },
            "required": [],
        },
    },
    {
        "name": "supplier_info",
        "description": "Get contact information for a supplier by name.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "The supplier name, e.g. 'Contoso' or 'Fabrikam'.",
                }
            },
            "required": ["name"],
        },
    },
    {
        "name": "orders_between",
        "description": "List all orders placed between two dates (inclusive).",
        "input_schema": {
            "type": "object",
            "properties": {
                "start": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format.",
                },
                "end": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format.",
                },
            },
            "required": ["start", "end"],
        },
    },
]

SYSTEM_PROMPT = (
    "You are a helpful inventory management assistant. "
    "You have access to tools that query a live inventory database. "
    "Always use the appropriate tool to answer the user's question, "
    "then provide a clear, concise natural language summary of the results. "
    "When listing multiple items, present them in a readable way."
)


def run_claude_agent(text: str, history=None) -> Dict[str, Any]:
    """
    Send `text` to Claude with the inventory tools.
    Handles the tool-use agentic loop and returns a dict compatible with
    the existing chat view response format:
      {ok, answer, tool, args, result}

    `history` is an optional list of ChatMessage model instances representing
    prior turns (up to 49 messages). They are prepended so Claude has context.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise EnvironmentError("ANTHROPIC_API_KEY environment variable is not set.")

    client = anthropic.Anthropic(api_key=api_key)

    # Build message list from prior history then append the current user message
    messages: list[Dict[str, Any]] = []
    if history:
        for msg in history:
            messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": text})

    last_tool = None
    last_args = {}
    last_result = None

    # Agentic loop: keep going until Claude stops requesting tool calls
    while True:
        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        # Collect any tool_use blocks from this response
        tool_use_blocks = [b for b in response.content if b.type == "tool_use"]

        # If Claude is done (no more tool calls), extract and return the final answer
        if response.stop_reason == "end_turn" or not tool_use_blocks:
            final_text = next(
                (b.text for b in response.content if b.type == "text"), ""
            )
            return {
                "ok": True,
                "answer": final_text,
                "tool": last_tool,
                "args": last_args,
                "result": last_result,
            }

        # Append Claude's response (including tool_use blocks) to message history
        messages.append({"role": "assistant", "content": response.content})

        # Execute each tool and collect results
        tool_results = []
        for block in tool_use_blocks:
            tool_name = block.name
            tool_input = block.input  # dict

            last_tool = tool_name
            last_args = tool_input

            try:
                result = registry.call(tool_name, **tool_input)
                last_result = result
                # Serialize result to JSON string for Claude
                content = json.dumps(result, default=str)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": content,
                })
            except ToolError as exc:
                last_result = {"error": str(exc)}
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps({"error": str(exc)}),
                    "is_error": True,
                })

        # Feed tool results back to Claude
        messages.append({"role": "user", "content": tool_results})
