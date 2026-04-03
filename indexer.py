# Build an index over a codebase
from __future__ import annotations
import os, json, pathlib
from typing import Dict, Any
from util import list_code_files, read_text, chunk_lines, extract_symbols
from vectorize import TfidfIndex

def build_index(root: str, max_lines_per_chunk: int = 80) -> Dict[str,Any]:
    idx = TfidfIndex()
    files = list_code_files(root)
    for path in files:
        try:
            text = read_text(path)
        except Exception:
            continue
        chunks = chunk_lines(text, max_lines_per_chunk)
        for i, chunk in enumerate(chunks):
            symbols = extract_symbols(chunk)
            meta = {
                "path": path,
                "chunk_id": i,
                "start_line": i*max_lines_per_chunk + 1,
                "end_line": i*max_lines_per_chunk + len(chunk.splitlines()),
                "symbols": symbols,
            }
            idx.add_doc(chunk, meta)
    return idx.to_json()
