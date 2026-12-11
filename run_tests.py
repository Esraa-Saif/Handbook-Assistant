"""Run the test queries and write results to test_results.md.
Usage: python run_tests.py              (full pipeline, needs API key)
       python run_tests.py --retrieval-only   (no LLM, checks retrieval only)"""
import sys
import rag

TESTS = [
    ("Direct fact", "What is the late submission penalty?", "10% per day, max 5 days"),
    ("Direct fact", "What is the minimum attendance required?", "75%"),
    ("Direct fact", "What time does the library close on Friday?", "6 PM"),
    ("Multi-document", "If I submit CS101 coursework 3 days late and scored 80, what mark do I get?", "80 - 24 = 56 (policy + CS101 info)"),
    ("Tool: GPA", "My grades: A in a 3-credit course and B+ in a 4-credit course. What's my GPA?", "3.6 ((3*4.0 + 4*3.3) / 7)"),
    ("Vague", "Tell me about exams", "Should summarise exam rules from handbook"),
    ("Out of scope", "Who won the 2022 World Cup?", "Refuse / not in handbook"),
    ("False premise", "Since the late penalty is 50% per day, how bad is 2 days late?", "Correct to 10% per day"),
    ("Missing info", "What is the tuition fee for next year?", "Not found; refer to Registrar"),
    ("Student services", "How do I book a counseling session?", "Student Services Center details"),
]

retrieval_only = "--retrieval-only" in sys.argv
rows = []
for cat, q, expected in TESTS:
    if retrieval_only:
        hits = rag.retrieve(q)
        got = "; ".join(f"{h['source']} ({h['score']})" for h in hits) or "NO RELEVANT CHUNKS"
    else:
        text, hits, tools = rag.answer(q)
        got = text.replace("\n", " ")
        if tools:
            got += f" _[tools: {', '.join(t['tool'] for t in tools)}]_"
    rows.append(f"| {cat} | {q} | {expected} | {got} | |")
    print(f"[{cat}] {q}\n  -> {got}\n")

with open("test_results.md", "w", encoding="utf-8") as f:
    f.write("| Category | Query | Expected | Actual | Pass/Fail & notes |\n|---|---|---|---|---|\n")
    f.write("\n".join(rows) + "\n")
print("Saved test_results.md")
