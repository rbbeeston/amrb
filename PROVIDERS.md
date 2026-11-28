# Provider adapters (experimental)
All six runners accept `--provider`, `--url` (optional base URL), and `--api-key-env` (environment variable name, not secret). Default is openai-compatible with local Ollama-compatible endpoint. Native options: anthropic, gemini, ollama. Example:

```sh
python lifecycle.py run --input corpus.json --provider anthropic --model YOUR_MODEL --out run.json
python lifecycle.py run --input corpus.json --provider ollama --model YOUR_MODEL --out run-local.json
```

Default key variables: AMRB_API_KEY (compatible/Ollama), ANTHROPIC_API_KEY, GEMINI_API_KEY. Chain reviewers can use `--reviewer-provider`, `--reviewer-url`, `--reviewer-api-key-env` and `--reviewer`. Custom adapters use `--provider custom:module:function`; the trusted local callable receives keyword arguments messages, model, settings and returns a dictionary with text, optional usage (prompt_tokens/completion_tokens), reported_model and finish_reason. Custom adapters execute on the host: review before use.

No automatic retries, fallback, or prompt rewriting. Native token accounting differs; do not equate token counts or infer costs without provider-specific prices. Native reasoning configuration and tool calls are not yet supported. Empty text is an error, not a fabricated answer. Native adapters have mocked tests only; no live endpoint validation. The legacy runner uses a 2048 token cap and does not retain per-call provider metadata. Full agent/IDE execution is not implemented.
