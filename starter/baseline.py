import csv
import time
import litellm

from benchmark import EASY_INPUTS
from gateway_app import HARD_MODEL


def run_baseline():
    results = []

    print("\n========== STRONG MODEL BASELINE ==========")

    for i, (review, expected) in enumerate(EASY_INPUTS, 1):

        print(f"\nBaseline test {i}/10")

        prompt = (
            f"Reply with one word "
            f"(positive/negative/neutral): {review}"
        )

        started = time.perf_counter()

        try:
            response = litellm.completion(
                model=HARD_MODEL,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                timeout=60,
                num_retries=0,
            )

            latency = time.perf_counter() - started

            output = (
                response["choices"][0]["message"]["content"]
                .strip()
            )

            correct = (
                output.lower().rstrip(".!?") == expected
            )

            usage = response.get("usage") or {}

            try:
                cost = litellm.completion_cost(
                    completion_response=response,
                    model=HARD_MODEL,
                )
            except Exception:
                cost = None

            results.append({
                "test_id": f"baseline_{i}",
                "model": HARD_MODEL,
                "input": review,
                "output": output,
                "expected": expected,
                "correct": correct,
                "latency_seconds": round(latency, 4),
                "input_tokens": usage.get("prompt_tokens", 0),
                "output_tokens": usage.get("completion_tokens", 0),
                "estimated_cost_usd": cost,
                "status": "success",
            })

            print(f"Output: {output}")
            print(f"Correct: {correct}")
            print(f"Latency: {latency:.2f}s")

            if cost is not None:
                print(f"Estimated cost: ${cost:.8f}")
            else:
                print("Estimated cost: Unknown")

        except Exception as exc:

            results.append({
                "test_id": f"baseline_{i}",
                "model": HARD_MODEL,
                "input": review,
                "expected": expected,
                "latency_seconds": round(
                    time.perf_counter() - started, 4
                ),
                "output": type(exc).__name__,
                "status": "failed",
            })

            print(f"Request failed: {type(exc).__name__}")

            if type(exc).__name__ == "RateLimitError":
                print("Rate limit reached. Stopping baseline.")
                break

    fields = [
        "test_id",
        "model",
        "input",
        "output",
        "expected",
        "correct",
        "latency_seconds",
        "input_tokens",
        "output_tokens",
        "estimated_cost_usd",
        "status",
    ]

    with open(
        "baseline_results.csv",
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)

    successful = [
        r for r in results
        if r["status"] == "success"
    ]

    costs = [
        r["estimated_cost_usd"]
        for r in successful
        if r["estimated_cost_usd"] is not None
    ]

    print("\n========== BASELINE SUMMARY ==========")

    print(f"Planned requests: {len(EASY_INPUTS)}")
    print(f"Attempted requests: {len(results)}")
    print(f"Successful requests: {len(successful)}")
    print(f"Failed requests: {len(results) - len(successful)}")
    print(f"Known cost requests: {len(costs)}")

    if successful:
        correct = sum(r["correct"] for r in successful)

        print(f"Correct answers: {correct}/{len(successful)}")
        print(
            f"Average latency: "
            f"{sum(r['latency_seconds'] for r in successful) / len(successful):.4f}s"
        )

    if costs:
        average_cost = sum(costs) / len(costs)

        print(f"Average estimated cost: ${average_cost:.8f}")
        print(f"Total known estimated cost: ${sum(costs):.8f}")

        print(
            f"Projected cost for 10 easy tasks: "
            f"${average_cost * 10:.8f}"
        )

    else:
        print("Estimated cost: Unknown")

    print("\nResults saved to baseline_results.csv")


if __name__ == "__main__":
    run_baseline()
