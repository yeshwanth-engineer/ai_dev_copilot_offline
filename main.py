#!/usr/bin/env python3
# CLI entrypoint
from __future__ import annotations
import argparse, json, os, sys
from indexer import build_index
from search import load_index, rank, pretty_result
from explain import explain
from refactor import suggest_refactors

def cmd_index(args):
    data = build_index(args.repo, max_lines_per_chunk=args.max_lines)
    out = args.out or "index.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f)
    print(f"Indexed repo '{args.repo}' → {out}")

def cmd_search(args):
    res = rank(load_index(args.index), args.query, topk=args.topk)
    print(pretty_result(args.index, res))

def cmd_explain(args):
    print(explain(args.index, args.query, topk=args.topk))

def cmd_refactor(args):
    print(suggest_refactors(args.index, topk=args.topk))

def main():
    p = argparse.ArgumentParser(description="AI Dev Copilot (Offline) – MVP CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_idx = sub.add_parser("index", help="Index a repository")
    p_idx.add_argument("repo", help="Path to code repository")
    p_idx.add_argument("--out", help="Output index path (default: index.json)")
    p_idx.add_argument("--max-lines", type=int, default=80, help="Max lines per chunk")
    p_idx.set_defaults(func=cmd_index)

    p_s = sub.add_parser("search", help="Search with natural language")
    p_s.add_argument("index", help="Path to index.json")
    p_s.add_argument("query", help="Natural language query")
    p_s.add_argument("--topk", type=int, default=5)
    p_s.set_defaults(func=cmd_search)

    p_e = sub.add_parser("explain", help="Explain relevant symbols/snippets")
    p_e.add_argument("index", help="Path to index.json")
    p_e.add_argument("query", help="Question / topic to explain")
    p_e.add_argument("--topk", type=int, default=5)
    p_e.set_defaults(func=cmd_explain)

    p_r = sub.add_parser("refactor", help="Refactor suggestions")
    p_r.add_argument("index", help="Path to index.json")
    p_r.add_argument("--topk", type=int, default=10)
    p_r.set_defaults(func=cmd_refactor)

    args = p.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
