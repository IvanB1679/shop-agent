
import json
from pathlib import Path
from collections import defaultdict
from statistics import mean

BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_FILE = BASE_DIR / "eval" / "results.json"


def calculate_metrics():
    with open(RESULTS_FILE, "r", encoding="utf-8") as file:
        results = json.load(file)

    if not results:
        print("Нет результатов для анализа.")
        return

    total = len(results)
    successful = sum(result["success"] for result in results)

    avg_time = mean(result["time_seconds"] for result in results)
    avg_tokens = mean(
        result.get("estimated_output_tokens", 0)
        for result in results
    )

    categories = defaultdict(list)
    cases = defaultdict(list)

    for result in results:
        categories[result["category"]].append(result)
        cases[result["case_id"]].append(result)

    fully_passed = sum(
        all(run["success"] for run in runs)
        for runs in cases.values()
    )

    print("\nОбщая Статистика")
    print(f"Всего запусков: {total}")
    print(f"Успешных запусков: {successful}")
    print(f"Успешность: {successful / total * 100:.1f}%")
    print(f"Среднее время ответа: {avg_time:.2f} сек.")
    print(f"Среднее число оценочных выходных токенов: {avg_tokens:.1f}")
    print(f"Полностью пройденных кейсов: {fully_passed}/{len(cases)}")

    print("\nПо Категориям")

    for category, runs in sorted(categories.items()):
        passed = sum(result["success"] for result in runs)
        rate = passed / len(runs) * 100
        print(
            f"{category}: {passed}/{len(runs)} "
            f"({rate:.1f}%)"
        )



if __name__ == "__main__":
    calculate_metrics()
