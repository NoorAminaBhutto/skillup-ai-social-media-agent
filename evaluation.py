"""Run the 10-idea evaluation for the SkillUp AI Social Media Agent.

This script uses Groq text generation only. It does not generate images,
create approval-queue rows, publish, or schedule posts.
Run from the project root with: python evaluation.py
"""
import csv
import sys
from pathlib import Path

from main import generate, score, brand

IDEAS = [
    "Why students should learn Python programming",
    "How artificial intelligence can help students study smarter",
    "The importance of learning data science basics",
    "Simple ways beginners can start learning machine learning",
    "Why problem-solving skills matter in technology careers",
    "How small coding projects build programming confidence",
    "The role of technology in modern education",
    "Why students should explore ethical and responsible AI",
    "How learning Excel and data analysis can support career growth",
    "Why continuous learning is important for future technology skills",
]

FIELDS = [
    "idea", "linkedin_present", "x_under_280", "instagram_present",
    "banned_words_absent", "call_to_action_present", "pass", "failed_checks",
]


def main():
    output = Path(__file__).resolve().parent / "outputs"
    output.mkdir(parents=True, exist_ok=True)
    report = output / "evaluation_results.csv"
    b = brand()
    rows = []
    passed = 0

    print("SKILLUP 10-IDEA EVALUATION — drafts only; nothing is published or scheduled\n")
    for index, idea in enumerate(IDEAS, start=1):
        print(f"[{index}/10] Testing: {idea}")
        try:
            drafts = generate(idea)
            checks = score(drafts, b)
            failed = [name for name, value in checks.items() if name != "banned_words_found" and not value]
            is_pass = len(failed) == 0
            passed += int(is_pass)
            row = {
                "idea": idea,
                "linkedin_present": checks["linkedin_present"],
                "x_under_280": checks["x_under_280"],
                "instagram_present": checks["instagram_present"],
                "banned_words_absent": checks["banned_words_absent"],
                "call_to_action_present": checks["call_to_action_present"],
                "pass": is_pass,
                "failed_checks": "; ".join(failed),
            }
            print("   PASS" if is_pass else f"   FAIL: {', '.join(failed)}")
        except Exception as exc:
            row = {
                "idea": idea,
                "linkedin_present": False,
                "x_under_280": False,
                "instagram_present": False,
                "banned_words_absent": False,
                "call_to_action_present": False,
                "pass": False,
                "failed_checks": f"generation_error: {exc}",
            }
            print(f"   ERROR: {exc}")
        rows.append(row)

    with report.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    rate = passed / len(IDEAS) * 100
    print("\nEVALUATION SUMMARY")
    print(f"Ideas tested: {len(IDEAS)}")
    print(f"Passed: {passed}")
    print(f"Failed: {len(IDEAS) - passed}")
    print(f"Pass rate: {rate:.1f}%")
    print(f"Detailed report: {report}")
    print("Note: This evaluates the generated drafts against the coded checklist only; review content quality manually too.")


if __name__ == "__main__":
    main()
