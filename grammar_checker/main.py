"""
Grammar Checker - Main Entry Point
Detects grammar errors using rule-based (LanguageTool + spaCy) methods.
"""

from checker.grammar_checker import GrammarChecker


def main():
    checker = GrammarChecker()

    sample_texts = [
        "She don't like to go to the store.",
        "He goed to the market yesterday.",
        "Their are many reason why I loves this book.",
        "The childrens are playing in the park.",
        "I has been waiting for you since morning.",
    ]

    print("=" * 60)
    print("         GRAMMAR CHECKER - DEMO")
    print("=" * 60)

    for text in sample_texts:
        print(f"\n📝 Input: {text}")
        results = checker.check(text)
        if results["errors"]:
            print(f"  ❌ Errors found: {len(results['errors'])}")
            for err in results["errors"]:
                print(f"     • [{err['source']}] {err['message']}")
                if err.get("suggestions"):
                    print(f"       💡 Suggestions: {', '.join(err['suggestions'][:3])}")
        else:
            print("  ✅ No errors detected.")

    print("\n" + "=" * 60)
    print("Interactive Mode — type text and press Enter (or 'quit' to exit)")
    print("=" * 60)
    while True:
        user_input = input("\n> ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break
        if not user_input:
            continue
        results = checker.check(user_input)
        if results["errors"]:
            print(f"❌ {len(results['errors'])} error(s) found:")
            for err in results["errors"]:
                print(f"  • [{err['source']}] {err['message']}")
                if err.get("suggestions"):
                    print(f"    💡 {', '.join(err['suggestions'][:3])}")
        else:
            print("✅ No errors detected.")


if __name__ == "__main__":
    main()