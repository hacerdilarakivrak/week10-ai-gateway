import csv
from statistics import mean

from gateway_app import (
    classify_sentiment,
    explain_bug,
    RESULTS,
)

# 10 easy tasks with expected answers
EASY_INPUTS = [
    ("I absolutely love this product!", "positive"),
    ("This is the worst service I have ever received.", "negative"),
    ("The package arrived on Tuesday.", "neutral"),
    ("Amazing quality and excellent customer support.", "positive"),
    ("I am very disappointed with my purchase.", "negative"),
    ("The product is available in three colors.", "neutral"),
    ("This application makes my life much easier.", "positive"),
    ("The software keeps crashing and losing my work.", "negative"),
    ("The meeting starts at nine o'clock.", "neutral"),
    ("I would definitely recommend this product.", "positive"),
]

# 10 hard tasks with different Python bugs
HARD_INPUTS = [
    "def avg(xs): return sum(xs) / len(xs)  # crashes on []",

    "numbers = [1, 2, 3]\nprint(numbers[3])",

    "user = {'name': 'Alice'}\nprint(user['age'])",

    "def add(a, b):\n    return a + b\nprint(add(5, '3'))",

    "def factorial(n):\n    return n * factorial(n - 1)",

    "i = 0\nwhile i < 5:\n    print(i)",

    "def append_item(item, items=[]):\n    items.append(item)\n    return items",

    "numbers = [1, 2, 3, 4]\nfor n in numbers:\n    numbers.remove(n)",

    "def divide(a, b):\n    return a / b\nprint(divide(10, 0))",

    "def get_name(user):\n    return user.upper()\nprint(get_name(None))",
]


def run_benchmark():
    RESULTS.clear()

    # Run easy tasks
    print("\n========== EASY TASKS ==========")

    for i, (review, expected) in enumerate(EASY_INPUTS, 1):
        print(f"\nEasy test {i}/10")

        try:
            output = classify_sentiment(review)

            # Normalize the response before checking accuracy
            correct = output.strip().lower().rstrip(".!?") == expected

            RESULTS[-1].update({
                "test_id": f"easy_{i}",
                "input": review,
                "output": output,
                "expected": expected,
                "quality": "correct" if correct else "incorrect",
                "status": "success",
            })

            print(f"Output: {output}")
            print(f"Expected: {expected}")
            print(f"Correct: {correct}")

        except Exception as exc:
            record_failure("easy", i, review, exc)

    # Run hard tasks
    print("\n========== HARD TASKS ==========")

    for i, code in enumerate(HARD_INPUTS, 1):
        print(f"\nHard test {i}/10")

        try:
            output = explain_bug(code)

            RESULTS[-1].update({
                "test_id": f"hard_{i}",
                "input": code,
                "output": output,
                "expected": "Correct bug explanation and fix",
                "quality": "manual review required",
                "status": "success",
            })

            print(output)

        except Exception as exc:
            record_failure("hard", i, code, exc)

    save_results()
    print_summary()


def record_failure(task, index, task_input, exc):
    print(f"Test failed: {type(exc).__name__}")

    RESULTS.append({
        "test_id": f"{task}_{index}",
        "task": task,
        "input": task_input,
        "status": "failed",
        "quality": "not evaluated",
        "output": type(exc).__name__,
    })


def save_results():
    fields = [
        "test_id",
        "task",
        "requested_model",
        "actual_model",
        "fallback_used",
        "latency_seconds",
        "input_tokens",
        "output_tokens",
        "estimated_cost_usd",
        "input",
        "output",
        "expected",
        "quality",
        "status",
    ]

    with open(
        "results.csv", "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(RESULTS)

    print("\nResults saved to results.csv")


def print_summary():
    print("\n========== BENCHMARK SUMMARY ==========")

    for task in ["easy", "hard"]:
        attempted = [
            r for r in RESULTS
            if r["task"] == task
        ]

        successful = [
            r for r in attempted
            if r["status"] == "success"
        ]

        print(f"\nTask: {task}")
        print(f"Total requests: {len(attempted)}")
        print(f"Successful requests: {len(successful)}")
        print(f"Failed requests: {len(attempted) - len(successful)}")

        if not successful:
            continue

        avg_latency = mean(
            r["latency_seconds"] for r in successful
        )

        costs = [
            r["estimated_cost_usd"]
            for r in successful
            if r["estimated_cost_usd"] is not None
        ]

        print(f"Average latency: {avg_latency:.4f} seconds")

        if costs:
            print(f"Known cost requests: {len(costs)}")
            print(f"Average estimated cost: ${mean(costs):.8f}")
            print(f"Total known estimated cost: ${sum(costs):.8f}")
        else:
            print("Estimated cost: Unknown")

        fallback_count = sum(
            r["fallback_used"] for r in successful
        )

        print(f"Fallback count: {fallback_count}")

        if task == "easy":
            correct = sum(
                r["quality"] == "correct"
                for r in successful
            )

            accuracy = correct / len(attempted) * 100

            print(f"Correct answers: {correct}/{len(attempted)}")
            print(f"Accuracy: {accuracy:.2f}%")


if __name__ == "__main__":
    run_benchmark()
