import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(override=True)

from crewai import LLM

from gtm_planner.main import GtmFlow

PLAN = Path("output/gtm_plan.md")
llm = LLM(
    model="gemini/gemini-3.5-flash",
    api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0.3,
)


def main():
    print("GTM Chatbot. Ask about the plan, 'run <brief>' for a new plan, 'exit' to quit.")
    while True:
        text = input("\nYou: ").strip()
        if text.lower() in ("exit", "quit"):
            break
        if text.lower().startswith("run "):
            GtmFlow().kickoff(inputs={"brief": text[4:]})
            print("Bot: New plan saved in output/gtm_plan.md")
            continue
        if not PLAN.exists():
            print("Bot: No plan yet. Type 'run <brief>' first.")
            continue
        prompt = (
            "Answer only from this GTM plan. If the answer is not in the plan, say so.\n\n"
            f"PLAN:\n{PLAN.read_text()}\n\nQUESTION: {text}"
        )
        print("Bot:", llm.call(prompt))


if __name__ == "__main__":
    main()