#!/usr/bin/env bash
# One Kaggle session. Contract: resume-safe, exactly one zip in $CI_OUTPUT_DIR, non-zero exit on failure.
# Launcher clones the repo into /kaggle/temp/repo; nothing is installed yet.
set -euo pipefail
SESSION="${1:?session}"
STAGE="${STAGE:-smoke}"
OUT="${CI_OUTPUT_DIR:-/kaggle/working}"
WORK="${CI_WORK_DIR:-/kaggle/temp/work}"
mkdir -p "$OUT" "$WORK"

nvidia-smi -L | grep -q GPU || { echo "no GPU" >&2; exit 2; }

case "$STAGE" in
  smoke)
    nvidia-smi > "$WORK/gpu.txt"
    echo "session=$SESSION stage=$STAGE sha=${CI_SHA:-unknown}" > "$WORK/info.txt"
    ;;
  baseline)
    # DESIGNED, NOT RUN. Subtask 1 grouped-CV baselines on the train split (no test data).
    # Resume-safe: finished methods leave $WORK/done_<method>; a rerun skips them and re-zips.
    # Needs the dataset at $SCIVQA_DATA (default data/SciVQA-2027/data); fetch with the HF hub
    # (katebor/SciVQA-2027) into $DATA_DIR if absent. Any failing method aborts (set -e).
    REPO="$(cd "$(dirname "$0")" && pwd)"
    pip install -q -r "$REPO/requirements.txt"
    DATA_DIR="$(dirname "$WORK")/scivqa_data"  # outside $WORK so the zip stays small
    export SCIVQA_DATA="${SCIVQA_DATA:-$DATA_DIR/SciVQA-2027/data}"
    [ -d "$SCIVQA_DATA" ] || python -c "from huggingface_hub import snapshot_download as d; d('katebor/SciVQA-2027', repo_type='dataset', local_dir='$DATA_DIR/SciVQA-2027')"
    cd "$REPO"
    for m in empty random bm25 bge e5 bge+clip bm25+clip; do
      [ -f "$WORK/done_$m" ] && continue
      PYTHONPATH=src python scripts/run_baseline.py --methods "$m" --device cuda --out "$WORK/cv_$m.json"
      touch "$WORK/done_$m"
    done
    ;;
  vlm_check)
    # DESIGNED, NOT WRITTEN: 50-item VLM feasibility check, see README "VLM feasibility plan".
    echo "vlm_check not implemented yet" >&2; exit 4 ;;
  *)
    echo "unknown STAGE=$STAGE" >&2; exit 3 ;;
esac

( cd "$WORK" && rm -f "$OUT/${STAGE}_s${SESSION}.zip" && zip -qr "$OUT/${STAGE}_s${SESSION}.zip" . )
ls -l "$OUT"
