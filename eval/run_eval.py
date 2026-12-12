import csv
import json
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from eval.evaluator import compare
from main import extract_invoice

CASES_FILE = PROJECT_ROOT / "eval" / "cases.json"
RESULTS_FILE = PROJECT_ROOT / "eval" / "results_v2.json"
ERRORS_FILE = PROJECT_ROOT / "eval" / "errors.csv"

PROMPT_VERSION = "v2"


def main():
    with open(CASES_FILE, encoding="utf-8") as file:
        cases = json.load(file)

    field_correct = {}
    field_total = {}
    results = []
    errors = []

    for case in cases:
        print(f"\nEvaluating {case['id']}...")

        try:
            invoice = extract_invoice(case["input"])

            actual = invoice.model_dump(mode="json")
            expected = case["expected"]

            comparison = compare(expected, actual)

            for field, is_correct in comparison.items():
                field_total[field] = field_total.get(field, 0) + 1
                field_correct[field] = field_correct.get(field, 0) + int(is_correct)

                if not is_correct:
                    errors.append(
                        {
                            "case_id": case["id"],
                            "field": field,
                            "expected": str(expected[field]),
                            "actual": str(actual.get(field)),
                        }
                    )

            results.append(
                {
                    "id": case["id"],
                    "comparison": comparison,
                }
            )

            print(comparison)

        except Exception as error:  # noqa: BLE001
            print(f"ERROR: {error}")

            results.append(
                {
                    "id": case["id"],
                    "comparison": None,
                    "error": str(error),
                }
            )

            for field in case["expected"]:
                field_total[field] = field_total.get(field, 0) + 1
                field_correct[field] = field_correct.get(field, 0)

            errors.append(
                {
                    "case_id": case["id"],
                    "field": "extraction",
                    "expected": "Valid Invoice",
                    "actual": str(error),
                }
            )

        print("Waiting 10 seconds before next invoice...")
        time.sleep(10)

    total_fields = sum(field_total.values())
    correct_fields = sum(field_correct.values())

    overall_accuracy = correct_fields / total_fields * 100 if total_fields else 0

    field_accuracy = {
        field: round(field_correct[field] / field_total[field] * 100, 2)
        for field in field_total
    }

    report = {
        "prompt_version": PROMPT_VERSION,
        "total_cases": len(cases),
        "overall_accuracy": round(overall_accuracy, 2),
        "field_accuracy": field_accuracy,
        "results": results,
    }

    with open(RESULTS_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    with open(ERRORS_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["case_id", "field", "expected", "actual"],
        )
        writer.writeheader()
        writer.writerows(errors)

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Prompt version: {PROMPT_VERSION}")
    print(f"Total cases: {len(cases)}")
    print(f"Overall accuracy: {overall_accuracy:.2f}%")

    print("\nField accuracy:")
    for field, accuracy in field_accuracy.items():
        print(f"{field}: {accuracy:.2f}%")

    print(f"\nResults saved: {RESULTS_FILE}")
    print(f"Errors saved: {ERRORS_FILE}")


if __name__ == "__main__":
    main()
