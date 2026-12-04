# Research draft (5W1H): SciVQA 2027

> Status: DRAFT for review (2026-12-04, updated with priorities and data check). Framework 5W1H: What, Why, Who, When, Where, How. Data availability: see `data.md` in this folder. Based on the task page, `STATUS.md`, `RESEARCH.md`, `cycles.md` (C0) and `PROTOCOL.md`. Prior-work facts come from `RESEARCH.md` and are not re-verified here. The empty-prediction vs empty-gold rule is UNVERIFIED and changes the ranking of baselines.

## Ưu tiên vấn đề (P0 = phải xử lý ngay, P1 = quyết định chất lượng, P2 = nếu còn thời gian)
| Mức | Vấn đề | Vì sao | Hành động |
|---|---|---|---|
| P0 | Hạn nộp thật là **04/01/2027 06:59 GMT+7** (Codabench API), sớm hơn 05/01 ghi trong `STATUS.md` | Lỡ hạn là mất cả task | Lấy 04/01 06:59 GMT+7 làm hạn cứng; nộp thử sớm |
| P0 | Đăng ký Codabench 18752 cần BTC duyệt | Chưa duyệt thì không biết định dạng nộp và luật empty/empty | Đăng ký ngay, theo dõi trạng thái |
| P0 | Luật empty/empty chưa biết | Thứ hạng BM25 và BM25+CLIP đảo chiều theo luật này | Đọc tab Submission/Evaluation; hỏi BTC nếu không ghi |
| P1 | Abstain gate gắn liền với ranker | Abstain quyết định phần lớn điểm (25% câu không có bằng chứng) | Cycle C1: tách gate khỏi ranker |
| P1 | VLM 7B có chạy được trên T4 không | Quyết định có làm subtask 2 hay không | Kiểm tra trên 50 câu train (stage `vlm_check`) |
| P2 | Cách xếp hạng subtask 2 chưa công bố | Khó tối ưu đúng metric | Làm subtask 1 trước, subtask 2 zero-shot |
| P2 | Dùng thêm dữ liệu SciVQA 2025 | Có thể giúp LoRA nhưng rủi ro trùng bài | Chỉ dùng sau khi kiểm tra trùng paper với test 2027 |

## WHAT: bài toán
- **Subtask 1 (evidence retrieval):** với câu hỏi về một bài báo CS/CL, chọn đúng các hình, bảng hoặc đoạn văn làm bằng chứng. Metric: precision/recall/F1 macro và micro, xếp hạng theo macro-F1.
- **Subtask 2 (answer generation):** sinh câu trả lời. Metric theo loại câu hỏi: ROUGE-L và BERTScore (infinite), exact match (binary, unanswerable), F1 (non-binary). Cách xếp hạng cuối chưa công bố.
- **Dữ liệu:** 375 bài, 1,500 cặp QA, 4,306 ảnh, 25,795 đoạn văn. Train 263 bài / 1,052 QA; test 112 bài / 448 QA (không có nhãn).
  - 25% câu hỏi không có bằng chứng (unanswerable).
  - 50% câu có đúng một ảnh làm bằng chứng, 24% có hai ảnh.
  - 64% bằng chứng là ảnh (bảng, hình), 36% là đoạn văn. Ảnh nhỏ (trung vị 633×304 px).

### Câu hỏi nghiên cứu
- **RQ1:** Tách riêng bước quyết định "có bằng chứng hay không" (abstain gate) khỏi bước xếp hạng có cải thiện macro-F1 tổng không, khi 25% câu không trả lời được?
- **RQ2:** Truy xuất bằng text (caption + đoạn văn) so với truy xuất bằng ảnh (CLIP, ColQwen2.5) và fusion: mỗi cách mạnh ở loại bằng chứng nào?
- **RQ3:** VLM 7-8B zero-shot (Qwen2.5-VL, InternVL3) chạy được trên GPU hạn chế (T4) không, và chất lượng trả lời phụ thuộc bao nhiêu vào chất lượng bằng chứng truy xuất?

## WHY: tại sao đáng làm
- Bằng chứng phần lớn là ảnh nhỏ, nhiều số liệu: thử thách thực cho retrieval đa phương thức trên tài liệu khoa học.
- Kết quả C0 cho thấy abstain quyết định thứ hạng: BM25 thắng tổng thể chủ yếu nhờ bỏ phiếu trắng đúng, nên RQ1 là đóng góp gọn và đo được rõ.
- Năm 2025 chỉ 7 đội nộp: ít cạnh tranh, dễ có vị trí tốt và có chỗ cho phân tích.
- Ứng dụng: hỏi đáp và đọc hiểu tài liệu khoa học, trích dẫn được bằng chứng.

## WHO: ai liên quan
- Ban tổ chức task: Ekaterina Borisova, Georg Rehm (DFKI). Câu hỏi qua forum Codabench 18752.
- Tham chiếu từ SciVQA 2025 (bài toán khác, best avg F1 khoảng 0.86):
  - InternVL3-8B một mình thắng ensemble.
  - Qwen2.5-VL 7B/32B fine-tune.
  - Few-shot retrieval + confidence ensemble (hạng 3).
- Retrieval tài liệu bằng ảnh: ColPali, ColQwen2.5, ViDoRAG.

## WHEN: mốc thời gian
| Mốc | Ngày |
|---|---|
| Testing phase (hạn cứng) | 01/12/2026 20:00 đến **04/01/2027 06:59** (GMT+7, theo Codabench API) |
| Nộp hệ thống | 04/01/2027 |
| Nộp paper | 11/01/2027 |
| Thông báo / camera-ready | 08/02 / 16/02/2027 |

Kế hoạch đề xuất:
- Tuần 1: C1 trên máy local (tách abstain gate); đọc tab Submission sau khi được duyệt.
- Tuần 2: kiểm tra VLM trên 50 câu, thử ColQwen2.5.
- Tuần 3: subtask 2 với bằng chứng truy xuất.
- Khoảng 24/12: đóng băng, chạy test, viết paper.

## WHERE: dữ liệu, tính toán, nộp bài
- Dữ liệu: HF `katebor/SciVQA-2027`, tải vào `data/SciVQA-2027/` (gitignored).
- Tính toán: máy local cho subtask 1 baseline; Kaggle 2×T4 cho VLM (stage `baseline` đã thiết kế, `vlm_check` mới là stub).
- Nộp: Codabench 18752 (cần BTC duyệt); paper qua OpenReview. Chi tiết dữ liệu: `data.md`.
- Luật: không dùng test để train hay validate; khuyến khích mô hình mã nguồn mở.

## HOW: phương pháp
### Hiện trạng (C0, grouped CV theo paper_id, 3 seed, empty/empty = 1)
| Phương pháp | macro-F1 tổng | answerable | unanswerable | macro-F1 nếu empty/empty = 0 |
|---|---|---|---|---|
| empty | .250 | .000 | 1.000 | .000 |
| BM25 | .432 | .371 | .613 | .279 |
| bge-small | .304 | .320 | .256 | .240 |
| bge + CLIP | .384 | .372 | .422 | .279 |
| BM25 + CLIP | .407 | .415 | .380 | .312 |

Nhận xét: CLIP fusion tăng 4.4 điểm ở câu answerable nhưng thua tổng thể vì abstain kém. Thứ tự BM25 và BM25+CLIP đảo chiều theo luật empty/empty.

### Phương pháp ứng viên (ước lượng trên 2×T4)
- **Subtask 1:**
  1. BM25 / bge-m3 trên caption + đoạn văn, ngưỡng abstain theo từng câu (khoảng 2 GPU-h).
  2. ColQwen2.5 zero-shot + fusion với text (khoảng 5 GPU-h; rủi ro với bảng nhỏ).
  3. Cross-encoder fine-tune có lớp "không có bằng chứng" (khoảng 15 GPU-h).
  4. Multi-hop retrieval: viết lại truy vấn sau lần trúng đầu (khoảng 20 GPU-h).
- **Subtask 2:**
  1. Qwen2.5-VL-7B hoặc InternVL3-8B zero-shot, prompt theo loại câu hỏi (5-8 GPU-h).
  2. Abstain gate dùng độ tin cậy của retrieval (khoảng 3 GPU-h, áp dụng cho 25% câu).
  3. LoRA trên 1,052 QA (+ dữ liệu 2025), khoảng 30 GPU-h.

### Thiết kế đánh giá (theo `PROTOCOL.md`)
- GroupKFold 5 fold theo paper_id; ngưỡng abstain và k chỉ fit trong fold train.
- Luôn báo cáo cả hai cách tính empty/empty (bằng 1 và bằng 0).
- Kill criterion: bỏ visual retriever nếu fusion tăng dưới 3 điểm F1 so với BM25.
- Kiểm tra VLM trên 50 câu train (dùng gold evidence): đạt nếu không NaN, không OOM, dưới 10 giây mỗi câu.

### Đóng góp dự kiến cho paper
- Phân tích tách bạch abstain và ranking cho evidence retrieval có câu không trả lời được.
- So sánh text, visual và fusion theo loại bằng chứng (bảng, hình, đoạn văn).

## Rủi ro và câu hỏi mở
- Định dạng nộp và luật empty/empty chưa biết cho tới khi được duyệt đăng ký.
- macro-F1 là trung bình F1 từng câu (cách repo đang tính) hay F1 của macro P và R: chưa xác minh.
- Qwen2.5-VL dùng fp16 trên T4 có thể bị tràn số; phương án dự phòng: AWQ 4-bit hoặc InternVL3-8B.
- Cách xếp hạng subtask 2 chưa công bố.
