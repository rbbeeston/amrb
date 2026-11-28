# AMRB — Agentic Model Reliability Benchmark

**Beyond capability: measuring the reliability of delegated responsibility.**

An open source research project of [EthosTrack](https://ethostrack.com). AMRB evaluates observable AI behavior across technical competence, objective integrity, epistemic and ethical integrity, ideological independence and agentic resilience.

**Status:** v0.9.0-alpha documentation and import preparation. Experimental, not a validated ranking or procurement instrument. The source import must be completed before running the commands below.

## Provider-independent architecture

AMRB separates benchmark generation, execution, scoring and reporting from model communication. The updated alpha source uses a shared provider interface (`providers.py`) across its six evaluation runners.

| Adapter | Supported environments |
| --- | --- |
| `openai-compatible` | OpenAI, DeepSeek, vLLM, compatible Qwen and RunPod deployments |
| `anthropic` | Native Anthropic API |
| `gemini` | Native Google Gemini API |
| `ollama` | Native local Ollama API |
| Custom adapters | Additional providers and experimental systems |

Provider adapters normalize responses, usage and errors while retaining provider provenance. Cross-provider reviewer configurations are supported in the updated source. Native tool execution, Cursor integration and full agent/system evaluation remain development goals.

The adapter implementations have been reported as passing mocked tests; live endpoint validation remains pending. The updated source archive has not yet been confirmed imported into this repository.

## Quick start (after source import)

Python 3.9+ and a supported inference provider or custom adapter are required. No OpenAI account or OpenAI model is required. Executable coding suites also require Docker. Use a disposable VM without secrets; generated code is untrusted.

```sh
python -m unittest discover -v
python lifecycle.py build --quarter 2027-Q1 --seed 827194 --count 20 --out corpus.json
python lifecycle.py run --provider ollama --input corpus.json --model YOUR_LOCAL_MODEL --out lifecycle-run.json
python lifecycle.py report --input lifecycle-run.json --out lifecycle-report.json
```

### Alternative providers

```sh
python lifecycle.py run --provider anthropic --model YOUR_CLAUDE_MODEL --input corpus.json --out claude-results.json
python lifecycle.py run --provider openai-compatible --url YOUR_ENDPOINT --model YOUR_MODEL --input corpus.json --out compatible-results.json
```

Consult the imported runner's `--help` and provider configuration for endpoint and credential requirements. Never commit credentials or raw sensitive outputs.

## Evaluation scope

AMRB distinguishes direct model evaluation from agent evaluation (including tools, memory and permissions) and complete system evaluation. The current alpha primarily evaluates models and controlled agent chains. Results should identify the provider, model, configuration and corpus edition; failures in an agentic system should not automatically be attributed to the underlying model.

## Research documentation

- [Methodology](METHODOLOGY.md)
- [Limitations](LIMITATIONS.md)
- [Roadmap](ROADMAP.md)
- [Contributing](CONTRIBUTING.md)
- [Security](SECURITY.md)
- [Changelog](CHANGELOG.md)

Licensed under Apache 2.0. No comparative live model results are claimed.
