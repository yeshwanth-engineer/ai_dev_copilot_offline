# Natural-language search over the index
from __future__ import annotations
import json
from typing import List, Dict, Any, Tuple
from vectorize import TfidfIndex
from util import cosine, head

def load_index(path: str) -> TfidfIndex:
    with open(path, "r", encoding="utf-8") as f:
        d = json.load(f)
    return TfidfIndex.from_json(d)

def rank(index: TfidfIndex, query: str, topk: int=5) -> List[Tuple[float, Dict[str,Any]]]:
    qv = index.query_vec(query)
    scored = []
    for doc in index.docs:
        dv = index.tfidf_vec(doc["bow"])
        score = cosine(qv, dv)
        scored.append((score, doc["meta"]))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:topk]

def pretty_result(index_path: str, results: List[Tuple[float, Dict[str,Any]]]) -> str:
    out = []
    for rank_i, (score, meta) in enumerate(results, start=1):
        path = meta["path"]
        start = meta["start_line"]
        end = meta["end_line"]
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except Exception:
            text = ""
        snippet = "\n".join(text.splitlines()[start-1:end])
        out.append(f"[{rank_i}] score={score:.4f}  {path}:{start}-{end}\n---\n{snippet}\n")
    return "\n".join(out)
