# Utility helpers (tokenization, IO, etc.)
from __future__ import annotations
import os, re, json, math, pathlib
from typing import List, Dict, Any, Tuple

DEFAULT_EXTS = {".py",".js",".ts",".java",".go",".cpp",".c",".cs",".rb",".php",".rs",".kt",".swift",".m",".mm"}

CAMEL_RE = re.compile(r'(?<!^)(?=[A-Z])')
NON_ALNUM = re.compile(r'[^a-z0-9]+')

def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def list_code_files(root: str, include_exts=None, exclude_dirs=None) -> List[str]:
    include_exts = set(include_exts or DEFAULT_EXTS)
    exclude_dirs = set(exclude_dirs or {".git","node_modules","build","dist","target","venv",".venv","__pycache__"})
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        # prune
        dirnames[:] = [d for d in dirnames if d not in exclude_dirs and not d.startswith(".")]
        for fn in filenames:
            p = pathlib.Path(dirpath) / fn
            if p.suffix.lower() in include_exts:
                out.append(str(p))
    return out

def split_identifiers(token: str) -> List[str]:
    # split camelCase and snake_case
    parts = NON_ALNUM.split(token)
    out = []
    for part in parts:
        if not part: 
            continue
        # camelCase split
        camel = CAMEL_RE.sub(' ', part).split()
        out.extend(camel)
    return [p for p in out if p]

def tokenize(text: str) -> List[str]:
    text = text.lower()
    tokens = re.findall(r'[a-z0-9_]+', text)
    out = []
    for t in tokens:
        out.extend(split_identifiers(t))
    return [t for t in out if t and len(t) <= 64]

def chunk_lines(text: str, max_lines:int=80) -> List[str]:
    lines = text.splitlines()
    chunks = []
    for i in range(0, len(lines), max_lines):
        chunk = "\n".join(lines[i:i+max_lines])
        chunks.append(chunk)
    return chunks

def cosine(a: Dict[int,float], b: Dict[int,float]) -> float:
    # a,b are sparse vectors: idx->value
    if not a or not b: return 0.0
    dot = 0.0
    for k, v in a.items():
        bv = b.get(k)
        if bv is not None:
            dot += v * bv
    na = math.sqrt(sum(v*v for v in a.values()))
    nb = math.sqrt(sum(v*v for v in b.values()))
    if na == 0 or nb == 0: return 0.0
    return dot/(na*nb)

def head(text: str, n=12) -> str:
    lines = text.splitlines()
    return "\n".join(lines[:n])

def extract_symbols(code: str) -> List[Tuple[str,int]]:
    # returns [(symbol_name, line_no)]
    out = []
    lines = code.splitlines()
    for idx, line in enumerate(lines, start=1):
        # Python def/class
        if re.match(r'^\s*def\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(', line):
            name = re.findall(r'def\s+([a-zA-Z_][a-zA-Z0-9_]*)', line)[0]
            out.append((name, idx))
        if re.match(r'^\s*class\s+([A-Za-z_][A-Za-z0-9_]*)\s*[:\(]', line):
            name = re.findall(r'class\s+([A-Za-z_][A-Za-z0-9_]*)', line)[0]
            out.append((name, idx))
        # JS/TS function/class
        if re.match(r'^\s*function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(', line):
            name = re.findall(r'function\s+([A-Za-z_][A-Za-z0-9_]*)', line)[0]
            out.append((name, idx))
        if re.match(r'^\s*(const|let|var)\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*\(', line):
            name = re.findall(r'^\s*(?:const|let|var)\s+([A-Za-z_][A-Za-z0-9_]*)', line)[0]
            out.append((name, idx))
        if re.match(r'^\s*class\s+([A-Za-z_][A-Za-z0-9_]*)\s*{', line):
            name = re.findall(r'class\s+([A-Za-z_][A-Za-z0-9_]*)', line)[0]
            out.append((name, idx))
    return out
