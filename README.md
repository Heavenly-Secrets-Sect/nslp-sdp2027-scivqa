# nslp-sdp2027-scivqa

System for **NSLP-SDP 2027 Shared Task: SciVQA**.

- Task page: https://nfdi4ds.github.io/nslp-sdp-2027/docs/scivqa_shared_task.html
- Protocol, cycles and runs: see `PROTOCOL.md`, `cycles.md`, `runs.csv`
- Run on Kaggle: publish a release (pre-release = dry run only); see `kaggle-run.yml`

Task data is not in this repo. Download it from the task page into `data/` (git-ignored).

## Usage (Mac, subtask 1 baselines; train split only)
```bash
python3 -m unittest discover -s tests            # scorer tests (or: python -m pytest -q)
PYTHONPATH=src python3 scripts/run_baseline.py   # all baselines, 5-fold grouped CV x 3 seeds, ~5 min
PYTHONPATH=src python3 scripts/run_baseline.py --methods bm25 --empty zero   # empty/empty policy flag
PYTHONPATH=src python3 scripts/make_provisional.py   # outputs/provisional_subtask1.jsonl (format PROVISIONAL, not the official one)
```
Data goes in `data/SciVQA-2027/data/{train,test}/` (override with `SCIVQA_DATA`); caches in `.cache/`, results in `outputs/` (both git-ignored). Code: `src/scivqa/` (`data.py` loader, `metrics.py` evidence scorer, `qa_metrics.py` subtask 2 scoring skeleton, `retrieval.py` scorers, `cv.py` grouped CV).

## Results (C0, grouped CV by paper_id, 5 folds, mean of seeds 42/123/2024, empty/empty = 1, UNVERIFIED)
| Method | macro-F1 all | answerable | unanswerable | micro-F1 | macro-F1 if empty/empty = 0 |
|---|---|---|---|---|---|
| empty | .250 | .000 | 1.000 | .000 | .000 |
| random pick | .015 | .020 | .000 | .018 | .015 |
| BM25 | .432 | .371 | .613 | .390 | .279 |
| bge-small | .304 | .320 | .256 | .309 | .240 |
| e5-small | .287 | .292 | .271 | .287 | .219 |
| bge + CLIP | .384 | .372 | .422 | .371 | .279 |
| BM25 + CLIP | .407 | .415 | .380 | .417 | .312 |

Seeds only change the fold assignment (SD of the mean about 0.001 to 0.009), so the SD understates real uncertainty. Exploratory, no significance tests. Subtask 2: scorer skeleton only.

## Kaggle `baseline` stage (designed, not run)
`STAGE=baseline bash run_kaggle.sh <session>`: pip install, fetch the dataset from the HF hub into a sibling of `$CI_WORK_DIR`, run each method with `--device cuda`, write `done_<method>` markers (resume-safe), zip `$CI_WORK_DIR` into exactly one `$CI_OUTPUT_DIR/baseline_s<session>.zip`, non-zero exit on any failure. `kaggle-run.yml` stays on `STAGE=smoke` until the user approves a baseline round.

## VLM feasibility plan (50 items on 2xT4; not run, nothing written yet)
- Goal: decide before subtask 2 whether a 7B VLM is usable. Model: Qwen2.5-VL-7B-Instruct; compare fp16 split over 2 GPUs against 4-bit AWQ; images capped at 1,280 px longest side; greedy decoding, max 128 new tokens.
- Items: 50 train questions, stratified (about 20 infinite, 15 binary, 15 non-binary, 12 of them unanswerable), gold evidence as input (isolates the VLM from retrieval); seed 42 for the draw. Never test data.
- Pass: no NaN or inf logits, no OOM, under 10 s per question on average, and answers parse for binary and non-binary. Also log peak memory and the unanswerable-detection rate. Risk: fp16 overflow of Qwen2.5-VL on T4 (then fall back to AWQ or InternVL3-8B).
- Stage: `STAGE=vlm_check` (stub, exits 4), about 0.5 GPU-h, one session; needs approval for a Kaggle round.

