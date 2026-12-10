# Week 10 — AI-Native Teams: Gateway, Routing & Cost

## 1. Project Overview

The objective of this assignment is to implement a task-aware
LLM gateway using LiteLLM, route tasks according to their
complexity, handle model failures, and evaluate the trade-offs
between response quality, latency, and API cost.

The implementation uses a local Ollama model for simple tasks
and Google Gemini models for more complex tasks.

## 2. Model Configuration and Routing Rules

| Role | Model |
|---|---|
| EASY_MODEL | ollama/llama3.1:8b |
| HARD_MODEL | gemini/gemini-3.6-flash |
| FALLBACK_MODEL | gemini/gemini-3.8-flash |
| LOCAL_FALLBACK_MODEL | ollama/llama3.1:8b |

### Routing Rules

- Easy tasks: sentiment classification.
- Hard tasks: Python bug explanation and debugging.
- Easy tasks use the local Llama model to avoid API costs.
- Hard tasks use Gemini 3.6 Flash for more complex reasoning.
- All model requests pass through the same LiteLLM gateway.
- Unknown task types are rejected.

### Fallback Rules

Easy route:

Llama 3.1 8B → Gemini 3.8 Flash

Hard route:

Gemini 3.6 Flash → Gemini 3.8 Flash → Llama 3.1 8B

Each model attempt has a configured timeout of 60 seconds.
Automatic retries are disabled.

If a model fails, times out, or returns an empty response,
the gateway attempts the next model in the fallback sequence.

Duplicate models are removed to prevent infinite fallback loops.
The easy route allows a maximum of two attempts, while the
hard route allows a maximum of three attempts.

If all models fail, the gateway raises an exception.

Total request latency may exceed 60 seconds because the timeout
applies to each model attempt rather than the entire sequence.

### Security

The Gemini API key is supplied through the GEMINI_API_KEY
environment variable.

API keys are not hardcoded in the source code.

A .gitignore file excludes environment files, virtual
environments, common credential files, and Python caches.

A local secret-pattern scan found no matching Google or
OpenAI API keys in the scanned project files.

## 3. Experimental Environment

- Operating system: Windows
- Python version: 3.12.10
- LiteLLM version: 1.113.1
- Local model provider: Ollama
- Cloud model provider: Google Gemini API

## 4. Benchmark Methodology

The benchmark contains 20 tasks:

- 10 easy sentiment classification inputs.
- 10 hard Python debugging inputs.

For each successful request, the gateway records:

- Requested model
- Actual model
- Fallback usage
- End-to-end request latency
- Input tokens
- Output tokens
- Estimated API cost
- Response quality
- Request status

Latency is measured using time.perf_counter() and includes
fallback attempts.

Easy task quality is evaluated by comparing normalized model
outputs with expected sentiment labels.

Hard task quality is evaluated manually using three criteria:

1. Correct identification of the bug.
2. Correct explanation of the problem.
3. At least one appropriate suggested fix.

Suggested code fixes were not independently executed.

The complete benchmark data is available in results.csv.

## 5. Pricing and Cost Calculation

The following standard token rates were obtained from
LiteLLM's pricing metadata for Gemini 3.6 Flash.

| Model | Input per 1M tokens | Output per 1M tokens |
|---|---:|---:|
| Gemini 3.6 Flash | $0.75 | $3.75 |
| Local Llama 3.1 8B | $0.00 | $0.00 |

Cost calculation:

Estimated cost =
(input tokens × 0.00000075)
+ (output tokens × 0.00000375)

Local model API cost is treated as zero, as specified
in the assignment.

All 20 recorded costs were independently recalculated
using the token counts and these pricing rates.

Cost validation result: 20/20 PASS.

These values represent estimated API costs rather than
actual billed amounts.

Potential costs from unsuccessful API attempts and local
hardware or electricity consumption are excluded.

## 6. Detailed Benchmark Results

| Test | Actual Model | Input Tokens | Output Tokens | Latency (s) | Estimated Cost (USD) | Quality | Fallback |
|---|---|---:|---:|---:|---:|---|---|
| easy_1 | Llama | 30 | 3 | 15.2537 | 0.00000000 | Correct | No |
| easy_2 | Llama | 34 | 3 | 1.4864 | 0.00000000 | Correct | No |
| easy_3 | Llama | 30 | 3 | 1.2711 | 0.00000000 | Incorrect | No |
| easy_4 | Llama | 31 | 2 | 1.0526 | 0.00000000 | Correct | No |
| easy_5 | Llama | 32 | 2 | 1.1107 | 0.00000000 | Correct | No |
| easy_6 | Llama | 32 | 2 | 1.1508 | 0.00000000 | Correct | No |
| easy_7 | Llama | 32 | 2 | 1.1307 | 0.00000000 | Correct | No |
| easy_8 | Llama | 33 | 2 | 1.2209 | 0.00000000 | Correct | No |
| easy_9 | Llama | 32 | 3 | 1.2445 | 0.00000000 | Correct | No |
| easy_10 | Llama | 31 | 2 | 1.0597 | 0.00000000 | Correct | No |
| hard_1 | Gemini | 33 | 1395 | 8.2084 | 0.00525600 | Correct | No |
| hard_2 | Gemini | 31 | 941 | 5.8326 | 0.00355200 | Correct | No |
| hard_3 | Gemini | 28 | 1083 | 7.1656 | 0.00408225 | Correct | No |
| hard_4 | Gemini | 36 | 1199 | 6.5408 | 0.00452325 | Correct | No |
| hard_5 | Gemini | 30 | 1119 | 6.1274 | 0.00421875 | Correct | No |
| hard_6 | Gemini | 30 | 890 | 5.2696 | 0.00336000 | Correct | No |
| hard_7 | Gemini | 35 | 1088 | 54.4706 | 0.00410625 | Correct | No |
| hard_8 | Gemini | 41 | 1557 | 7.9661 | 0.00586950 | Correct | No |
| hard_9 | Gemini | 37 | 1170 | 7.1585 | 0.00441525 | Correct | No |
| hard_10 | Llama | 40 | 248 | 60.9872 | 0.00000000 | Correct | Yes |

Llama refers to Llama 3.1 8B.
Gemini refers to Gemini 3.6 Flash.

All 20 requests completed successfully.

### Results Summary by Route

| Metric | Easy Route | Hard Route |
|---|---:|---:|
| Total requests | 10 | 10 |
| Successful requests | 10 | 10 |
| Failed requests | 0 | 0 |
| Average latency | 2.5981 s | 16.9727 s |
| Total estimated API cost | $0.00000000 | $0.03938325 |
| Average estimated cost per request | $0.00000000 | $0.00393833 |
| Successful fallback requests | 0 | 1 |
| Correct responses | 9/10 | 10/10 |
| Response quality | 90% | 100% |

### Overall Results

- Total requests: 20
- Successful requests: 20
- Request success rate: 100%
- Correct responses: 19/20
- Overall response quality: 95%
- Total estimated API cost: $0.03938325

Request success and response correctness are evaluated
separately. A successful API response does not necessarily
mean that the answer is correct.

## 7. Hard Task Quality Evaluation

| Test | Identified Bug | Suggested Fix | Result |
|---|---|---|---|
| hard_1 | ZeroDivisionError | Check for an empty list | Pass |
| hard_2 | IndexError | Use a valid list index | Pass |
| hard_3 | KeyError | Use dictionary.get() | Pass |
| hard_4 | TypeError | Convert incompatible types | Pass |
| hard_5 | Missing recursion base case | Add a base case | Pass |
| hard_6 | Infinite loop | Increment the loop counter | Pass |
| hard_7 | Mutable default argument | Initialize the list using None | Pass |
| hard_8 | List mutation during iteration | Iterate over a copy | Pass |
| hard_9 | ZeroDivisionError | Check the denominator | Pass |
| hard_10 | AttributeError | Check for None | Pass |

All ten hard task responses correctly identified and
explained the relevant bugs and suggested appropriate fixes.

The quality results were manually recorded in results.csv.
The original data before manual review is preserved in
results_before_review.csv.

## 8. Fallback Evaluation

During the final benchmark, hard_10 encountered the
following real failure sequence:

1. Gemini 3.6 Flash returned a RateLimitError.
2. Gemini 3.8 Flash returned a ServiceUnavailableError.
3. Local Llama 3.1 8B successfully completed the request.

The local model correctly identified an AttributeError
caused by calling upper() on a None value.

It suggested checking whether the input is None before
calling upper().

The end-to-end latency was 60.9872 seconds.

The successful local response had an estimated API cost
of $0.00, excluding potential costs from failed attempts.

The initial benchmark completed 17 out of 20 requests.
After improving the fallback configuration, the final
benchmark completed all 20 requests.

This improvement was observed in these two experiments
and does not guarantee the same success rate in future runs.

## 9. Automated Fallback Tests

Five automated tests were implemented using Python unittest
and unittest.mock.

| Test | Result |
|---|---|
| Primary model succeeds without fallback | Passed |
| Cloud fallback succeeds after primary failure | Passed |
| Local fallback succeeds after timeout and cloud failure | Passed |
| All models fail without an infinite loop | Passed |
| Easy route does not retry duplicate models | Passed |

Test execution result:

Ran 5 tests in 0.004s

OK

These tests simulate failures without making real API
requests or consuming provider quota.

The tests are available in test_fallback.py.

## 10. Cost Savings Analysis

An additional baseline experiment was implemented to
estimate the cost of sending easy tasks directly to
the stronger Gemini 3.6 Flash model.

The experiment stopped after encountering an API rate limit.

### Baseline Results

| Metric | Result |
|---|---:|
| Planned requests | 10 |
| Attempted requests | 2 |
| Successful requests | 1 |
| Failed requests | 1 |
| Successful request latency | 1.8406 s |
| Input tokens | 18 |
| Output tokens | 126 |
| Estimated cost | $0.00048600 |

The successful baseline request cost was calculated as:

(18 × 0.00000075) + (126 × 0.00000375)

= $0.00048600

Projected cost for ten easy tasks:

10 × $0.00048600 = $0.00486000

### Projected Cost Comparison

| Workload | Task-Aware Routing | Always Strong Estimate |
|---|---:|---:|
| 10 easy tasks | $0.00000000 | $0.00486000 |
| 10 hard tasks | $0.03938325 | $0.03938325 |
| Total | $0.03938325 | $0.04424325 |

Projected savings:

$0.04424325 - $0.03938325 = $0.00486000

Projected savings percentage:

($0.00486000 / $0.04424325) × 100 = 10.98%

The routing system eliminated estimated API costs for
the ten easy tasks.

Under the stated assumptions, the projected savings
across the complete workload are approximately 10.98%.

### Limitations of the Estimate

Only one baseline request succeeded because of API
rate limits.

The estimated cost of ten easy tasks is therefore
an extrapolation from a single observation.

Hard task costs are assumed to remain unchanged.
However, one hard task was completed by the local
fallback model rather than Gemini.

Consequently, this is a simplified always-strong cost
projection, not a fully measured 20-request baseline.

The estimate does not include potential charges from
failed API attempts, hardware costs, or electricity.

The results should not be interpreted as actual
billing savings or guaranteed future performance.

## 11. Recommended Routing Policy

I recommend using the local Llama model as the default
for simple sentiment classification tasks when a 90%
accuracy level is acceptable.

Complex debugging tasks should be routed to the stronger
Gemini model because they require more detailed reasoning.

If the primary cloud model fails, the gateway should
attempt the configured cloud fallback and then the
local model.

The benchmark demonstrates that this policy can reduce
estimated API costs while maintaining acceptable quality
for the tested workload.

However, the incorrect easy classification shows that
local models are not always reliable.

For higher-risk or ambiguous classification tasks,
a stronger model or human review should be considered.

Future improvements could include:

- Confidence-based routing for ambiguous inputs.
- A global request timeout.
- Cost tracking for every model attempt.
- Better handling of provider rate limits.
- Larger benchmark datasets.
- Automated verification of suggested code fixes.
- Continuous monitoring of latency, cost, and quality.

These improvements are recommendations rather than
implemented features.

## 12. What I Learned

I learned that model calls should be treated as shared
team infrastructure rather than isolated API requests.

Using LiteLLM provides a common interface for integrating
local and cloud models.

Task-aware routing can reduce estimated costs while
maintaining acceptable response quality.

Fallback mechanisms, timeout protection, and automated
tests help improve system reliability.

Measuring latency, cost, and quality together allows
engineering teams to make more informed routing decisions.

## 13. References

- LiteLLM Documentation:
  https://docs.litellm.ai/

- LiteLLM Pricing Metadata:
  https://github.com/BerriAI/litellm

- Google Gemini API Pricing:
  https://ai.google.dev/gemini-api/docs/pricing

- Ollama:
  https://ollama.com/

## 14. GitHub Repository

Repository URL: To be added after publishing the project.
