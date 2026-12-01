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
- Phase: Khởi động (not started; data downloaded)
- Not started; data downloaded and inspected (see RESEARCH.md): 25% of questions have no evidence; test has no labels. Registration needs approval.
- Numbers: SciVQA 2025 (different task): 7 teams submitted; best average F1 ~0.86.

## Next step
- Register (approval). Subtask 1 (multimodal evidence retrieval, e.g. ColQwen2.5/ColPali + BM25 fusion) first with grouped CV by paper; subtask 2 only if a 50-item Qwen2.5-VL-7B check fits 2xT4.

## Open questions and unverified items
- Submission file format (read the Submission tab after login); ranking rule for answer generation (TBA); whether the HF test split has labels.
