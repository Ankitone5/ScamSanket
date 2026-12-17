import math
import os
import re
import unicodedata
from . import brain
from .catalogue import CARDS

IDS = [c["id"] for c in CARDS]
TEXTS = [c["text"] for c in CARDS]


def mask(text):
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"(?i)(?:https?://|www\.)\S+|\S+@\S+|(?:[\w-]+\.)+[a-z]{2,}(?:/\S*)?", " ", text)
    text = re.sub(r"\+?\d(?:[\s().+-]*\d)*", " ", text)
    return " ".join(text.split())


def tokens(text):
    return set("".join(ch if ch.isalnum() or unicodedata.category(ch).startswith("M") else " "
                       for ch in mask(text).casefold()).split())


def lexical(a, b):
    x,y=tokens(a), tokens(b)
    return len(x & y) / max(1, len(x | y))


def ranking(scores):
    return sorted(zip(IDS, scores, strict=True), key=lambda p: (-p[1], p[0]))


def keywords(text):
    return ranking([lexical(text, doc) for doc in TEXTS])


def choose(ranked, gates):
    first, second = ranked[:2]
    if first[1] < gates[0] or first[1]-second[1] < max(1e-8, gates[1]):
        return "none"
    return first[0]


class Engine:
    def __init__(self, key=""):
        self.key = key
        self.docs = None
        self.gates = {"keyword": [0.08, 0.02]}
        self.metrics = {}
        self.calls = 0
        try:
            self.size = min(8, max(1, int(os.getenv("SCAMSANKET_BATCH_SIZE") or "8")))
        except ValueError:
            self.size = 8

    def _batch(self, texts, query):
        out = []
        for start in range(0, len(texts), self.size):
            self.calls += 1
            out.extend(brain.embed(texts[start:start+self.size], self.key, query=query))
        return out

    def semantic(self, texts):
        if self.docs is None:
            docs = self._batch(TEXTS, False)
            if len(set(map(len,docs))) != 1:
                raise brain.ModelError("Index dimension changed.")
            self.docs = docs
        queries = self._batch([mask(t) for t in texts], True)
        results = []
        for vec in queries:
            if len(vec) != len(self.docs[0]):
                raise brain.ModelError("Dimension mismatch.")
            results.append(ranking([math.fsum(x*y for x,y in zip(vec, doc)) for doc in self.docs]))
        return results

    def check(self, text):
        text = mask(text)
        if len(text)<6 or not tokens(text):
            raise ValueError("Describe the request without personal details.")
        kw = keywords(text)
        out = {"keyword":kw,"keyword_id":choose(kw,self.gates["keyword"]),"live":False}
        if self.key and "param2" in self.gates:
            try:
                ranking_live = self.semantic([text])[0]
                out.update(live=True, param2=ranking_live, result=choose(ranking_live,self.gates["param2"]))
                return out
            except brain.ModelError as e:
                out.update(error=str(e), result="none")
                return out
        out["result"] = out["keyword_id"]
        return out
