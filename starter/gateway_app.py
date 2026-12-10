"""AI-Native Teams — Gateway + Routing for Week 10.

Task-aware routing, fallback, latency and cost measurement
using LiteLLM.
"""

import time
import litellm

# Model configuration
EASY_MODEL = "ollama/llama3.1:8b"
HARD_MODEL = "gemini/gemini-3.6-flash"
FALLBACK_MODEL = "gemini/gemini-3.8-flash"
LOCAL_FALLBACK_MODEL = "ollama/llama3.1:8b"

# Store measurement results
RESULTS = []


def call_model(model: str, prompt: str):
    """Single gateway with bounded fallback support."""

    # Build the fallback chain
    models = list(dict.fromkeys([
        model,
        FALLBACK_MODEL,
        LOCAL_FALLBACK_MODEL,
    ]))

    last_error = None

    for index, current_model in enumerate(models):

        try:
            resp = litellm.completion(
                model=current_model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                timeout=60,
                num_retries=0,
            )

            output = resp["choices"][0]["message"]["content"]

            if not output or not output.strip():
                raise ValueError("Empty model response")

            output = output.strip()

        except Exception as exc:
            last_error = exc

            print(
                f"[Fallback] {current_model} failed: "
                f"{type(exc).__name__}"
            )

            if index + 1 < len(models):
                print(
                    f"[Fallback] Switching to "
                    f"{models[index + 1]}"
                )

            continue

        # Record token usage
        usage = resp.get("usage") or {}
        input_tokens = usage.get("prompt_tokens", 0)
        output_tokens = usage.get("completion_tokens", 0)

        # Calculate estimated provider cost
        if current_model.startswith("ollama/"):
            cost = 0.0
        else:
            try:
                cost = litellm.completion_cost(
                    completion_response=resp,
                    model=current_model,
                )
            except Exception:
                cost = None

        return (
            output,
            current_model,
            cost,
            input_tokens,
            output_tokens,
        )

    # Stop when all available models have failed
    raise last_error


def route(task: str, prompt: str) -> str:
    """Route tasks and record performance metrics."""

    if task == "easy":
        model = EASY_MODEL
    elif task == "hard":
        model = HARD_MODEL
    else:
        raise ValueError(f"Unknown task: {task}")

    started = time.perf_counter()

    output, actual_model, cost, input_tokens, output_tokens = (
        call_model(model, prompt)
    )

    latency = time.perf_counter() - started
    fallback_used = actual_model != model

    # Save measurement results
    RESULTS.append({
        "task": task,
        "requested_model": model,
        "actual_model": actual_model,
        "fallback_used": fallback_used,
        "latency_seconds": round(latency, 4),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "estimated_cost_usd": cost,
    })

    cost_text = (
        f"${cost:.8f}" if cost is not None else "Unknown"
    )

    print(
        f"[{task}] "
        f"model={actual_model} "
        f"latency={latency:.2f}s "
        f"cost={cost_text} "
        f"fallback={fallback_used}"
    )

    return output


# --- The two tasks ---

def classify_sentiment(review: str) -> str:
    return route(
        "easy",
        f"Reply with one word (positive/negative/neutral): {review}"
    )


def explain_bug(code: str) -> str:
    return route(
        "hard",
        f"Explain the bug in this code and suggest a fix:\n{code}"
    )


if __name__ == "__main__":
    print(classify_sentiment(
        "This product totally changed my morning routine!"
    ))

    print(explain_bug(
        "def avg(xs): return sum(xs) / len(xs)  # crashes on []"
    ))
