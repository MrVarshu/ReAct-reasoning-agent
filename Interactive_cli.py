
import os
from dotenv import load_dotenv
from agent import answer_query

load_dotenv()

def cli():
    print("🧠 ReAct Agent CLI (Groq + DuckDuckGo + OpenWeatherMap)")
    print("Type 'exit' to quit.\n")

    while True:
        q = input("User: ").strip()
        if q.lower() in ("exit", "quit"):
            break
        if not q:
            continue

        try:
            answer, trace = answer_query(q, trace=True)

            print("\n" + "=" * 70)
            print("✅ FINAL ANSWER:")
            print(answer)
            print("-" * 70)
            print("🔍 TRACE:")
            print(trace)
            print("=" * 70 + "\n")

        except Exception as e:
            print(f"❌ Error: {e}\n")

if __name__ == "__main__":
    cli()

