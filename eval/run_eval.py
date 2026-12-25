import json
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from agent.agent import run_agent


CASES_FILE = BASE_DIR / "eval" / "cases.json"
RESULTS_FILE = BASE_DIR / "eval" / "results.json"

RUNS_PER_CASE = 3


def normalize(text):

    return (
        text.lower()
        .replace("ё", "е")
        .replace("–", "-")
        .replace("—", "-")
    )


def check_answer(answer, expected_keywords, expected_any=None):

    normalized_answer = normalize(answer)

    missing = [
        keyword
        for keyword in expected_keywords
        if normalize(keyword) not in normalized_answer
    ]

    if expected_any:
        alternatives_found = any(
            normalize(keyword) in normalized_answer
            for keyword in expected_any
        )

        if not alternatives_found:
            missing.append(
                "Одна из фраз: " + ", ".join(expected_any)
            )

    return {
        "success": len(missing) == 0,
        "missing_keywords": missing
    }


def run_evaluation():
    with open(CASES_FILE, "r", encoding="utf-8") as file:
        cases = json.load(file)

    results = []

    total_runs = len(cases) * RUNS_PER_CASE
    current_run = 0

    print(f"Сценариев: {len(cases)}")
    print(f"Повторов на сценарий: {RUNS_PER_CASE}")
    print(f"Всего запусков: {total_runs}")

    for case in cases:
        for repeat in range(1, RUNS_PER_CASE + 1):
            current_run += 1

            print(
                f"\n[{current_run}/{total_runs}] "
                f"Сценарий {case['id']}, повтор {repeat}"
            )

            # Каждый запуск начинается с чистой истории.
            history = []

            start_time = time.perf_counter()

            try:
                answer = run_agent(
                    case["query"],
                    conversation_history=history
                )

                elapsed = time.perf_counter() - start_time

                check = check_answer(
                    answer,
                    case.get("expected_keywords", []),
                    case.get("expected_any")
                )

                result = {
                    "case_id": case["id"],
                    "category": case["category"],
                    "repeat": repeat,
                    "query": case["query"],
                    "answer": answer,
                    "success": check["success"],
                    "missing_keywords": check["missing_keywords"],
                    "time_seconds": round(elapsed, 2),
                    # Приблизительная оценка токенов ответа.
                    "estimated_output_tokens": max(
                        1, len(answer) // 3
                    )
                }

            except Exception as error:
                elapsed = time.perf_counter() - start_time

                result = {
                    "case_id": case["id"],
                    "category": case["category"],
                    "repeat": repeat,
                    "query": case["query"],
                    "answer": "",
                    "success": False,
                    "error": str(error),
                    "time_seconds": round(elapsed, 2),
                    "estimated_output_tokens": 0
                }

            results.append(result)

            status = "УСПЕХ" if result["success"] else "ОШИБКА"

            print(f"Результат: {status}")
            print(f"Время: {result['time_seconds']} сек.")

    with open(RESULTS_FILE, "w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            ensure_ascii=False,
            indent=4
        )

    successful = sum(
        1 for result in results if result["success"]
    )

    print("Оценка звершена")
    print(f"Успешных запусков: {successful}/{total_runs}")
    print(
        f"Успешность: {successful / total_runs * 100:.1f}%"
    )
    print(f"Результаты сохранены: {RESULTS_FILE}")


if __name__ == "__main__":
    run_evaluation()