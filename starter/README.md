# Week 10 — AI-Native Teams: Gateway, Routing & Cost

## Project Overview

This project implements a task-aware LLM gateway using LiteLLM.
It routes simple tasks to a local model and complex tasks to a
stronger cloud model while providing fallback handling,
latency measurement, and cost estimation.

## Features

- Unified LLM gateway using LiteLLM
- Task-aware model routing
- Local and cloud model integration
- Automatic fallback on errors and timeouts
- Infinite fallback loop prevention
- Per-request latency and cost tracking
- Benchmarking with 20 test inputs
- Response quality evaluation
- Automated fallback unit tests
- Estimated cost savings analysis

## Model Configuration

| Role | Model |
|---|---|
| Easy | ollama/llama3.1:8b |
| Hard | gemini/gemini-3.6-flash |
| Cloud fallback | gemini/gemini-3.8-flash |
| Local fallback | ollama/llama3.1:8b |

## Routing Architecture

```mermaid
flowchart TD
    A[User Request] --> B[LiteLLM Gateway]
    B --> C{Task Type}
    C -->|Easy| D[Llama 3.1 8B]
    C -->|Hard| E[Gemini 3.6 Flash]
    D -->|Error or Timeout| F[Gemini 3.8 Flash]
    E -->|Error or Timeout| G[Gemini 3.8 Flash]
    G -->|Error or Timeout| H[Local Llama 3.1 8B]
    D -->|Success| I[Response and Metrics]
    E -->|Success| I
    F -->|Success| I
    G -->|Success| I
    H -->|Success| I
    F -->|Failure| J[Raise Exception]
    H -->|Failure| J
```

Each model attempt has a configured timeout of 60 seconds.
Automatic retries are disabled, and duplicate models are removed
from the fallback sequence.

## Requirements

- Python 3.12 (tested with Python 3.12.10)
- LiteLLM 1.113.1
- Ollama
- Google Gemini API key

## Installation

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Install Ollama from https://ollama.com/ and download the local model:

```powershell
ollama pull llama3.1:8b
```

Make sure Ollama is running.

Set your Gemini API key in PowerShell:

```powershell
$env:GEMINI_API_KEY = "YOUR_API_KEY"
```

Never hardcode or commit your API key.

## Usage

Run the gateway:

```powershell
python gateway_app.py
```

Run the benchmark:

```powershell
python benchmark.py
```

The benchmark runs 10 easy sentiment classification tasks
and 10 hard Python debugging tasks.

Results are saved to `results.csv`.

Running the benchmark again overwrites this file.
Hard task quality requires manual review after each new run.

Run the automated fallback tests:

```powershell
python test_fallback.py
```

Run the optional strong-model baseline:

```powershell
python baseline.py
```

The baseline results are saved to `baseline_results.csv`.

The benchmark and baseline make real model requests and may
consume API quota or incur charges. The automated unit tests
use mock responses and do not make real model requests.

## Benchmark Results

| Metric | Easy | Hard |
|---|---:|---:|
| Requests | 10 | 10 |
| Successful requests | 10 | 10 |
| Average latency | 2.5981 s | 16.9727 s |
| Total estimated API cost | $0.00000000 | $0.03938325 |
| Average estimated API cost | $0.00000000 | $0.00393833 |
| Correct responses | 9/10 | 10/10 |
| Successful fallback requests | 0 | 1 |

## Overall Performance

- Request success rate: 100% (20/20)
- Response quality: 95% (19/20)
- Automated fallback tests: 5/5 passed
- Cost calculation checks: 20/20 passed
- Projected API cost savings: approximately 10.98%

## Limitations

Hard task quality was evaluated manually. Suggested code fixes
were not independently executed.

The baseline experiment was limited by Gemini API rate limits.
Only one baseline request succeeded, so the projected savings
are approximate and assume unchanged hard task costs.

API costs are estimated using LiteLLM token pricing rather than
actual billed amounts. Potential costs from failed requests
and local hardware or electricity are excluded.

Model availability, response quality, latency, and pricing
may change over time.

## Project Files

| File | Description |
|---|---|
| gateway_app.py | Gateway, routing, and fallback implementation |
| benchmark.py | Benchmark with 20 test inputs |
| baseline.py | Strong-model cost comparison |
| test_fallback.py | Automated fallback unit tests |
| results.csv | Final benchmark results |
| results_initial.csv | Initial benchmark results |
| results_before_review.csv | Results before manual quality review |
| baseline_results.csv | Baseline experiment results |
| requirements.txt | Python dependencies |
| writeup.md | Detailed assignment report |
| README.md | Project documentation |

## Detailed Report

See [writeup.md](writeup.md) for the complete benchmark analysis,
routing policy, cost comparison, and lessons learned.

## References

- LiteLLM: https://docs.litellm.ai/
- Ollama: https://ollama.com/
- Gemini API Pricing: https://ai.google.dev/gemini-api/docs/pricing

## Assignment

Week 10 — AI-Native Teams: Gateway, Routing & Cost

Software Engineering in the Age of AI
