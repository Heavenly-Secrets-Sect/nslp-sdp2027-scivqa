"""Subtask 2 per-type scoring SKELETON (not wired to any model). Per the task page: infinite ->
ROUGE-L and BERTScore F1; binary and unanswerable -> exact match; non-binary -> F1. UNVERIFIED details:
exact normalisation, ROUGE variant (stemming), BERTScore model, and how F1 treats multi-letter answers
(here: set F1 over letters per question). The final ranking rule is TBA."""
import re


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", "", str(s).lower())).strip()


def exact_match(pred, gold):
    return float(norm(pred) == norm(gold))


def rouge_l(pred, gold):
    """ROUGE-L F1 over whitespace tokens (own LCS, no stemming)."""
    a, b = norm(pred).split(), norm(gold).split()
    if not a or not b:
        return float(a == b)
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[j]))
        prev = cur
    lcs = prev[-1]
    if not lcs:
        return 0.0
    p, r = lcs / len(a), lcs / len(b)
    return 2 * p * r / (p + r)


def letters(s):
    return set(re.findall(r"\b[A-D]\b", str(s).upper()))


def set_f1(pred, gold):
    a, b = letters(pred), letters(gold)
    tp = len(a & b)
    if not tp:
        return float(not a and not b)
    p, r = tp / len(a), tp / len(b)
    return 2 * p * r / (p + r)


def answer_kind(qa_pair_type, unanswerable):
    if unanswerable:
        return "unanswerable"
    return {"finite binary": "binary", "finite non-binary": "non-binary"}.get(qa_pair_type, "infinite")


def score_answers(preds, golds, rows, bertscore=None):
    """rows: QA dicts (qa_pair_type, unanswerable). bertscore: optional callable(preds, golds)->list of
    F1 (e.g. wrapping bert_score.score); infinite BERTScore is omitted when None. Returns mean per type."""
    by = {}
    for p, g, r in zip(preds, golds, rows):
        by.setdefault(answer_kind(r["qa_pair_type"], r["unanswerable"]), []).append((p, g))
    out = {}
    for kind, pg in by.items():
        mean = lambda xs: sum(xs) / len(xs)
        if kind in ("binary", "unanswerable"):
            out[kind] = {"em": mean([exact_match(p, g) for p, g in pg])}
        elif kind == "non-binary":
            out[kind] = {"f1": mean([set_f1(p, g) for p, g in pg])}
        else:
            out[kind] = {"rougeL": mean([rouge_l(p, g) for p, g in pg])}
            if bertscore:
                out[kind]["bertscore_f1"] = mean(bertscore([p for p, _ in pg], [g for _, g in pg]))
        out[kind]["n"] = len(pg)
    return out
