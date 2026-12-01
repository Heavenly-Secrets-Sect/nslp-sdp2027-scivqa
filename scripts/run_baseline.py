"""Subtask 1 baselines, grouped CV. Usage: PYTHONPATH=src python scripts/run_baseline.py [--methods ...]
Train split only; the test split is never read here. Writes outputs/baseline_cv.json (gitignored)."""
import argparse
import json
import os
import pickle
import subprocess
import sys

sys.path.insert(0, "src")
from scivqa import retrieval  # noqa: E402
from scivqa.cv import run_cv  # noqa: E402
from scivqa.data import load_all  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--methods", nargs="+", default=["empty", "random", "bm25", "bge", "e5", "bge+clip", "bm25+clip"])
ap.add_argument("--seeds", nargs="+", type=int, default=[42, 123, 2024])
ap.add_argument("--empty", default="one", choices=["one", "zero", "skip"], help="empty pred vs empty gold (UNVERIFIED)")
ap.add_argument("--device", help="mps | cuda | cpu (sets SCIVQA_DEVICE)")
ap.add_argument("--out", default="outputs/baseline_cv.json")
a = ap.parse_args()
if a.device:
    os.environ["SCIVQA_DEVICE"] = a.device

rows, pools = load_all("train")
os.makedirs(".cache", exist_ok=True)


def scores_for(m):
    path = f".cache/scores_{m}.pkl"
    if os.path.exists(path):
        return pickle.load(open(path, "rb"))
    s = (retrieval.bm25_scores(rows, pools) if m == "bm25"
         else retrieval.clip_fusion(rows, pools, scores_for(m.split("+")[0])) if m.endswith("+clip")
         else retrieval.dense_scores(rows, pools, m))
    pickle.dump(s, open(path, "wb"))
    return s


res = {"empty_policy": a.empty, "sha": subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip(), "runs": {}}
for m in a.methods:
    sc = scores_for(m) if m not in ("empty", "random") else None
    for seed in a.seeds:
        s, _ = run_cv(m, rows, pools, sc, seed, a.empty)
        res["runs"][f"{m}/{seed}"] = s
        print(f"{m:9s} seed={seed:5d} macroF1 all={s['all']['macro_f1']:.3f} ans={s['answerable']['macro_f1']:.3f} "
              f"unans={s['unanswerable']['macro_f1']:.3f} microF1={s['all']['micro_f1']:.3f} abstain={s['abstain_rate']:.2f}", flush=True)
os.makedirs(os.path.dirname(a.out), exist_ok=True)
json.dump(res, open(a.out, "w"), indent=1)
