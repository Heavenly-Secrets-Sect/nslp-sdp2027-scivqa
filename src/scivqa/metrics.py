"""Evidence-retrieval scorer (subtask 1): precision/recall/F1, macro and micro.

Macro = mean of per-question P, R, F1 (F1 per question, then averaged). UNVERIFIED: the task page does
not say how macro-F1 treats an empty prediction against empty gold, nor whether macro-F1 is the mean of
per-question F1 or the F1 of macro P and R. `empty` flag: "one" (both empty -> P=R=F1=1, default),
"zero" (both empty -> 0), "skip" (such questions are dropped). Empty pred vs non-empty gold is always 0.
"""


def prf(pred, gold, empty="one"):
    """Per-question (P, R, F1, tp, n_pred, n_gold); None when the question is skipped."""
    pred, gold = set(pred), set(gold)
    if not pred and not gold:
        if empty == "skip":
            return None
        v = 1.0 if empty == "one" else 0.0
        return v, v, v, 0, 0, 0
    tp = len(pred & gold)
    p = tp / len(pred) if pred else 0.0
    r = tp / len(gold) if gold else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f, tp, len(pred), len(gold)


def evidence_scores(preds, golds, empty="one"):
    """preds, golds: lists of id collections (aligned). Returns dict with macro_/micro_ P, R, F1 and n."""
    rows = [x for x in (prf(p, g, empty) for p, g in zip(preds, golds)) if x is not None]
    n = len(rows)
    out = {"n": n}
    for k, name in enumerate(("p", "r", "f1")):
        out[f"macro_{name}"] = sum(x[k] for x in rows) / n if n else 0.0
    tp, npred, ngold = (sum(x[i] for x in rows) for i in (3, 4, 5))
    p = tp / npred if npred else 0.0
    r = tp / ngold if ngold else 0.0
    out.update(micro_p=p, micro_r=r, micro_f1=2 * p * r / (p + r) if p + r else 0.0)
    return out
