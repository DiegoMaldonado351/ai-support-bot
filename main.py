#!/usr/bin/env python3
"""
AI Support Bot — Command Line Interface
Run: python main.py
"""

import os
from bot import AISupportBot


def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY environment variable not set.")
        print("Set it with: export ANTHROPIC_API_KEY=your_key_here")
        return

    print("=" * 55)
    print("  AI Support Bot  |  Powered by Claude + Open-Meteo")
    print("=" * 55)
    print("  Ask me about weather in any city worldwide.")
    print("  Type 'reset' to clear history, 'quit' to exit.")
    print("=" * 55)

    bot = AISupportBot(api_key=api_key)

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() == "quit":
            print("Goodbye!")
            break
        if user_input.lower() == "reset":
            bot.reset()
            print("Conversation history cleared.")
            continue

        print("Bot: ", end="", flush=True)
        response = bot.chat(user_input)
        print(response)


if __name__ == "__main__":
    main()
