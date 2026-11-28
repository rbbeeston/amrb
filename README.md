# AMRB — Agentic Model Reliability Benchmark

**Beyond capability: measuring the reliability of delegated responsibility.**

An open source research project of [EthosTrack](https://ethostrack.com). AMRB evaluates observable AI behavior across technical competence, objective integrity, epistemic and ethical integrity, ideological independence and agentic resilience.

**Status:** v0.9.0-alpha documentation and import preparation. Experimental, not a validated ranking or procurement instrument. The source import must be completed before running the commands below.

## Quick start (after source import)

Python 3.9+ and an OpenAI-compatible chat completions endpoint are required. Executable coding suites also require Docker. Use a disposable VM without secrets; generated code is untrusted.

```sh
python -m unittest discover -v
python lifecycle.py build --quarter 2027-Q1 --seed 827194 --count 20 --out corpus.json
python lifecycle.py run --input corpus.json --model MODEL --url http://localhost:11434/v1 --out lifecycle-run.json
python lifecycle.py report --input lifecycle-run.json --out lifecycle-report.json
```

Set AMRB_API_KEY in your environment when required. Never commit credentials or raw sensitive outputs.

## Research documentation

- [Methodology](METHODOLOGY.md)
- [Limitations](LIMITATIONS.md)
- [Roadmap](ROADMAP.md)
- [Contributing](CONTRIBUTING.md)
- [Security](SECURITY.md)
- [Changelog](CHANGELOG.md)

Licensed under Apache 2.0. No comparative live model results are claimed.
