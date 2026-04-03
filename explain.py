# Heuristic "explain": pull relevant symbols/snippets
from __future__ import annotations
from typing import List, Tuple
from search import rank, load_index
from util import head

def explain(index_path: str, query: str, topk: int=5) -> str:
    index = load_index(index_path)
    results = rank(index, query, topk=topk)
    lines = []
    lines.append(f"Query: {query}\n")
    for i, (score, meta) in enumerate(results, start=1):
        path = meta["path"]
        start, end = meta["start_line"], meta["end_line"]
        syms = meta.get("symbols", [])
        sym_text = ", ".join(f"{name}@{lineno}" for name, lineno in syms[:10]) if syms else "—"
        lines.append(f"[{i}] score={score:.4f}  {path}:{start}-{end}")
        lines.append(f"    symbols: {sym_text}")
    lines.append("\nTip: open the paths above to read the full context.")
    return "\n".join(lines)
