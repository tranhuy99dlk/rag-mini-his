"""Chỉ mục trong bộ nhớ: BM25 (bm25s) + vector dày đặc tìm kiếm chính xác bằng NumPy (ADR-0001)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from src.common.config import ROOT, kho_dir
from src.common.text_norm import tokenize


def _bm25(corpus: list[list[str]], k1: float, b: float):
    import bm25s

    m = bm25s.BM25(k1=k1, b=b, method="lucene")
    m.index(corpus, show_progress=False)
    return m


class Embedder:
    """Giao diện chung: encode(texts) → ma trận đã chuẩn hóa L2."""

    def __init__(self, cfg: dict, base_url: str):
        self.provider, self.model, self.batch, self.base_url = (
            cfg["provider"],
            cfg["model"],
            cfg.get("batch", 16),
            base_url,
        )
        self._st = self._lsa = None

    @property
    def slug(self) -> str:
        return f"{self.provider}-{self.model}".replace("/", "_").replace(":", "_")

    def fit(self, texts: list[str]) -> None:
        if self.provider == "lsa":  # thay thế nhẹ để chạy thử/kiểm thử, KHÔNG phải mô hình ngữ nghĩa
            from sklearn.decomposition import TruncatedSVD
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.pipeline import make_pipeline

            self._lsa = make_pipeline(
                TfidfVectorizer(tokenizer=tokenize, token_pattern=None, lowercase=False, sublinear_tf=True),
                TruncatedSVD(min(256, max(2, len(texts) - 1)), random_state=42),
            )
            self._lsa.fit(texts)

    def encode(self, texts: list[str]) -> np.ndarray:
        if self.provider == "lsa":
            v = self._lsa.transform(texts)
        elif self.provider == "ollama":
            import httpx

            out = []
            with httpx.Client(timeout=300, trust_env=False) as c:
                for i in range(0, len(texts), self.batch):
                    r = c.post(
                        f"{self.base_url}/api/embed",
                        json={"model": self.model, "input": texts[i : i + self.batch], "truncate": True},
                    )
                    r.raise_for_status()
                    out += r.json()["embeddings"]
            v = np.array(out)
        elif self.provider == "sentence_transformers":
            if self._st is None:
                from sentence_transformers import SentenceTransformer

                self._st = SentenceTransformer(self.model, local_files_only=True)
            v = self._st.encode(texts, batch_size=self.batch, show_progress_bar=len(texts) > 100)
        else:
            raise ValueError(f"dense.provider không hỗ trợ: {self.provider}")
        v = np.asarray(v, dtype=np.float32)
        return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)


class Index:
    def __init__(self, cfg: dict, chunks: list[dict], kb_version: str, cache: bool = True):
        self.cfg, self.chunks, self.kb_version = cfg, chunks, kb_version
        self.pos = {c["chunk_id"]: i for i, c in enumerate(chunks)}
        self.kho = np.array([c["kho"] for c in chunks])
        seg, r = cfg["text"]["segmenter"], cfg["retrieval"]
        self.segmenter = seg
        # tiêu đề lặp hai lần: tên quy trình/điều khoản là tín hiệu mạnh nhất
        self.texts = [f"{c['title']}\n{c['title']}\n{c['content']}" for c in chunks]
        self.tokens = [tokenize(t, seg) for t in self.texts]
        self.bm25 = _bm25(self.tokens, r["bm25"]["k1"], r["bm25"]["b"])
        self.bm25_plain = _bm25(
            [tokenize(t, seg, accents=False) for t in self.texts], r["bm25"]["k1"], r["bm25"]["b"]
        )
        df: dict[str, int] = {}
        for t in self.tokens:
            for w in set(t):
                df[w] = df.get(w, 0) + 1
        n = len(chunks)
        self.idf = {w: float(np.log(1 + (n - d + 0.5) / (d + 0.5))) for w, d in df.items()}
        self.idf_max = float(np.log(1 + (n + 0.5) / 0.5))
        self.emb: np.ndarray | None = None
        if r["dense"]["enabled"]:
            self.embedder = Embedder(r["dense"], cfg["generation"]["base_url"])
            self.embedder.fit(self.texts)
            self.emb = self._load_emb(cache)

    def _load_emb(self, cache: bool) -> np.ndarray:
        if self.embedder.provider == "lsa" or not cache:
            return self.embedder.encode(self.texts)
        # nhớ vector theo từng đoạn: thêm một tài liệu thì chỉ tính các đoạn mới
        keys = [hashlib.sha256(t.encode()).hexdigest()[:24] for t in self.texts]
        p = ROOT / "data/index" / f"{self.embedder.slug}.npz"
        have: dict[str, np.ndarray] = {}
        if p.exists():
            with np.load(p) as z:
                have = dict(zip(z["k"].tolist(), z["v"], strict=True))
        moi = [i for i, k in enumerate(keys) if k not in have]
        if moi:
            for i, v in zip(moi, self.embedder.encode([self.texts[i] for i in moi]), strict=True):
                have[keys[i]] = v
            p.parent.mkdir(parents=True, exist_ok=True)
            np.savez(p, k=np.array(list(have)), v=np.stack(list(have.values())))
        return np.stack([have[k] for k in keys])

    @classmethod
    def load(cls, cfg: dict, processed: Path | None = None) -> Index:
        d = processed or kho_dir(cfg["kb_profile"])
        if not (d / "chunks.jsonl").exists():
            raise SystemExit(f"Chưa có kho tri thức {d}. Chạy: make build")
        chunks = [
            json.loads(ln) for ln in (d / "chunks.jsonl").read_text(encoding="utf-8").splitlines() if ln
        ]
        return cls(cfg, chunks, json.loads((d / "manifest.json").read_text(encoding="utf-8"))["kb_version"])

    def score_bm25(self, toks: list[str], accents: bool = True) -> np.ndarray:
        m = self.bm25 if accents else self.bm25_plain
        toks = [t for t in toks if t in m.vocab_dict]
        return m.get_scores(toks) if toks else np.zeros(len(self.chunks), dtype=np.float32)

    def score_dense(self, q: str) -> np.ndarray:
        return self.emb @ self.embedder.encode([q])[0]
