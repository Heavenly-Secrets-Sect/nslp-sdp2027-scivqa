# PROTOCOL: nslp-sdp2027-scivqa
Version: v1 (set at Khởi động; bump to v2 at Chốt). Frozen: 2026-12-02, commit 94831dd (scorer + CV code).

## Frozen evaluation protocol (changes go in the log below, never silently)
- Primary metric and tie-break: subtask 1 macro-F1 (mean of per-question F1 over retrieved images and paragraphs, `src/scivqa/metrics.py`); tie-break micro-F1. Empty prediction vs empty gold is UNVERIFIED: default `empty=one` (counts as 1), sensitivity always reported with `empty=zero`; if the two disagree on a ranking, the decision waits for the official rule. Subtask 2 not frozen (ranking TBA).
- Selection data and grouping: train split only (263 papers, 1,052 QA); grouped by paper_id, 5 folds (seeded shuffle of papers, round-robin). Abstain threshold and k are fitted inside the training folds only. The test split (no labels) is never used for training, validation or tuning.
- Dev use: repeated grouped CV on train+dev for selection; the official dev is a second check only (no official dev exists; only the train split is labelled, so the second check is n/a for now).
- Seeds: exploration 3 (42, 123, 2024: they change the fold assignment and the random baseline only; the scorers are deterministic); candidates 5 (42, 123, 2024, 7, 99). Same seeds for every compared arm.
- Selection rule: adopt a change only if the mean gain exceeds 1 SD of the reference AND the paired CI excludes 0, on grouped CV and on official dev, same direction.
- Variant budget before Chốt: 8 (count every variant tried, failures included). Used 7 in C0 (empty, random, bm25, bge, e5, bge+clip, bm25+clip).
- Confirmatory hypotheses (at most 3): none yet (C0 is exploratory; no p-values).
- Final-submission rule: the system with the highest mean grouped-CV macro-F1 (empty policy as ruled officially, ties by micro-F1) among systems that satisfy the selection rule, chosen on train CV only, fixed before any test score is seen; refit on all 263 papers.
- Official submission limits for this task: UNVERIFIED (readable only after registration is approved).
- Exploratory work is labelled exploratory and gets no p-values. Never use a leaderboard as a dev set.

## Change log (append only)
| Date | What changed | Why | Had results been seen? | Effect on conclusions |
|---|---|---|---|---|
| 2026-12-02 | Filled the empty fields | Start of C0 | No | none |
