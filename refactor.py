# Simple refactor suggestions (heuristic)
from __future__ import annotations
import re
from typing import List, Tuple, Dict, Any
from search import rank, load_index
from util import tokenize

def suggest_refactors(index_path: str, topk:int=10) -> str:
    index = load_index(index_path)
    # 1) duplicate chunk suspects: similar content repeated
    dupes: List[Tuple[float, Dict[str,Any], Dict[str,Any]]] = []
    vecs = [index.tfidf_vec(d["bow"]) for d in index.docs]
    for i in range(len(vecs)):
        for j in range(i+1, len(vecs)):
            # quick pruning
            if abs(len(index.docs[i]["bow"]) - len(index.docs[j]["bow"])) > 100:
                continue
            # cosine
            a,b = vecs[i], vecs[j]
            # tiny speed prune
            common = set(a.keys()) & set(b.keys())
            if not common:
                continue
            dot=0.0
            for k in common:
                dot += a[k]*b[k]
            na = sum(v*v for v in a.values())**0.5
            nb = sum(v*v for v in b.values())**0.5
            if na==0 or nb==0: 
                continue
            cos = dot/(na*nb)
            if cos > 0.92:  # highly similar
                dupes.append((cos, index.docs[i]["meta"], index.docs[j]["meta"]))
            if len(dupes) > topk:
                break
        if len(dupes) > topk:
            break

    # 2) long function name suspects (rename for clarity)
    long_name_suspects = []
    for d in index.docs:
        syms = d["meta"].get("symbols", [])
        for name, lineno in syms:
            if len(name) > 30:
                long_name_suspects.append((name, d["meta"]["path"], d["meta"]["start_line"]+lineno-1))

    # 3) dead-ish code: chunks with very rare tokens
    rarity_suspects = []
    for d in index.docs:
        bow = d["bow"]
        rare_terms = [tid for tid, cnt in bow.items() if index.docfreq.get(tid,0) <= 1 and cnt <= 2]
        if len(rare_terms) >= 20 and len(bow) >= 40:
            rarity_suspects.append(d["meta"])

    lines = []
    lines.append("== Duplicate/near-duplicate chunks ==")
    if not dupes:
        lines.append("(none found above threshold)")
    else:
        for cos, a, b in dupes[:topk]:
            lines.append(f"- cos={cos:.3f}\n  A: {a['path']}:{a['start_line']}-{a['end_line']}\n  B: {b['path']}:{b['start_line']}-{b['end_line']}")

    lines.append("\n== Very long symbol names (consider renaming) ==")
    if not long_name_suspects:
        lines.append("(none)")
    else:
        for name, path, lineno in long_name_suspects[:topk]:
            lines.append(f"- {name}  @ {path}:{lineno}")

    lines.append("\n== Rare-token heavy chunks (possible dead/test code) ==")
    if not rarity_suspects:
        lines.append("(none)")
    else:
        for m in rarity_suspects[:topk]:
            lines.append(f"- {m['path']}:{m['start_line']}-{m['end_line']}")

    return "\n".join(lines)
