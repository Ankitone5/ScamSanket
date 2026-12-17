"""Public, synthetic evidence only. No request text enters the demo cache."""
import csv
import hashlib
import json
import math
from datetime import datetime, timezone

from . import brain, measure, search

RANKS = measure.OUT / "rankings.json"


def signature():
    return hashlib.sha256(json.dumps([measure.cases(), search.TEXTS], sort_keys=True).encode()).hexdigest()


def samples():
    # Two situations in four languages each. Selection is independent of scores.
    return [r for r in measure.cases() if r["split"] == "test" and r["expected"] in ("tower", "receive")]


def save_ranks(ranks, dimension):
    payload = dict(model=brain.MODEL, eval_sha256=signature(), dimension=dimension,
                   utc=datetime.now(timezone.utc).isoformat(), scores=ranks)
    tmp = RANKS.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    tmp.replace(RANKS)


def capture(engine):
    rows = samples()
    rankings = engine.semantic([r["text"] for r in rows])
    save_ranks(dict(zip([r["text"] for r in rows], rankings, strict=True)), len(engine.docs[0]))
    print("Recorded", len(rankings), "public demonstrations with", len(search.IDS),
          "scores each. Dimensions", len(engine.docs[0]), "batches", engine.calls)


def verified_ranks(metrics):
    if not RANKS.exists():
        return {}
    doc = json.loads(RANKS.read_text(encoding="utf-8"))
    if (doc["model"] != brain.MODEL or doc["eval_sha256"] != signature()
            or doc["dimension"] != metrics["param2"]["dimension"]):
        return {}
    allowed = {r["text"] for r in measure.cases() if r["split"] == "test"}
    for text, ranking in doc["scores"].items():
        if text not in allowed or len(ranking)!=len(search.IDS) or {x[0] for x in ranking}!=set(search.IDS):
            raise ValueError("Invalid public demo data")
        values = [v for _,v in ranking]
        if values != sorted(values, reverse=True) or any(not math.isfinite(v) or abs(v)>1.000001 for v in values):
            raise ValueError("Invalid cosine scores")
    return doc

def load():
    """Reconcile saved rows, metrics and labels before showing offline evidence."""
    stats = json.loads((measure.OUT / "metrics.json").read_text(encoding="utf-8"))
    sig = signature()
    if stats["param2"]["model"] != brain.MODEL or any(stats[k]["eval_sha256"] != sig for k in ("keyword","param2")):
        raise ValueError("Benchmark changed")
    rows = measure.cases()
    by_method = {}
    for method in ("keyword","param2"):
        with (measure.OUT / (method+".csv")).open(encoding="utf-8-sig", newline="") as f:
            records = list(csv.DictReader(f))
        for record, case in zip(records, rows, strict=True):
            if any(record[k]!=v for k,v in case.items()):
                raise ValueError("Mismatched examples")
            record["gap"] = float(record["gap"])
            record["similarity"] = float(record["similarity"])
            record["correct"] = record["predicted"]==case["expected"]
            if (record["first"] not in search.IDS or record["runner_up"] not in search.IDS
                    or record["predicted"] not in (record["first"], "none")
                    or not -1.000001<=record["similarity"]<=1.000001 or not 0<=record["gap"]<=2.000001):
                raise ValueError("Invalid saved decision")
        test = [r for r in records if r["split"]=="test"]
        m = stats[method]
        if any(m[k]!=v for k,v in measure.score(test).items()):
            raise ValueError("Counts differ")
        if m["languages"]!={lang:measure.score([r for r in test if r["lang"]==lang])
                            for lang in {r["lang"] for r in test}}:
            raise ValueError("Language counts differ")
        by_method[method]=test
    try:
        capture = verified_ranks(stats)
    except (OSError, KeyError, TypeError, ValueError):
        capture = {}
    examples = []
    for kw, row in zip(by_method["keyword"], by_method["param2"], strict=True):
        item = {key:row[key] for key in ("lang","expected","text","first","runner_up",
                                         "similarity","gap","predicted","correct")}
        ranking = search.keywords(row["text"])
        if search.choose(ranking,stats["keyword"]["gate"])!=kw["predicted"]:
            raise ValueError("Keyword decision changed")
        item.update(keyword=ranking, keyword_id=kw["predicted"])
        full = capture.get("scores",{}).get(row["text"])
        if full:
            item.update(param2=full, result=search.choose(full,stats["param2"]["gate"]))
        examples.append(item)
    return dict(metrics=stats, examples=examples, captured=capture.get("utc"))


def available():
    try:
        return load()
    except (OSError, ValueError, KeyError, TypeError, csv.Error):
        return None
