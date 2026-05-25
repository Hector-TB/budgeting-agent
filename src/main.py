import os
import json
import sys
import pandas as pd
from typing import List

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.API_config import client, SONNET_MODEL, DEFAULT_MAX_TOKENS
from config.helpers import get_latest_csv
from tools import Tools
from tool_definitions import TOOL_DEFINITIONS
from categoriser import get_categories

SYSTEM_PROMPT = """You are a helpful personal finance assistant with access to the user's Chase bank transaction history.
You have tools to query transactions, search for specific merchants, and analyse spending patterns.
Always format monetary amounts with a dollar sign and two decimal places.
When answering date-relative questions, use get_current_day first to determine today's date."""

class Agent(Tools):
    def __init__(self, transactions_df):
        super().__init__(transactions_df)
        self.conversation_history = []

    def invokeModelWithTools(
            self,
            prompt: str,
            tool_definitions: List[dict] = TOOL_DEFINITIONS,
            model: str = SONNET_MODEL):

        tool_dispatch = {
            "get_current_time": self.get_current_time,
            "get_current_day": self.get_current_day,
            "get_transactions": self.get_transactions,
            "get_spending_summary": self.get_spending_summary,
            "search_transaction": self.search_transaction,
        }

        self.conversation_history.append({"role": "user", "content": prompt})

        for _ in range(10):
            printed_header = False

            with client.messages.stream(
                model=model,
                max_tokens=DEFAULT_MAX_TOKENS,
                system=SYSTEM_PROMPT,
                tools=tool_definitions,
                messages=self.conversation_history,
            ) as stream:
                for text in stream.text_stream:
                    if not printed_header:
                        print("\n🤖 Assistant: ", end="", flush=True)
                        printed_header = True
                    print(text, end="", flush=True)
                response = stream.get_final_message()

            if printed_header:
                print()

            self.conversation_history.append({"role": "assistant", "content": response.content})

            if response.stop_reason == "end_turn":
                break

            tool_use_blocks = [b for b in response.content if b.type == "tool_use"]
            tool_results = []
            for tool_block in tool_use_blocks:
                print(f"> 🔧 Calling tool: {tool_block.name}")
                if tool_block.name in tool_dispatch:
                    result = tool_dispatch[tool_block.name](**tool_block.input)
                else:
                    result = f"Unknown tool: {tool_block.name}"

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tool_block.id,
                    "content": result if isinstance(result, str) else json.dumps(result, default=str),
                })

            self.conversation_history.append({"role": "user", "content": tool_results})


def main():
    csv_path = get_latest_csv()
    print(f"📂 Loaded: {os.path.basename(csv_path)}\n")
    df = pd.read_csv(csv_path, parse_dates=['Posting Date'], index_col=False)
    df = get_categories(df)
    agent = Agent(df)

    print("💰 Budgeting Assistant ready. Type 'quit' to exit.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ('quit', 'exit', 'q'):
            print("Goodbye!")
            break

        agent.invokeModelWithTools(user_input)
        print()


if __name__ == "__main__":
    main()
