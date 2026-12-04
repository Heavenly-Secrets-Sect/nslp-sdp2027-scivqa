# Learning plan: SciVQA 2027

> Status: DRAFT (2026-12-04). Kế hoạch tìm hiểu kiến thức **trước khi bắt đầu thí nghiệm**. Thời gian còn lại đến hạn nộp hệ thống (04/01/2027) khoảng 4 tuần, nên plan gói trong **5 ngày** (khoảng 3-4 giờ mỗi ngày); phần "đọc thêm" chỉ làm khi còn thời gian. Đọc kèm `task-rules-architecture.md`, `data.md`, `codabench.md` trong cùng thư mục.

## Cách dùng
- Mỗi chủ đề có: **kiến thức cần nắm**, **tài liệu**, **tự kiểm tra** (trả lời được thì qua), **đầu ra** (ghi chú hoặc notebook nhỏ).
- Tick `[x]` khi xong. Ghi câu hỏi chưa giải được vào mục "Câu hỏi mở" cuối file.
- Không chạy train trên máy cá nhân; thí nghiệm thật làm theo `PROTOCOL.md` và Kaggle runbook của repo.

## Ngày 0: kiến thức nền chung (bỏ qua nếu đã vững)
- [ ] **Transformer encoder và fine-tune** (BERT, DeBERTa): tokenization, `[CLS]`, fine-tune cho phân loại và gán nhãn token.
  - Tài liệu: Hugging Face LLM/NLP Course, chương 1-3 và 7 (https://huggingface.co/learn/llm-course); Devlin et al. 2019 (BERT, arXiv 1810.04805).
  - Tự kiểm tra: khác nhau giữa bi-encoder và cross-encoder; vì sao cần `offset_mapping` khi gán nhãn token.
- [ ] **Đánh giá thực nghiệm đúng cách:** precision/recall/F1, macro vs micro, grouped cross-validation (nhóm theo tài liệu hoặc claim để tránh rò rỉ), nhiều seed, khoảng tin cậy.
  - Tài liệu: `PROTOCOL.md` của repo; scikit-learn `GroupKFold` docs.
  - Tự kiểm tra: vì sao không chia fold theo dòng; vì sao không dùng leaderboard làm dev set.
- [ ] **LoRA / QLoRA và chạy model lớn trên GPU nhỏ** (2× T4, 16 GB mỗi cái): 4-bit, fp16 vs bf16 (T4 không hỗ trợ bf16), gradient accumulation.
  - Tài liệu: Hu et al. 2021 (LoRA, arXiv 2106.09685); Dettmers et al. 2023 (QLoRA, arXiv 2305.14314); PEFT docs.
  - Tự kiểm tra: ước lượng VRAM cho model 7B ở fp16 và 4-bit.

## Ngày 1: Retrieval cho tài liệu nhiều phương thức
- [ ] **Text retrieval cơ bản:** BM25, dense (bge, e5) trên caption và đoạn văn; vì sao BM25 thắng dense nhỏ ở C0 (caption nhiều số).
  - Tài liệu: Robertson & Zaragoza 2009 (BM25); Sentence-Transformers docs.
- [ ] **Metric retrieval theo câu hỏi:** macro vs micro P/R/F1; câu không có bằng chứng (empty/empty).
  - Tài liệu: `src/scivqa/metrics.py`, `PROTOCOL.md`.
  - Tự kiểm tra: tính tay macro-F1 cho 3 câu, trong đó 1 câu empty/empty, theo cả hai luật.

## Ngày 2: Visual retrieval
- [ ] **CLIP và image-text retrieval:** contrastive pretraining, giới hạn với bảng và biểu đồ nhỏ.
  - Tài liệu: Radford et al. 2021 (CLIP, arXiv 2103.00020).
- [ ] **Late-interaction trên ảnh tài liệu:** ColPali / ColQwen2.5; khác gì CLIP.
  - Tài liệu: Faysse et al. 2024 (ColPali, arXiv 2407.01449); model card `vidore/colqwen2.5-v0.2`; ViDoRAG (arXiv 2502.18017).
  - Tự kiểm tra: vì sao ColPali được thiết kế cho ảnh nguyên trang, và rủi ro khi áp vào ảnh bảng nhỏ.
- [ ] **Fusion và abstain:** ghép điểm text và ảnh (z-score, RRF), ngưỡng bỏ phiếu trắng, calibration.
  - Tài liệu: Cormack et al. 2009 (RRF); Guo et al. 2017 (calibration, arXiv 1706.04599).

## Ngày 3: Vision-language models
- [ ] **Kiến trúc VLM:** vision encoder + projector + LLM; dynamic resolution; số token ảnh.
  - Tài liệu: Qwen2.5-VL technical report (arXiv 2502.13923); InternVL3 report (arXiv 2504.10479).
- [ ] **Chạy VLM 7-8B trên T4:** fp16 overflow, AWQ / bitsandbytes 4-bit, vLLM, giới hạn độ phân giải ảnh.
  - Tài liệu: vLLM docs (multimodal inputs); AutoAWQ docs.
  - Tự kiểm tra: ước lượng VRAM và thời gian cho 448 câu test.

## Ngày 4: Chart / Scientific VQA
- [ ] **Bài toán chart QA:** đọc giá trị trục, màu, chú giải; lỗi định dạng số.
  - Tài liệu: Masry et al. 2022 (ChartQA, arXiv 2203.10244); SciVQA 2025 overview (aclanthology.org/2025.sdp-1.18).
- [ ] **Hệ thống 2025:** prompt ép định dạng, few-shot có ví dụ unanswerable, confidence gating, LoRA.
  - Tài liệu: Infyn (arXiv 2507.06183); Coling-UniA (arXiv 2507.02357); Hamburg (aclanthology.org/2025.sdp-1.19); tóm tắt trong `task-rules-architecture.md`.
- [ ] **Metric sinh câu trả lời:** ROUGE-L, BERTScore, exact match, F1 non-binary.
  - Tài liệu: Lin 2004 (ROUGE); Zhang et al. 2020 (BERTScore, arXiv 1904.09675).
  - Tự kiểm tra: vì sao câu trả lời dài làm ROUGE thấp (Hamburg 32B zero-shot).

## Ngày 5: Tổng hợp
- [ ] Vẽ pipeline 2027: retrieval (text + ảnh) → abstain gate → VLM trả lời theo loại câu hỏi.
- [ ] Chạy lại `scripts/run_baseline.py` local để hiểu dữ liệu, metric và kết quả C0.
- [ ] Viết giả thuyết C1 (tách abstain gate khỏi ranker) với tiêu chí dừng.

## Đọc thêm (nếu còn thời gian)
- DocVQA (Mathew et al. 2021, arXiv 2007.00398); Phi-4-multimodal report; multi-hop retrieval.

## Câu hỏi mở (điền trong lúc học)
- 

## Đầu ra mong đợi sau 5 ngày
- Ghi chú ngắn cho từng chủ đề (có thể đặt trong thư mục này, ví dụ `notes-<chu-de>.md`).
- Trả lời được các câu "tự kiểm tra".
- Một danh sách giả thuyết cho cycle C1 (một giả thuyết, một tiêu chí dừng) để đưa vào `cycles.md` khi bắt đầu thí nghiệm.
