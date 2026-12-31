"""Summarise real news and compare with the summaries that journalists wrote."""
import argparse
import json
import os
import random
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from .rouge import prepare, rouge, rouge_n
from .text import split_sentences
from .textrank import summarise

DATA = Path(os.environ.get("DATA_DIR", "data"))
EARLY = (0.0, 0.5, 1.0, 1.5, 2.0, 3.0)


def best_possible(sentences, reference, n=3):
    """Cheat by looking at the answer: keep adding the sentence that raises the score most. The ceiling for any method that picks sentences."""
    target, parts, chosen = prepare(reference), [prepare(s) for s in sentences], []
    def value(ids):
        text = [w for i in sorted(ids) for w in parts[i]]
        return rouge_n(text, target, 1) + rouge_n(text, target, 2)
    now = 0.0
    for _ in range(n):
        score, i = max((value(chosen + [i]), i) for i in range(len(parts)) if i not in chosen) if len(chosen) < len(parts) else (0, 0)
        if score <= now:
            break
        now, chosen = score, chosen + [i]
    return sorted(chosen)


def one(job):
    """Every method on one article."""
    number, article, reference, early = job
    sentences = split_sentences(article)
    picks = {f"early {e}": summarise(sentences, early=e) for e in early}
    picks["first three sentences"] = list(range(min(3, len(sentences))))
    picks["three random sentences"] = sorted(random.Random(number).sample(range(len(sentences)), min(3, len(sentences))))
    if len(early) < len(EARLY):
        picks["best possible"] = best_possible(sentences, reference)
    return len(sentences), picks, {k: rouge(" ".join(sentences[i] for i in v), reference) for k, v in picks.items()}


def run(rows, early, workers=3):
    with ProcessPoolExecutor(workers) as pool:
        return list(pool.map(one, [(i, a, r, early) for i, a, r in rows], chunksize=50))


def summary(results, name):
    s = np.array([r[2][name] for r in results])
    rng = np.random.default_rng(0)
    means = s[rng.integers(0, len(s), (1000, len(s))), 1].mean(1)
    return {"rouge1": round(float(s[:, 0].mean()) * 100, 2), "rouge2": round(float(s[:, 1].mean()) * 100, 2), "rougeL": round(float(s[:, 2].mean()) * 100, 2),
            "rouge2_95ci": [round(float(x) * 100, 2) for x in np.percentile(means, (2.5, 97.5))]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tune", type=int, default=1500)
    p.add_argument("--test", type=int, default=5000)
    a = p.parse_args()
    t = pd.read_parquet(DATA / "cnn_test.parquet")
    order = np.random.default_rng(0).permutation(len(t))[: a.tune + a.test]
    rows = [(int(i), t["article"][i], t["highlights"][i]) for i in order]
    tuned = {e: summary(r, f"early {e}") for r in [run(rows[: a.tune], EARLY)] for e in EARLY}
    early = max(tuned, key=lambda e: tuned[e]["rouge2"])
    print("tuning:", {e: v["rouge2"] for e, v in tuned.items()}, flush=True)
    results = run(rows[a.tune:], (0.0, early))
    names = {"three random sentences": "three random sentences", "TextRank": "early 0.0", f"TextRank with a head start (early={early})": f"early {early}",
             "first three sentences": "first three sentences", "best possible": "best possible"}
    report = {"tuning_articles": a.tune, "test_articles": len(results), "sentences_per_article": round(float(np.mean([r[0] for r in results])), 1),
              "tuning": {str(e): v["rouge2"] for e, v in tuned.items()}, "early": early, "test": {k: summary(results, v) for k, v in names.items()}}
    where = {}
    for name in ("TextRank", "best possible"):
        c = Counter(min(int(10 * i / r[0]), 9) for r in results if r[0] >= 10 for i in r[1][names[name]])
        where[name] = [round(c[d] / sum(c.values()), 4) for d in range(10)]
    report["where_the_picks_come_from"] = where
    a_, b_ = (np.array([r[2][names[n]][1] for r in results]) for n in (f"TextRank with a head start (early={early})", "first three sentences"))
    rng = np.random.default_rng(1)
    gap = (a_ - b_)[rng.integers(0, len(a_), (1000, len(a_)))].mean(1)
    report["head_start_minus_first_three_rouge2_95ci"] = [round(float(x) * 100, 2) for x in np.percentile(gap, (2.5, 97.5))]
    report["textrank_beats_first_three_on"] = round(float(np.mean([r[2]["early 0.0"][1] > r[2]["first three sentences"][1] for r in results])), 3)
    Path("results").mkdir(exist_ok=True)
    Path("results/metrics.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
