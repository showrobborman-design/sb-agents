#!/usr/bin/env python3
"""SB v0.1 — টার্মিনাল MVP। চালাও: python main.py"""
import os

from dotenv import load_dotenv

load_dotenv()

from memory import Memory  # noqa: E402
from brain import Brain  # noqa: E402
from skills import SKILLS  # noqa: E402

BANNER = "🤖 SB v0.1 — প্রাথমিক সংস্করণ\n'quit' লিখলে বের হয়ে যাব।"


def main():
    mem = Memory()
    try:
        brain = Brain()
    except RuntimeError as e:
        print(f"⚠️  {e}")
        print("👉 .env.example দেখে .env ফাইল বানাও, তারপর আবার চালাও।")
        return
    print(BANNER)
    name = mem.get("user_name")
    if name:
        print(f"স্বাগতম, {name}!")
    else:
        print("তোমার নামটা বলো তো — মনে রাখব।")
    while True:
        try:
            text = input("\nতুমি: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nবিদায়!")
            break
        if text.lower() in ("quit", "exit"):
            print("বিদায়!")
            break
        if not text:
            continue
        try:
            print(f"\nSB: {brain.ask(text, mem, SKILLS)}")
        except RuntimeError as e:
            print(f"\n⚠️  {e}")
        except Exception as e:  # noqa: BLE001
            print(f"\n⚠️  অপ্রত্যাশিত এরর: {e}")
    mem.close()


if __name__ == "__main__":
    main()
