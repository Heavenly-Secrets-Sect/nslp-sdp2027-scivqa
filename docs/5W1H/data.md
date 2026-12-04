# Data: SciVQA 2027

> Checked 2026-12-04 via the Hugging Face API and the public Codabench API. "Published" means publicly downloadable now; "N/A" means not released (yet). Nothing is downloaded into this repo (`data/` is gitignored).

## Task data (HF `katebor/SciVQA-2027`, public, not gated, license "other", last modified 2026-11-30)
| Item | Status | File(s) | Size / rows |
|---|---|---|---|
| Train QA | Published | `data/train/train_main_data_2026-11-13_09-47-25.json` | 1,052 QA over 263 papers (~0.9 MB) |
| Train image metadata | Published | `data/train/train_img_meta_2026-07-31_10-21-50.json` | ~0.4 MB |
| Train text metadata | Published | `data/train/train_text_meta_2026-07-31_10-21-50.json` | ~1.7 MB |
| Train images | Published | `data/train/images.zip` | ~287 MB |
| Train paper context | Published | `data/train/context/` | one JSON per paper |
| Test questions + context | Published (no labels) | `data/test/...` (one context JSON per paper) | 448 QA over 112 papers |
| Test labels (answers, evidence, unanswerable flag) | N/A | hidden; scored on Codabench | - |
| Official dev split | N/A | does not exist; use grouped CV by paper_id | - |

## Platform
| Item | Status | Detail |
|---|---|---|
| Codabench 18752 | Published | "SciVQA@NSLP-SDP 2027"; registration NOT auto-approved |
| Testing phase | Open | 2026-12-01 13:00 UTC → **2027-01-03 23:59 UTC (= 04/01 06:59 GMT+7)** |
| Submission format, empty/empty rule | N/A (to us) | visible only after registration approval |
| Answer-generation ranking rule | N/A | "TBA" on the task page |

Note: `STATUS.md` says the testing phase ends 5 Jan 06:59 (GMT+7); the Codabench API says 4 Jan 06:59 (GMT+7). Trust the API and treat 04/01 06:59 GMT+7 as the hard deadline.

## Related resources
| Item | Status | Note |
|---|---|---|
| SciVQA 2025 data | Published (earlier edition) | Different task setup; candidate extra training data for subtask 2 (describe in paper). Check overlap with 2027 test papers before use |
| ColQwen2.5, CLIP, Qwen2.5-VL, InternVL3 | Published | Open models on HF |

## Collection steps
1. Pull `katebor/SciVQA-2027` into `data/SciVQA-2027/` (path expected by `src/scivqa/data.py`).
2. Record the dataset revision hash in `runs.csv`.
3. Test split is never used for training, validation or tuning (task rule).
