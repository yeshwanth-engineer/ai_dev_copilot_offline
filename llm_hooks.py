# Optional hooks to integrate a local LLM (e.g., ollama or llama.cpp)
# These are *stubs* to show where you'd plug in a model. Keep offline by pointing to localhost.
# Fill these when you add a local model server.
from __future__ import annotations

def summarize_code_locally(snippet: str) -> str:
    """
    TODO: call your local model endpoint here (e.g., http://localhost:11434/api/generate).
    For now, returns a placeholder.
    """
    return "LLM summary placeholder. Wire this to your local model for richer explanations."
