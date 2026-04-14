# Calculator Agent

An agentic AI application where an LLM (Llama 3.3 via Groq) uses a calculator as a tool to answer math questions. When you ask "what is 2 + 3?", the model decides to invoke the calculator tool, gets the result, and explains it back to you.

## How It Works

```
User: "what is (15 * 4) / 3 + 2 ** 8?"
        │
        ▼
  LLM (Llama 3.3)   ←── decides to use the calculate tool
        │
        ▼
  calculate("(15 * 4) / 3 + 2 ** 8")   ←── safe AST evaluator
        │
        ▼
      "276"
        │
        ▼
  LLM explains the result to the user
```

The key concept is **tool use** — the LLM doesn't compute the answer itself. It recognises the intent, calls the right tool with the right arguments, and uses the result to form a natural language response.

## Project Structure

```
calc-agent/
├── calculator.py   # Safe arithmetic evaluator + tool schema definition
├── agent.py        # Agentic loop: LLM ↔ tool calls ↔ results
├── requirements.txt
├── .env.example    # Template for environment variables
└── .env            # Your actual API key (gitignored)
```

### `calculator.py`
- Implements `calculate(expression)` using Python's `ast` module — **no `eval()`**
- Only allows safe node types (numbers, binary ops, unary ops). Function calls like `__import__("os")` are blocked.
- Defines `CALCULATOR_TOOL` — the JSON schema that tells the LLM what the tool does and what arguments it takes

### `agent.py`
- Implements the **agentic loop**:
  1. Send user message + tool definition to the LLM
  2. If the LLM responds with a tool call → execute it, send result back
  3. Loop until the LLM gives a plain text response
- Uses Groq's API (OpenAI-compatible) with `llama-3.3-70b-versatile`

## Setup

**1. Clone and install dependencies**
```bash
git clone <repo-url>
cd calc-agent
pip install -r requirements.txt
```

**2. Get a free Groq API key**

Sign up at [console.groq.com](https://console.groq.com) → API Keys → Create API Key (no credit card needed)

**3. Add your key to `.env`**
```bash
cp .env.example .env
# Edit .env and set:
# GROQ_API_KEY=gsk_your_key_here
```

## Usage

**Interactive chat**
```bash
python agent.py
```
```
Calculator Agent  (type 'exit' or Ctrl-C to quit)

You: what is 2 + 3?
  [tool] calculate({'expression': '2 + 3'}) → 5
Agent: The result of 2 + 3 is 5.

You: what is (15 * 4) / 3 + 2 ** 8?
  [tool] calculate({'expression': '(15 * 4) / 3 + 2 ** 8'}) → 276
Agent: The result is 276. Here's how: (15×4)=60, 60/3=20, 2⁸=256, 20+256=276.
```

**Single query**
```bash
python agent.py "what is 12 * 12?"
```

## Supported Operations

| Operation      | Symbol | Example        |
|----------------|--------|----------------|
| Addition       | `+`    | `2 + 3`        |
| Subtraction    | `-`    | `10 - 4`       |
| Multiplication | `*`    | `6 * 7`        |
| Division       | `/`    | `10 / 4`       |
| Power          | `**`   | `2 ** 8`       |
| Modulo         | `%`    | `10 % 3`       |
| Floor division | `//`   | `7 // 2`       |
| Parentheses    | `()`   | `(2 + 3) * 4`  |

## Tech Stack

| Component  | Technology                        |
|------------|-----------------------------------|
| LLM        | Llama 3.3 70B (via Groq)          |
| LLM API    | Groq (free tier)                  |
| Tool       | Python `ast` module (safe eval)   |
| Language   | Python 3.x                        |
