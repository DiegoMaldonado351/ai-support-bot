# AI Support Bot

A Python integration that connects a **live REST API** with **Claude (Anthropic)** to answer natural language queries about real-world data.

Built to demonstrate enterprise-grade AI integration patterns: tool-use orchestration, agentic loops, multi-turn conversation management, and clean separation between the LLM layer and external services.

---

## What It Does

Users ask questions in plain English. The bot decides when to call external APIs, fetches live data, and responds with context-aware, conversational answers.

```
You: What's the weather like in Tokyo right now? Should I bring an umbrella?

  [tool] calling 'get_weather' with {'city': 'Tokyo'}

Bot: Right now in Tokyo it's 18°C (feels like 16°C), with 72% humidity and
     light winds at 12 km/h. There's currently no precipitation, but with
     that humidity level I'd recommend keeping an umbrella handy just in case.
     A light jacket would also be a good idea!
```

---

## Architecture

```
User Input
    │
    ▼
AISupportBot          ← Orchestrates conversation history & tool-use loop
    │
    ├── Anthropic API (Claude)   ← Decides when/how to call tools
    │
    └── ToolExecutor             ← Dispatches tool calls to API clients
            │
            └── WeatherAPIClient ← Fetches live data from Open-Meteo (free, no key)
```

### Key Patterns

| Pattern | Implementation |
|---|---|
| **Agentic tool-use loop** | Claude calls tools → results sent back → final response generated |
| **MCP-style tool definitions** | JSON schema-defined tools registered with the LLM |
| **Multi-turn conversation** | Full history maintained across turns for context |
| **Service separation** | API clients, tool executor, and bot logic are fully decoupled |
| **Error handling** | Tool errors are returned as structured results, not crashes |

---

## Setup

**1. Clone the repo**
```bash
git clone https://github.com/your-username/ai-support-bot
cd ai-support-bot
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Set your Anthropic API key**
```bash
export ANTHROPIC_API_KEY=your_api_key_here
```
Get your key at [console.anthropic.com](https://console.anthropic.com)

**4. Run the bot**
```bash
python main.py
```

---

## Project Structure

```
ai-support-bot/
├── bot.py            # Core integration engine (API clients, tool executor, bot logic)
├── main.py           # CLI entry point
├── requirements.txt  # Dependencies
└── README.md
```

---

## Extending the Bot

Adding a new data source takes 3 steps:

1. **Add an API client** class in `bot.py`
2. **Register the tool** in the `TOOLS` list (JSON schema)
3. **Add a case** in `ToolExecutor.execute()`

The LLM automatically decides when to use new tools based on user queries — no routing logic needed.

---

## Tech Stack

- **Python 3.9+**
- **Anthropic SDK** — Claude claude-sonnet-4-20250514 with tool use
- **Open-Meteo API** — Free, no API key required
- **requests** — HTTP client for REST API calls

---

## Author

**Diego Maldonado** — AI Integration & Systems Specialist  
[linkedin.com/in/diego-m-c](https://linkedin.com/in/diego-m-c) | Ciudad Juárez, MX
