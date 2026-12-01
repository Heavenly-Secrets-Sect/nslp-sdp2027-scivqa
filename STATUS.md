# STATUS: nslp-sdp2027-scivqa
Last updated: 2026-12-02. Update this file at the end of every working session. Research details: RESEARCH.md.

## Task
- NSLP-SDP 2027 SciVQA (subtask 1 first): https://nfdi4ds.github.io/nslp-sdp-2027/docs/scivqa_shared_task.html
- Platform: Codabench 18752: registration REQUIRES organizer approval (stays pending). Testing phase active from 1 Dec 20:00 to 5 Jan 06:59 (GMT+7).
- Data: HF katebor/SciVQA-2027 (public, ~0.46 GB, license "other"); local copy in data/SciVQA-2027 (gitignored). 375 papers, 1,500 QA pairs, 4,306 images, 25,795 paragraphs; train 263 papers / 1,052 QA, test 112 papers / 448 QA. QA types: open-ended and unanswerable; infinite, binary, non-binary (four options).
- Metric: Evidence retrieval: precision/recall/F1 macro and micro, ranked by macro-F1. Answer generation by QA type: ROUGE-L and BERTScore F1 (infinite), exact match (binary, unanswerable), F1 (non-binary); final ranking for answer generation is TBA.
- Rules: Open-source models encouraged, closed-source allowed; do not use test data for training or validation; the workflow, code and presentations are released as open source.
- Dates: System 4 Jan 2027; paper 11 Jan; notification 8 Feb; camera-ready 16 Feb. Double-blind.

## Current state
- Phase: Khởi động (baseline pipeline done on the Mac; registration still pending)
- Built: loader, evidence scorer (macro/micro, flag for empty/empty), subtask 2 scoring skeleton, grouped-CV baselines, designed (not run) `baseline` Kaggle stage, VLM check plan (README). Cycle C0 recorded in cycles.md, 105 rows in runs.csv.
- Numbers (C0, grouped CV, 3 seeds, empty/empty = 1 UNVERIFIED), macro-F1 all / answerable / unanswerable: empty .250/.000/1.000; random .015/.020/.000; BM25 .432/.371/.613; bge-small .304/.320/.256; e5-small .287/.292/.271; bge+CLIP .384/.372/.422; BM25+CLIP .407/.415/.380. SciVQA 2025 (different task): best average F1 ~0.86.

## Next step
- Register and read the Submission tab (format, empty/empty rule, limits). Cycle C1 (local, no GPU): decouple the abstain gate from the ranker (BM25 raw top score or a small classifier on score features) with BM25+CLIP ranking. Then, with approval, a Kaggle round for the 50-item VLM check and a ColQwen2.5 variant.

## Open questions and unverified items
- Submission file format (read the Submission tab after login); ranking rule for answer generation (TBA); whether the HF test split has labels (local test JSON has none); macro-F1 treatment of empty prediction vs empty gold, and whether macro-F1 is the mean of per-question F1 (our choice) or F1 of macro P and R.
