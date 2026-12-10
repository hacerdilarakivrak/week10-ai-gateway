# Week 10 — AI-Native Teams: Gateway, Routing & Cost

**Author:** Hacer Dilara Kivrak

## Project Overview

This project implements a task-aware LLM gateway using LiteLLM, Ollama, and Google Gemini. The main objective is to optimize model selection, reduce API costs, and improve reliability through automatic fallback mechanisms.

## Features

- Task-aware model routing
- Local Llama 3.1 8B model for easy tasks
- Gemini 3.6 Flash for complex tasks
- Automatic fallback on errors and timeouts
- Infinite fallback loop prevention
- Latency and API cost tracking
- Secure API key management
- Automated fallback testing

## Technologies

- Python 3.12
- LiteLLM
- Ollama
- Google Gemini
- Python unittest
- Git and GitHub

## Routing Architecture

| Task | Primary Model | Fallback |
|---|---|---|
| Easy — Sentiment Classification | Llama 3.1 8B | Gemini 3.8 Flash |
| Hard — Bug Explanation | Gemini 3.6 Flash | Gemini 3.8 Flash → Llama 3.1 8B |

## Benchmark Results

| Metric | Easy Route | Hard Route |
|---|---:|---:|
| Successful Requests | 10/10 | 10/10 |
| Average Latency | 2.5981 s | 16.9727 s |
| Average Estimated API Cost | $0.00000000 | $0.00393833 |
| Evaluated Quality | 90% | 100% |

### Overall Results

- Request success rate: **100%**
- Overall evaluated quality: **95%**
- Total benchmark requests: **20**
- Total estimated API cost: **$0.03938325**
- Automated fallback tests: **5/5 passed**

Hard-task quality was evaluated manually. API costs are estimated using token-based pricing and exclude any unknown costs from failed attempts. Projected savings are subject to baseline rate-limit limitations.

## Project Files

| File | Description |
|---|---|
| [gateway_app.py](starter/gateway_app.py) | Gateway, routing, and fallback implementation |
| [benchmark.py](starter/benchmark.py) | Benchmark for 20 requests |
| [baseline.py](starter/baseline.py) | Strong-model baseline experiment |
| [test_fallback.py](starter/test_fallback.py) | Automated fallback tests |
| [results.csv](starter/results.csv) | Benchmark results |
| [baseline_results.csv](starter/baseline_results.csv) | Baseline experiment results |
| [requirements.txt](starter/requirements.txt) | Project dependencies |
| [writeup.md](starter/writeup.md) | Detailed assignment report |

## Documentation

- [Setup and Usage Instructions](starter/README.md)
- [Full Assignment Writeup](starter/writeup.md)
- [Benchmark Results](starter/results.csv)

## Security

API keys are managed through environment variables and must never be committed to the repository.

## Conclusion

Task-aware routing demonstrates how AI-native engineering teams can balance model quality, reliability, latency, and API costs by treating LLM calls as shared infrastructure.

---

**Course:** Software Engineering in the Age of AI

**Assignment:** Week 10 — AI-Native Teams
