# AI Dev Copilot (Offline) – MVP

A lightweight, **offline** developer assistant you can run locally. No internet, no external dependencies.

## What it does
- **Index your codebase** (multiple languages) into TF‑IDF vectors (implemented from scratch).
- **Natural-language search** across files and chunks, with ranked results + code preview.
- **Heuristic explain**: pull most relevant symbols (functions/classes) for a query.
- **Refactor hints**: suggests simple renames & dead‑code suspects using frequency/similarity.
- **Private by default**: everything runs on your machine.

> This is an MVP meant to get you shipping. You can later swap in better embedding models or hook up a local LLM.

## Quick Start

```bash
# 1) Ensure Python 3.9+
python --version

# 2) Run the CLI help
python main.py --help

# 3) Index a repo (example)
python main.py index /path/to/your/repo --out ./index.json

# 4) Search with natural language
python main.py search ./index.json "where is the login logic and jwt verification?" --topk 5

# 5) Explain (pull relevant symbols/snippets)
python main.py explain ./index.json "how does password reset work?" --topk 5

# 6) Refactor suggestions
python main.py refactor ./index.json --topk 10
```

## Design
- **Tokenizer**: simple alnum split + camelCase/snake_case aware.
- **Chunking**: by ~80 lines to stay context-sized.
- **Scoring**: cosine similarity over TF‑IDF; idf smoothed with log((N+1)/(df+1)) + 1.
- **File types**: configurable; defaults include .py, .js, .ts, .java, .go, .cpp, .c, .cs, .rb.

## Extending
- Replace `vectorize.py` with a local embedding model.
- Add a `/serve` FastAPI later for IDE integration.
- Integrate with a local LLM (llama.cpp, ollama) inside `llm_hooks.py` (provided stubs).

## Safety & Privacy
- No data leaves your machine. Index is a JSON on disk you control.
- You can delete `index.json` anytime.

## License
MIT – do whatever you want, no liability.
