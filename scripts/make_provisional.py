"""PROVISIONAL submission writer for subtask 1 (BM25 + abstain). The real format is UNKNOWN until the
Codabench registration is approved; this JSONL ({qa_id, evidence_ids, format}) is a placeholder, not a
claim about the official format. (tau, k) are fitted on ALL train rows; test rows are only scored
(no labels exist, none are used). Usage: PYTHONPATH=src python scripts/make_provisional.py"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, "src")
from scivqa import retrieval  # noqa: E402
from scivqa.cv import fit, order, predict  # noqa: E402
from scivqa.data import load_all  # noqa: E402

rows, pools = load_all("train")
sc = retrieval.bm25_scores(rows, pools)
rk = [order(sc[r["qa_id"]], pools[r["paper_id"]]) for r in rows]
tops = np.array([sc[r["qa_id"]].max() for r in rows])
params = fit(rk, tops, [sorted(r["gold"]) for r in rows], "one")
trows, tpools = load_all("test")
tsc = retrieval.bm25_scores(trows, tpools)
trk = [order(tsc[r["qa_id"]], tpools[r["paper_id"]]) for r in trows]
ttops = np.array([tsc[r["qa_id"]].max() for r in trows])
os.makedirs("outputs", exist_ok=True)
with open("outputs/provisional_subtask1.jsonl", "w") as f:
    for r, p in zip(trows, predict(trk, ttops, params)):
        f.write(json.dumps({"qa_id": r["qa_id"], "evidence_ids": p, "format": "PROVISIONAL"}) + "\n")
print("tau,k =", params, "rows", len(trows))
