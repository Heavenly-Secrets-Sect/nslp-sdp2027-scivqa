# SciVQA 2027: vấn đề, luật chơi, yêu cầu và kiến trúc model

> Status: DRAFT (2026-12-04). Nguồn: trang task 2027, dataset card `katebor/SciVQA-2027`, SciVQA 2025 overview (SDP 2025) và 3 system paper năm 2025: Hamburg / "florian", Infyn (arXiv 2507.06183), Coling-UniA (arXiv 2507.02357). Năm 2025 là bài toán khác (chỉ hỏi đáp trên một hình), nên các bài học chủ yếu áp dụng cho subtask 2.

## 1. Vấn đề cần giải

### Bài toán 2027
Hỏi đáp trên **toàn bộ bài báo khoa học** (CS và ngôn ngữ học tính toán), gồm hình, bảng và đoạn văn.
- **Subtask 1, evidence retrieval:** với một bài báo và một câu hỏi, chọn ra các hình, bảng và/hoặc đoạn văn chứa bằng chứng.
- **Subtask 2, answer generation:** sinh câu trả lời.
- Được tham gia một hoặc cả hai subtask.

### Loại câu hỏi
| Loại | Ý nghĩa | Dạng đáp án |
|---|---|---|
| Infinite | Câu trả lời mở | Văn bản ngắn |
| Finite binary | Có/không | Yes / No |
| Finite non-binary | Chọn trong 4 phương án A-D (có thể nhiều đáp án) | Chữ cái |
| Unanswerable | Không thể trả lời từ dữ liệu | Chuỗi cố định "It is not possible to answer this question based only on the provided data." và **danh sách bằng chứng rỗng** |

### Dữ liệu 2027
- **Quy mô:** 375 bài, 1,500 cặp QA gán nhãn tay.
  - Train: 263 bài / 1,052 QA. Test: 112 bài / 448 QA (không có nhãn).
- **Ngữ cảnh mỗi bài:** các section gồm đoạn văn, ảnh (bảng, hình) kèm caption.
- **Thống kê train:**
  - 25% câu không có bằng chứng; 50% có đúng 1 ảnh; 24% có 2 ảnh.
  - 64% bằng chứng là ảnh. Ảnh nhỏ (trung vị 633×304 px).

### Khác biệt so với 2025
- **2025:** 3,000 hình từ ACL-Fig và SciGraphQA, 7 câu hỏi mỗi hình, 21,000 QA.
  - QA do Gemini-1.5-Flash sinh, người kiểm duyệt (sửa khoảng 67%). Mỗi mục chỉ một người duyệt, không có số đo đồng thuận.
  - Chỉ có bước trả lời, không có retrieval.
- **2027:** nhỏ hơn nhiều (1,500 QA), gán nhãn tay, phải **tự tìm bằng chứng** trong cả bài báo.

## 2. Luật chơi
- **Model:** khuyến khích mã nguồn mở, cho phép model đóng.
- **Dữ liệu test:** **không được dùng** để train hay validate.
- **Mã nguồn:** workflow, code và phần trình bày được công bố mã nguồn mở.
- **Đăng ký:** Codabench 18752, cần BTC duyệt.
  - Testing phase đóng **04/01/2027 06:59 GMT+7** (theo Codabench API).
  - Định dạng file nộp chỉ xem được sau khi được duyệt.

## 3. Yêu cầu chấm điểm
- **Subtask 1:** precision, recall, F1 cả macro và micro; xếp hạng theo macro-F1.
  - **Macro:** tính F1 cho từng câu hỏi rồi lấy trung bình. Mỗi câu nặng như nhau.
  - **Micro:** gộp mọi bằng chứng của mọi câu rồi mới tính. Câu có nhiều bằng chứng nặng hơn.
  - **Chưa rõ:** câu không có bằng chứng mà hệ thống cũng trả rỗng thì tính 1 hay 0. Chiếm 25% câu, và thứ hạng các baseline trong repo đảo chiều theo luật này.
- **Subtask 2:** metric tùy loại câu hỏi.
  - ROUGE-L và BERTScore cho câu infinite.
  - Exact match cho binary và unanswerable.
  - F1 cho non-binary.
  - Cách xếp hạng cuối: chưa công bố.
- **2025 (tham khảo):** điểm là trung bình F1 của ROUGE-1, ROUGE-L và BERTScore.

## 4. Kiến trúc model đã công bố (SciVQA 2025)

### Baseline chính thức 2025
- **Cách làm:** GPT-4.1-mini với role prompting và 5 ví dụ few-shot chọn động theo loại câu hỏi và loại hình. Câu unanswerable dùng 2 ví dụ unanswerable + 3 ví dụ ngẫu nhiên.
- **Điểm:** 0.7957 (con người đạt 0.8801).
- **Lỗi của baseline:** suy luận thuộc tính hình ảnh 37.1%, định dạng số 20.9%, trích chữ 13%. Vẫn trả lời 202 câu unanswerable.

### Bảng xếp hạng 2025 (7 đội nộp)
| Hạng | Đội | Kiến trúc | Điểm |
|---|---|---|---|
| 1 | ExpertNeurons | InternVL3-14B + LoRA; truy xuất ngữ cảnh bài báo (RAVQA); làm nét ảnh Lanczos; thêm 2,500 mẫu ChartQA | 0.8647 |
| 2 | THAii_LAB | Qwen2.5-VL 7B/72B + LoRA, chain-of-thought | 0.8543 |
| 3 | Coling-UniA | InternVL3-78B + Pixtral-Large, không fine-tune; few-shot truy xuất theo độ tương đồng; chọn đáp án theo độ tự tin | 0.8512 |
| 4 | Hamburg ("florian") | Qwen2.5-VL-32B + LoRA | 0.8361 |
| 5 | Infyn | InternVL3-8B, Qwen2.5-VL-7B, Phi-4-MM...; ensemble theo loại hình | 0.8161 |

### Chi tiết các hệ thống tham khảo được
- **Hamburg:** fine-tune Qwen2.5-VL bằng LoRA.
  - Model tải 8-bit; LoRA rank 64, alpha 128, dropout 0.2; lr 2e-4; 2 epoch; train trên 15K câu.
  - Zero-shot 0.52-0.60, sau LoRA 0.81-0.84.
  - Lý do zero-shot kém: model 32B trả lời dài trung bình 352 ký tự trong khi đáp án gold chỉ 14 ký tự.
  - Thêm dữ liệu ngoài (SpiQA, ArXivQA) lại **làm giảm** điểm.
- **Coling-UniA:** không fine-tune; dùng model rất lớn (khoảng 3,600 GPU-h trên A100-80GB).
  - Độ tự tin = exp(trung bình log-probability của token). Câu có độ tự tin ≥ 0.9 (khoảng một nửa) được nhận ngay; phần còn lại định tuyến theo loại câu hỏi.
  - Few-shot gồm 1 ví dụ trả lời được + 1 ví dụ unanswerable giúp nhận diện unanswerable với precision khoảng 94%.
- **Infyn:** InternVL3-8B tốt nhất trong nhóm model khoảng 7-8B (R1-F1 0.740).
  - Prompt có caption, loại hình, loại câu hỏi và chain-of-thought hai bước ("rethink").
  - Chỉ đổi prompt đã nâng điểm từ 0.18 lên 0.70.

## 5. Bài học cho 2027
- **Subtask 1 là phần mới**, chưa có hệ thống tham khảo. C0 của repo cho thấy:
  - Quyết định có trả bằng chứng hay không (abstain) chi phối điểm.
  - Ghép ảnh (CLIP) giúp ở câu trả lời được.
  - Ý tưởng "độ tự tin" của Coling-UniA có thể chuyển thành abstain gate.
- **Subtask 2:**
  - **Prompt và định dạng:** prompt rõ ràng, ép câu trả lời ngắn đúng định dạng (chữ cái, Yes/No, chuỗi unanswerable cố định) mang lại nhiều điểm nhất.
  - **Model:** họ InternVL3 và Qwen2.5-VL ở cỡ 7-8B là lựa chọn khả thi trên GPU T4.
  - **LoRA:** hiệu quả nhưng dữ liệu 2027 chỉ 1,052 QA, ít hơn 2025 hơn 14 lần, nên rủi ro overfit.
  - **Thêm dữ liệu:** dữ liệu 2025 (cùng lĩnh vực) có thể giúp, nhưng phải kiểm tra trùng bài với test 2027.
- **Câu infinite liên quan hình ảnh là khó nhất:** đọc giá trị trên trục và màu sắc. Ảnh 2027 lại nhỏ, nên cân nhắc phóng to hoặc làm nét (ExpertNeurons dùng Lanczos).
- **Câu unanswerable:**
  - Model dễ trả lời bừa (baseline 2025), hoặc ngược lại gán unanswerable quá nhiều (Hamburg 7B one-shot gán hơn 2,200/4,200 câu).
  - Nên quyết định unanswerable từ subtask 1 (không tìm thấy bằng chứng), không để model sinh câu tự quyết.
- **Rủi ro:**
  - Qwen2.5-VL dùng fp16 trên T4 dễ tràn số.
  - Gold 2025 có khoảng 2.6% đáp án sai; 2027 có thể tương tự.
  - Cách xếp hạng subtask 2 chưa công bố.
