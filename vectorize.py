# TF-IDF indexer and search (no external deps)
from __future__ import annotations
import json, math
from typing import List, Dict, Any
from util import tokenize

class TfidfIndex:
    def __init__(self):
        self.vocab: Dict[str,int] = {}
        self.id2tok: List[str] = []
        self.docfreq: Dict[int,int] = {}
        self.docs: List[Dict[str,Any]] = []  # [{meta, bow:{tokid:count}}]
        self.N = 0

    def _tokid(self, tok: str) -> int:
        if tok in self.vocab:
            return self.vocab[tok]
        idx = len(self.id2tok)
        self.vocab[tok] = idx
        self.id2tok.append(tok)
        return idx

    def add_doc(self, text: str, meta: Dict[str,Any]):
        toks = tokenize(text)
        bow = {}
        seen = set()
        for t in toks:
            tid = self._tokid(t)
            bow[tid] = bow.get(tid,0) + 1
            if tid not in seen:
                self.docfreq[tid] = self.docfreq.get(tid,0) + 1
                seen.add(tid)
        self.docs.append({"meta": meta, "bow": bow})
        self.N += 1

    def idf(self, tokid: int) -> float:
        df = self.docfreq.get(tokid, 0)
        return math.log((self.N + 1)/(df + 1)) + 1.0

    def tfidf_vec(self, bow: Dict[int,int]) -> Dict[int,float]:
        return {tid: (cnt * self.idf(tid)) for tid, cnt in bow.items()}

    def query_vec(self, q: str) -> Dict[int,float]:
        toks = tokenize(q)
        bow = {}
        for t in toks:
            tid = self.vocab.get(t)
            if tid is None: 
                continue
            bow[tid] = bow.get(tid,0) + 1
        return self.tfidf_vec(bow)

    def to_json(self) -> Dict[str,Any]:
        return {
            "vocab": self.vocab,
            "id2tok": self.id2tok,
            "docfreq": self.docfreq,
            "docs": self.docs,
            "N": self.N,
        }

    @staticmethod
    def from_json(d: Dict[str,Any]) -> "TfidfIndex":
        idx = TfidfIndex()
        idx.vocab = d["vocab"]
        idx.id2tok = d["id2tok"]
        idx.docfreq = {int(k):v for k,v in d["docfreq"].items()} if isinstance(next(iter(d["docfreq"].keys()), None), str) else d["docfreq"]
        idx.docs = d["docs"]
        idx.N = d["N"]
        return idx
