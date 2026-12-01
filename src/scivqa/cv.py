"""Grouped CV (by paper_id) with the abstain threshold and k tuned inside the training folds only."""
import random

import numpy as np

from .metrics import evidence_scores, prf

KS = (1, 2, 3)


def folds(papers, seed, n=5):
    """Seeded shuffle of papers, round-robin into n folds (every paper in exactly one fold)."""
    ps = sorted(papers)
    random.Random(seed).shuffle(ps)
    return {p: i % n for i, p in enumerate(ps)}


def order(scores, pool):
    idx = np.argsort(-scores, kind="stable")
    return [pool[i].id for i in idx]


def fit(ranked, tops, golds, empty):
    """Pick (tau, k) maximising mean per-question F1 on the training questions."""
    f_empty = np.array([prf([], g, empty) or (0, 0, 0) for g in golds])[:, 2]
    best = (-1, None)
    for k in KS:
        f_k = np.array([prf(r[:k], g, empty) or (0, 0, 0) for r, g in zip(ranked, golds)])[:, 2]
        for tau in [-np.inf] + sorted(set(np.quantile(tops, np.linspace(0.02, 0.8, 40)))):
            v = np.where(tops >= tau, f_k, f_empty).mean()
            if v > best[0] + 1e-12:
                best = (v, (tau, k))
    return best[1]


def predict(ranked, tops, params):
    tau, k = params
    return [r[:k] if t >= tau else [] for r, t in zip(ranked, tops)]


def summarise(preds, golds, empty):
    ans = [i for i, g in enumerate(golds) if g]
    una = [i for i, g in enumerate(golds) if not g]
    sub = lambda ix: evidence_scores([preds[i] for i in ix], [golds[i] for i in ix], empty)
    s = {"all": evidence_scores(preds, golds, empty), "answerable": sub(ans), "unanswerable": sub(una)}
    s["abstain_rate"] = float(np.mean([not p for p in preds]))
    for e in ("one", "zero"):  # sensitivity to the unverified empty/empty convention
        s[f"macro_f1_empty_{e}"] = evidence_scores(preds, golds, e)["macro_f1"]
    return s


def run_cv(method, rows, pools, scores, seed, empty="one", n_folds=5):
    """method 'empty' | 'random' ignore scores; others use scores {qa_id: array}. Returns summary dict."""
    fold = folds({r["paper_id"] for r in rows}, seed, n_folds)
    golds = [sorted(r["gold"]) for r in rows]
    preds = [None] * len(rows)
    rng = random.Random(seed)
    if method == "empty":
        preds = [[] for _ in rows]
    elif method == "random":
        preds = [[rng.choice(pools[r["paper_id"]]).id] for r in rows]
    else:
        ranked = [order(scores[r["qa_id"]], pools[r["paper_id"]]) for r in rows]
        tops = np.array([scores[r["qa_id"]].max() for r in rows])
        fid = np.array([fold[r["paper_id"]] for r in rows])
        for f in range(n_folds):
            tr, te = np.where(fid != f)[0], np.where(fid == f)[0]
            params = fit([ranked[i] for i in tr], tops[tr], [golds[i] for i in tr], empty)
            for i, p in zip(te, predict([ranked[i] for i in te], tops[te], params)):
                preds[i] = p
    return summarise(preds, golds, empty), preds
