"""
AI Support Bot — Core Integration Engine
Connects external REST APIs with Claude (Anthropic) to answer natural language queries.
"""

import anthropic
import requests
import json
from datetime import datetime


# ── API Clients ────────────────────────────────────────────────────────────────

class WeatherAPIClient:
    """Fetches current weather data from Open-Meteo (free, no API key required)."""

    BASE_URL = "https://api.open-meteo.com/v1/forecast"
    GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"

    def get_coordinates(self, city: str) -> dict:
        """Resolve city name to lat/lon."""
        response = requests.get(self.GEO_URL, params={"name": city, "count": 1}, timeout=10)
        response.raise_for_status()
        data = response.json()
        if not data.get("results"):
            raise ValueError(f"City '{city}' not found.")
        result = data["results"][0]
        return {
            "city": result["name"],
            "country": result.get("country", ""),
            "latitude": result["latitude"],
            "longitude": result["longitude"],
        }

    def get_weather(self, city: str) -> dict:
        """Fetch current weather for a city."""
        location = self.get_coordinates(city)
        params = {
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "current": [
                "temperature_2m", "relative_humidity_2m", "wind_speed_10m",
                "weather_code", "apparent_temperature", "precipitation"
            ],
            "timezone": "auto",
        }
        response = requests.get(self.BASE_URL, params=params, timeout=10)
        response.raise_for_status()
        weather = response.json()["current"]
        return {
            "city": location["city"],
            "country": location["country"],
            "temperature_c": weather["temperature_2m"],
            "feels_like_c": weather["apparent_temperature"],
            "humidity_pct": weather["relative_humidity_2m"],
            "wind_speed_kmh": weather["wind_speed_10m"],
            "precipitation_mm": weather["precipitation"],
            "fetched_at": datetime.utcnow().isoformat() + "Z",
        }


# ── Tool Definitions (MCP-style) ───────────────────────────────────────────────

TOOLS = [
    {
        "name": "get_weather",
        "description": (
            "Fetches current weather data for any city worldwide. "
            "Returns temperature, humidity, wind speed, and precipitation."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "The name of the city to fetch weather for.",
                }
            },
            "required": ["city"],
        },
    }
]


# ── Tool Executor ──────────────────────────────────────────────────────────────

class ToolExecutor:
    """Dispatches tool calls from the LLM to the appropriate API client."""

    def __init__(self):
        self.weather_client = WeatherAPIClient()

    def execute(self, tool_name: str, tool_input: dict) -> str:
        if tool_name == "get_weather":
            data = self.weather_client.get_weather(tool_input["city"])
            return json.dumps(data)
        raise ValueError(f"Unknown tool: {tool_name}")


# ── AI Bot ─────────────────────────────────────────────────────────────────────

class AISupportBot:
    """
    Orchestrates multi-turn conversations between the user and Claude,
    with tool-use integration for live external data retrieval.
    """

    SYSTEM_PROMPT = """You are a helpful AI assistant with access to real-time tools.
When users ask about weather, always use the get_weather tool to fetch live data before answering.
Present data clearly and conversationally. Include practical advice when relevant (e.g., what to wear).
Always mention the data was fetched in real time."""

    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.executor = ToolExecutor()
        self.conversation_history = []

    def _run_tool_loop(self, messages: list) -> str:
        """
        Runs the agentic tool-use loop:
        1. Send messages to Claude
        2. If Claude calls a tool → execute it → send result back
        3. Repeat until Claude returns a final text response
        """
        while True:
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                system=self.SYSTEM_PROMPT,
                tools=TOOLS,
                messages=messages,
            )

            # Collect all content blocks
            assistant_content = response.content

            # Check if we need to execute any tools
            tool_uses = [b for b in assistant_content if b.type == "tool_use"]

            if not tool_uses:
                # No tool calls — extract final text response
                texts = [b.text for b in assistant_content if b.type == "text"]
                return " ".join(texts)

            # Append assistant message with tool use blocks
            messages.append({"role": "assistant", "content": assistant_content})

            # Execute all tools and collect results
            tool_results = []
            for tool_use in tool_uses:
                print(f"  [tool] calling '{tool_use.name}' with {tool_use.input}")
                try:
                    result = self.executor.execute(tool_use.name, tool_use.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tool_use.id,
                        "content": result,
                    })
                except Exception as e:
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tool_use.id,
                        "content": f"Error: {str(e)}",
                        "is_error": True,
                    })

            # Send tool results back to Claude
            messages.append({"role": "user", "content": tool_results})

    def chat(self, user_message: str) -> str:
        """Process a user message and return the bot's response."""
        self.conversation_history.append({"role": "user", "content": user_message})
        response = self._run_tool_loop(list(self.conversation_history))
        self.conversation_history.append({"role": "assistant", "content": response})
        return response

    def reset(self):
        """Clear conversation history to start a new session."""
        self.conversation_history = []
