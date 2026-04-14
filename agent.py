"""
Calculator Agent — uses Groq (Llama 3) with a calculator tool to answer math questions.

Usage:
    python agent.py                  # interactive chat
    python agent.py "what is 2+3?"   # single query
"""

import json
import os
import sys

from dotenv import load_dotenv
from groq import Groq

from calculator import CALCULATOR_TOOL, calculate

load_dotenv()

MODEL = "llama-3.3-70b-versatile"

# Groq uses OpenAI format: "parameters" instead of Anthropic's "input_schema"
GROQ_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": CALCULATOR_TOOL["name"],
            "description": CALCULATOR_TOOL["description"],
            "parameters": CALCULATOR_TOOL["input_schema"],
        },
    }
]
SYSTEM_PROMPT = (
    "You are a helpful math assistant. "
    "When the user asks you to compute or evaluate any arithmetic expression, "
    "always use the 'calculate' tool to get an accurate result — never compute it yourself. "
    "After receiving the tool result, explain the answer clearly."
)


def run_agent(user_message: str, client: Groq) -> str:
    """
    Run one turn of the agentic loop.
    Sends the user message to Groq, handles any tool calls, and returns
    the final text response.
    """
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]

    while True:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=GROQ_TOOLS,
            tool_choice="auto",
        )

        message = response.choices[0].message
        # Append assistant turn to history
        messages.append(message)

        tool_calls = message.tool_calls
        if not tool_calls:
            # No tool calls — return the final text
            return message.content or ""

        # Execute each tool call and collect results
        for tool_call in tool_calls:
            args = json.loads(tool_call.function.arguments)
            result = _dispatch_tool(tool_call.function.name, args)
            print(f"  [tool] {tool_call.function.name}({args}) → {result}")
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            })


def _dispatch_tool(name: str, tool_input: dict) -> str:
    """Route a tool call to the correct Python function."""
    if name == "calculate":
        return calculate(tool_input["expression"])
    return f"Error: Unknown tool '{name}'"


def main():
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        print("Error: GROQ_API_KEY environment variable is not set.")
        print("Get a free key at https://console.groq.com")
        print("Then set it in your .env file.")
        sys.exit(1)

    client = Groq(api_key=api_key)

    # Single-query mode: python agent.py "2 + 3"
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        print(f"User: {query}")
        answer = run_agent(query, client)
        print(f"Agent: {answer}")
        return

    # Interactive mode
    print("Calculator Agent  (type 'exit' or Ctrl-C to quit)\n")
    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit", "q"}:
            print("Goodbye!")
            break

        answer = run_agent(user_input, client)
        print(f"Agent: {answer}\n")


if __name__ == "__main__":
    main()
