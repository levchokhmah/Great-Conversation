"""
Quick test script to verify the debate logic and AI integration works.
This tests the core debate loop without Streamlit.

Usage:
    python test_debate.py                           # Test Cloud AI (Gemini)
    python test_debate.py --local                    # Test Local AI (Ollama, default model)
    python test_debate.py --local                    # Test Local AI (Ollama, default model)
    python test_debate.py --local --model lev-gemma:latest  # Test specific local model
    python test_debate.py --rounds 5                # Test with 5 rounds
"""
import argparse
import os
from personas import PERSONAS
from ai_backends import CloudAI, LocalAI
from debate_memory import save_debate, build_history_context

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
NEWS_FILE = os.path.join(SCRIPT_DIR, "intelligence_dossiers", "today_news.txt")



def run_test(ai, rounds: int = 3, use_local_prompt: bool = False):
    char1_name = "Napoleon Bonaparte"
    char2_name = "Marcus Aurelius"
    topic = "The impact of Artificial Intelligence on humanity"

    char1_data = PERSONAS[char1_name]
    char2_data = PERSONAS[char2_name]

    speakers = [
        (char1_name, char1_data),
        (char2_name, char2_data),
    ]

    last_response = ""
    total_rounds = rounds
    word_limit = "under 100 words" if use_local_prompt else "under 150 words"
    transcript_rounds = []

    print("=" * 60)
    print(f"TEST: Historical Debate Simulator ({ai.name})")
    print(f"Topic: {topic}")
    print(f"Debaters: {char1_name} vs {char2_name}")
    print(f"Prompt type: {'LOCAL (enhanced)' if use_local_prompt else 'CLOUD (standard)'}")

    # Load today's news
    news_block = ""
    if os.path.exists(NEWS_FILE):
        with open(NEWS_FILE, "r", encoding="utf-8") as f:
            news_text = f.read().strip()
        if news_text:
            news_block = (
                f"\n\nINTELLIGENCE BRIEFING (current world news — use this to "
                f"strengthen your arguments, reference modern events through "
                f"your historical perspective):\n{news_text}\n"
            )
            print(f"📰 News loaded ({len(news_text.splitlines())} lines)")
        else:
            print("📰 No news (file empty)")
    else:
        print("📰 No news file found")

    # --- Selective Librarian: load relevant past debates ---
    history_block = build_history_context(char1_name, char2_name, topic)
    if history_block:
        print("📚 Historical context loaded — past debates injected.")

    print("=" * 60)

    for round_num in range(1, total_rounds + 1):
        current_name, current_data = speakers[(round_num - 1) % 2]
        opponent_name, _ = speakers[round_num % 2]

        # Choose the right prompt
        persona_prompt = current_data.get("local_prompt", current_data["prompt"]) if use_local_prompt else current_data["prompt"]

        if round_num == 1:
            label = f"Round {round_num}: {current_name}'s Opening (Thesis)"
        elif round_num == total_rounds:
            label = f"Round {round_num}: {current_name}'s Closing Statement"
        else:
            label = f"Round {round_num}: {current_name} Responds"

        print(f"\n--- {label} ---")

        if round_num == 1:
            prompt = (
                f"{persona_prompt}\n\n"
                f"TOPIC: {topic}\n"
                f"OPPONENT: {opponent_name}\n"
                f"{news_block}"
                f"{history_block}"
                f"You are starting the debate. Make a clear statement of your position "
                f"(The Thesis) on this topic. Address your opponent directly if you wish. "
                f"Keep it concise ({word_limit})."
            )
        elif round_num == total_rounds:
            prompt = (
                f"{persona_prompt}\n\n"
                f"TOPIC: {topic}\n"
                f"OPPONENT: {opponent_name}\n"
                f"The opponent ({opponent_name}) has just argued: '{last_response}'\n"
                f"{news_block}"
                f"{history_block}"
                f"This is the FINAL round. Deliver a powerful closing statement that "
                f"summarizes your position and delivers your strongest argument. "
                f"Keep it concise ({word_limit})."
            )
        else:
            prompt = (
                f"{persona_prompt}\n\n"
                f"TOPIC: {topic}\n"
                f"OPPONENT: {opponent_name}\n"
                f"The opponent ({opponent_name}) has just argued: '{last_response}'\n"
                f"{news_block}"
                f"{history_block}"
                f"Respond with a sharp counter-argument. Challenge their logic and "
                f"strengthen your own position. Keep it concise ({word_limit})."
            )

        try:
            full_response = ""
            for chunk in ai.generate(prompt, stream=True):
                full_response += chunk
                print(chunk, end="", flush=True)
            print()  # newline after response
            last_response = full_response
            transcript_rounds.append({"speaker": current_name, "label": label, "text": full_response})
            print(f"[OK] Round {round_num} complete ({len(full_response)} chars)")
        except Exception as e:
            print(f"[ERROR] Round {round_num} failed: {e}")
            break

    # Save debate transcript
    saved_path = save_debate(char1_name, char2_name, topic, transcript_rounds)
    print(f"\n💾 Debate saved to: {saved_path}")

    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Test the Historical Debate Simulator")
    parser.add_argument("--local", action="store_true", help="Use Local AI (Ollama) instead of Cloud AI")
    parser.add_argument("--model", type=str, default="gemma3:1b", help="Ollama model name (default: gemma3:1b)")
    parser.add_argument("--api-key", type=str, default=None, help="Gemini API key (for cloud mode)")
    parser.add_argument("--rounds", type=int, default=3, help="Number of debate rounds (default: 3)")
    args = parser.parse_args()

    if args.local:
        print("🖥️  Testing with LOCAL AI (Ollama)...")
        ai = LocalAI(model_name=args.model)
        connected, msg = ai.check_connection()
        print(msg)
        if not connected:
            print("Aborting test — Ollama not available.")
            exit(1)
        run_test(ai, rounds=args.rounds, use_local_prompt=True)
    else:
        print("☁️  Testing with CLOUD AI (Gemini)...")
        api_key = args.api_key
        if not api_key:
            import os
            api_key = os.getenv("GEMINI_API_KEY", "")
        if not api_key:
            print("ERROR: No API key. Use --api-key <KEY> or set GEMINI_API_KEY environment variable.")
            exit(1)
        ai = CloudAI(api_key=api_key)
        run_test(ai, rounds=args.rounds, use_local_prompt=False)
