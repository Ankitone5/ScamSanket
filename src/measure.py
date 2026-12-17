"""The bench and the app share preprocessing, retrieval and decision logic."""
import csv
import io
import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from .search import IDS, TEXTS, keywords, choose
from .brain import MODEL

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evaluation"


def cases():
    with (OUT / "cases.tsv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    if len(set(c["text"] for c in rows)) != len(rows):
        raise ValueError("Duplicate example.")
    for c in rows:
        if c["split"] not in ("dev", "test") or c["expected"] not in IDS+["none"]:
            raise ValueError("Invalid case label.")
    return rows


def fit(dev, ranks, method):
    if not dev or not all(r["split"]=="dev" for r in dev) or len(dev)!=len(ranks):
        raise ValueError("Threshold selection needs development cases only.")
    floors = ([.01,.03,.05,.08,.1,.14,.18,.25,.35] if method=="keyword" else
              [.1,.2,.3,.35,.4,.45,.5,.55,.6,.65,.7,.75,.8,.85,.9,.95])
    def quality(rule):
        pairs = [(r["expected"], choose(rank,rule)) for r,rank in zip(dev,ranks)]
        correct = sum(a==b for a,b in pairs)
        wrong = sum(a!=b and b!="none" for a,b in pairs)
        return (correct,-wrong,-rule[1],-rule[0])
    return max(([s,m] for s in floors for m in [0,.01,.025,.05,.08,.12]),key=quality)


def score(rows):
    known = [r for r in rows if r["expected"] != "none"]
    outside = [r for r in rows if r["expected"] == "none"]
    return dict(n=len(rows), correct=sum(r["correct"] for r in rows),
                known=len(known), hits=sum(r["correct"] for r in known),
                abstained=sum(r["predicted"]=="none" for r in rows),
                outside=len(outside), rejected=sum(r["correct"] for r in outside),
                wrong_guides=sum(not r["correct"] and r["predicted"]!="none" for r in rows),
                top1=sum(r["first"]==r["expected"] and r["gap"]>1e-8 for r in known))


def run_method(engine, method, *, public_scores=None):
    rows=cases()
    records=[]
    calls=engine.calls
    for split in ("dev","test"):
        batch=[c for c in rows if c["split"]==split]
        texts=[c["text"] for c in batch]
        ranks=engine.semantic(texts) if method=="param2" else [keywords(t) for t in texts]
        if split=="dev":
            gates=fit(batch,ranks,method)
        for row, rank in zip(batch,ranks,strict=True):
            if public_scores is not None and method=="param2" and split=="test":
                public_scores[row["text"]]=rank
            pred=choose(rank,gates)
            records.append(dict(**row, first=rank[0][0], similarity=round(rank[0][1],7),
                                runner_up=rank[1][0],gap=round(rank[0][1]-rank[1][1],7),
                                predicted=pred, correct=pred==row["expected"],
                                returned=TEXTS[IDS.index(pred)] if pred!="none" else "No clear match"))
    test=[r for r in records if r["split"]=="test"]
    metrics=score(test)
    metrics["accuracy"]=metrics["correct"]/metrics["n"]
    metrics["languages"]={lang:score([r for r in test if r["lang"]==lang])
                          for lang in ("en","hi","mr","hinglish")}
    metrics["gate"]=gates
    metrics["embed_batches"]=engine.calls-calls
    metrics["eval_sha256"]=hashlib.sha256(json.dumps([rows,TEXTS],sort_keys=True).encode()).hexdigest()
    if method=="param2":
        metrics.update(model=MODEL, dimension=len(engine.docs[0]),
                       utc=datetime.now(timezone.utc).isoformat(),query_instruction=False)
    engine.gates[method]=gates
    engine.metrics[method]=metrics
    return records


def fmt(key,m):
    return (f"| {key} | {m['correct']}/{m['n']} ({m['correct']/m['n']:.1%}) | {m['hits']}/{m['known']} | "
            f"{m['rejected']}/{m['outside']} | {m['wrong_guides']} | {m['abstained']} |")


def summary(metrics):
    lines=["| Retrieval | Correct decisions | Right guide on known | Rejected outside set | Wrong guides | All abstentions |",
           "|---|---:|---:|---:|---:|---:|"]
    for method in ("keyword","param2"):
        if method in metrics:
            lines.append(fmt("Param 2" if method=="param2" else "Keyword",metrics[method]))
    if "param2" in metrics:
        m=metrics["param2"]
        lines += ["", f"Param 2 returned {m['dimension']}-dimensional vectors in {m['embed_batches']} batches (excluding retries). Run time in UTC was {m['utc']}."]
    if "param2" not in metrics:
        lines.extend(["","**Param 2 evaluation pending. Only the keyword baseline has run here.**"])
    return "\n".join(lines)


def write_results(engine, records):
    content=[summary(engine.metrics), "",
             "Synthetic examples only. These counts evaluate guide selection, not whether a sender committed fraud. "
             "The same eight English summaries serve both methods. Decisions include correct abstentions. "
             "A correct refusal on an unrelated example is different from finding the right guide.", ""]
    for method, rows in records.items():
        buf=io.StringIO(newline="")
        writer=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        (OUT / (method+".csv")).write_text(buf.getvalue(),encoding="utf-8")
        m=engine.metrics[method]
        content += ["### "+("Param 2" if method=="param2" else "Keyword baseline"), "", f"Development-selected minimum score and lead over second place are {m['gate'][0]} and {m['gate'][1]}.",
                    "", "| Input | Correct decisions | Right guide on known | Rejected outside set | Wrong guides | All abstentions |",
                    "|---|---:|---:|---:|---:|---:|"]
        content.extend(fmt(l,v) for l,v in m["languages"].items())
        content.extend(["",f"[All inputs and actual outputs](evaluation/{method}.csv)",""])
        mistakes=[r for r in rows if r["split"]=="test" and not r["correct"]]
        groups = {
            "Missed a covered guide": [r for r in mistakes if r["predicted"]=="none"],
            "Matched an unrelated query": [r for r in mistakes if r["expected"]=="none"],
            "Selected the wrong topic": [r for r in mistakes if "none" not in (r["expected"],r["predicted"])],
        }
        content += ["#### Held-out errors", ""]
        for label, failures in groups.items():
            content.append(f"- {label} ({len(failures)})")
            if failures:
                r=failures[0]
                content.append(f"  - {r['text']} Expected **{r['expected']}**, returned **{r['predicted']}**. "
                               f"First was {r['first']} ({r['similarity']:.3f}), ahead of {r['runner_up']} by {r['gap']:.3f}.")
        content += ["", "A low score or narrow lead can hide a relevant guide. Shared vocabulary or subject matter can trigger a false match even on a routine request. "
                    "Read the per-language guide hits separately from correct rejections.", ""]
        if method=="keyword":
            content += ["English-only indexing gives the word baseline no overlap on many Devanagari queries. Rejections alone can create the appearance of success on these languages.", ""]
    content.append("See [machine-readable counts](evaluation/metrics.json).")
    (OUT/"metrics.json").write_text(json.dumps(engine.metrics,indent=2)+"\n",encoding="utf-8")
    readme=ROOT/"README.md"
    if readme.is_file():
        doc=readme.read_text(encoding="utf-8")
        a,b="<!-- RESULTS -->","<!-- END -->"
        if doc.count(a)==1 and doc.count(b)==1:
            readme.write_text(doc.split(a)[0]+a+"\n"+"\n".join(content)+"\n"+b+doc.split(b)[1],encoding="utf-8")
