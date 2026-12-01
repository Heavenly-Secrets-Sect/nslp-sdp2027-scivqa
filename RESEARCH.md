# RESEARCH: nslp-sdp2027-scivqa
Last updated: 2026-12-02. Not imported by CLAUDE.md (long): read it when planning a cycle. Items marked [U] are unverified.

## Verified data facts (local JSON, 2026-12-02)
- Test JSON (448 rows) has no answers, evidence or unanswerable flags. Train: 1,052 rows, exactly 4 questions for each of the 263 papers; fields qa_id, paper_id, qa_pair_type, question, answer, answer_options (A-D), paragraph_ids, span_ids, image_ids, evidence_type, unanswerable. Context per paper: sections of paragraphs and images with captions; candidate pool per paper (train) mean 11.2 images (max 37) and 37.2 paragraphs (max 161). Image ids: 1,241 Tables, 853 Figures, 498 "main.*"; a random image pick hits the gold image ~11%.
- Evidence per question: 25% have NO evidence (the 263 unanswerable questions, fixed answer sentence, 186 infinite + 77 binary), 50% one image, 24% two images; 48% of questions have no paragraph; 64% of evidence items are images, 36% paragraphs. QA types: infinite 449, binary 340 (144 No, 119 Yes, 77 unanswerable), non-binary 263; 29 multi-letter answers. Test: infinite 190, binary 146, non-binary 112. Images are small (median 633x304 px).
- Codabench 18752: approval required; testing phase 1 Dec 20:00 to 5 Jan 06:59 (GMT+7); retrieval ranked by macro-F1; answer-generation ranking rule TBA; do not use test data for training or validation; open-source encouraged, closed allowed; workflow, code and presentations are released as open source.
- Unknown: how macro-F1 scores an empty prediction against empty gold (25% of questions).
## Prior work
SciVQA 2025 overview (aclanthology.org/2025.sdp-1.18; 7 teams submitted, best avg F1 ~0.86); system papers arxiv 2507.06183 (InternVL3-8B alone beat the ensemble), aclanthology.org/2025.sdp-1.19 (Qwen2.5-VL 7B/32B fine-tuned), arxiv 2507.02357 (few-shot retrieval + confidence ensemble, 3rd). ColPali (arxiv 2407.01449), ColQwen2.5 (huggingface.co/vidore/colqwen2.5-v0.2), ViDoRAG (arxiv 2502.18017).
## Candidate methods (estimates on 2xT4)
Subtask 1: (1) BM25/bge-m3 over captions and paragraphs with a per-question abstain threshold (~2 GPU-h, backup); (2) zero-shot ColQwen2.5 + text fusion (~5 GPU-h; built for page images, risky for small tables); (3) fine-tuned cross-encoder with a no-evidence class (~15 GPU-h); (4) multi-hop retrieval (rewrite the query after the first hit, ~20 GPU-h).
Subtask 2: (1) zero-shot Qwen2.5-VL-7B or InternVL3-8B with retrieved evidence and type-specific prompts (5-8 GPU-h); (2) an unanswerable gate from retrieval confidence (cheap, ~3 GPU-h, 25% of questions); (3) LoRA on 1,052 QA (+ 2025 data), ~30 GPU-h.
## First cycle and kill criterion
Subtask 1: text retrieval + visual retrieval fusion + abstain threshold; GroupKFold by paper_id (5 folds over 263 papers), threshold tuned inside the training folds; report macro-F1 split into answerable and unanswerable. Kill the visual retriever if fusion gains less than 3 F1 points over BM25. 50-item feasibility check of a 7B VLM on 2xT4 (fp16 split vs 4-bit AWQ, images capped at 1,280 px; pass = no NaNs, under 10 s per question, no OOM) before committing to subtask 2.
## Risks
fp16 overflow of Qwen2.5-VL on T4; Phi-4-MM may need FlashAttention; submission format unknown until approval; 2025 had only 7 submitting teams.
