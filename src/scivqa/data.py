"""Loader for SciVQA-2027: QA rows, per-paper candidate pool (images + paragraphs), gold evidence."""
import glob
import json
import os
from dataclasses import dataclass

DATA = os.environ.get("SCIVQA_DATA", "data/SciVQA-2027/data")


@dataclass
class Item:
    id: str
    kind: str  # "image" | "paragraph"
    text: str  # caption or paragraph text
    image_file: str = ""


def _paragraphs(sections):
    for s in sections:
        for c in s["content"]:
            yield Item(c["id"], "paragraph", c["paragraph"])
        yield from _paragraphs(s.get("subsections", []))


def load_pool(paper_id, split="train", root=DATA):
    """Candidate pool of one paper: images (caption as text) then paragraphs."""
    c = json.load(open(f"{root}/{split}/context/{paper_id}.json"))
    imgs = [Item(i["image_id"], "image", i["caption"] or "", i["image_file"]) for i in c["images"]]
    return imgs + list(_paragraphs(c["text"]["sections"]))


def load_qa(split="train", root=DATA):
    """QA rows; test rows carry no labels (gold = None). Test must never be used to fit or tune."""
    path = glob.glob(f"{root}/{split}/{split}_main_data_*.json")[0]
    rows = json.load(open(path))
    for r in rows:
        r["gold"] = (set(r["paragraph_ids"]) | set(r["image_ids"])) if split == "train" else None
    return rows


def load_all(split="train", root=DATA):
    qa = load_qa(split, root)
    pools = {p: load_pool(p, split, root) for p in sorted({r["paper_id"] for r in qa})}
    return qa, pools
