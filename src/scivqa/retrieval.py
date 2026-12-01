"""Frozen scorers: every method returns {qa_id: np.ndarray of scores aligned with the paper's pool}.
Scorers use no labels, so they are fold-independent; only the abstain threshold and k are fitted in CV."""
import math
import os
import re
from collections import Counter

import numpy as np

DEVICE = os.environ.get("SCIVQA_DEVICE", "mps")  # mps on the Mac, cuda on Kaggle
TOK = re.compile(r"[a-z0-9]+")


def tokens(s):
    return TOK.findall(s.lower())


def bm25_scores(rows, pools, k1=1.5, b=0.75):
    """BM25 of question vs item text; IDF and avgdl from the pools of the given rows' papers."""
    docs = [tokens(i.text) for p in {r["paper_id"] for r in rows} for i in pools[p]]
    df = Counter(t for d in docs for t in set(d))
    n, avg = len(docs), sum(map(len, docs)) / len(docs)
    idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}
    cache, out = {}, {}
    for r in rows:
        p = r["paper_id"]
        cache.setdefault(p, [Counter(tokens(i.text)) for i in pools[p]])
        q = set(tokens(r["question"]))
        out[r["qa_id"]] = np.array([
            sum(idf.get(t, 0) * c[t] * (k1 + 1) / (c[t] + k1 * (1 - b + b * sum(c.values()) / avg)) for t in q if t in c)
            for c in cache[p]])
    return out


DENSE = {  # name -> (hf id, query prefix, passage prefix)
    "bge": ("BAAI/bge-small-en-v1.5", "Represent this sentence for searching relevant passages: ", ""),
    "e5": ("intfloat/e5-small-v2", "query: ", "passage: "),
}


def dense_scores(rows, pools, name, max_len=256):
    from sentence_transformers import SentenceTransformer
    hf, qp, pp = DENSE[name]
    m = SentenceTransformer(hf, device=DEVICE)
    m.max_seq_length = max_len
    enc = lambda t: m.encode(t, batch_size=64, normalize_embeddings=True, show_progress_bar=False)
    papers = sorted({r["paper_id"] for r in rows})
    emb = {}
    flat = [(p, i) for p in papers for i in range(len(pools[p]))]
    E = enc([pp + (pools[p][i].text or pools[p][i].id) for p, i in flat])
    for (p, i), e in zip(flat, E):
        emb.setdefault(p, []).append(e)
    Q = enc([qp + r["question"] for r in rows])
    return {r["qa_id"]: np.stack(emb[r["paper_id"]]) @ q for r, q in zip(rows, Q)}


def _z(x):
    return (x - x.mean()) / (x.std() + 1e-9) if len(x) > 1 else np.zeros_like(x)


def clip_fusion(rows, pools, base, split="train", root=None, w=0.5):
    """Frozen CLIP ViT-B/32 question-to-image similarity, z-scored over the paper's images and added
    (weight w) to the z-scored text score of image items. Paragraph items keep the z-scored text score."""
    import io
    import zipfile

    import torch
    from PIL import Image
    from transformers import CLIPModel, CLIPProcessor
    from .data import DATA
    mid = "openai/clip-vit-base-patch32"
    model, proc = CLIPModel.from_pretrained(mid).to(DEVICE).eval(), CLIPProcessor.from_pretrained(mid)
    z = zipfile.ZipFile(f"{root or DATA}/{split}/images.zip")
    names = set(z.namelist())
    iemb = {}
    with torch.no_grad():
        for p in sorted({r["paper_id"] for r in rows}):
            ims = [i for i in pools[p] if i.kind == "image"]
            pil = []
            for i in ims:
                path = f"images/{p}/{i.image_file}"
                pil.append(Image.open(io.BytesIO(z.read(path))).convert("RGB") if path in names else Image.new("RGB", (32, 32)))
            if pil:
                x = proc(images=pil, return_tensors="pt").to(DEVICE)
                e = model.get_image_features(**x)
                iemb[p] = torch.nn.functional.normalize(e, dim=-1).cpu().numpy()
        out = {}
        for r in rows:
            p, s = r["paper_id"], _z(base[r["qa_id"]].copy())
            n_img = sum(i.kind == "image" for i in pools[p])
            if n_img > 1:
                x = proc(text=[r["question"]], return_tensors="pt", padding=True, truncation=True, max_length=77).to(DEVICE)
                t = torch.nn.functional.normalize(model.get_text_features(**x), dim=-1).cpu().numpy()[0]
                c = _z(iemb[p] @ t)
                s[:n_img] += w * c  # images come first in the pool
            out[r["qa_id"]] = s
    return out
