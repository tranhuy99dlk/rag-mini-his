"""Xếp hạng lại Top-K. cross_encoder là cấu hình chính thức; lexical chỉ để chạy thử khi chưa tải model."""

from __future__ import annotations

import numpy as np

from src.common.text_norm import strip_accents, tokenize

TU_HOI = set(
    "bao_nhiêu bao_lâu bao nhiêu lâu mấy nào thế_nào ra_sao như_thế_nào gì tên phải được làm_gì khi_nào lúc_nào xử_lý theo".split()
)


class LexicalReranker:
    """Điểm [0..1] = tỷ lệ trọng số IDF của từ trong câu hỏi được đoạn văn bao phủ (có cộng cho tiêu đề)."""

    def __init__(self, index):
        self.ix = index

    def _tu(self, q: str) -> tuple[list[str], np.ndarray]:
        """Từ khóa của câu hỏi và trọng số. Từ chưa từng gặp trong kho nặng nhất: dấu hiệu của câu ngoài phạm vi."""
        toks = list(dict.fromkeys(tokenize(q, self.ix.segmenter)))
        # bỏ âm tiết rời nếu đã có từ ghép chứa nó, tránh đếm hai lần; bỏ từ để hỏi vì không nói lên chủ đề
        parts = {p for t in toks if "_" in t for p in t.split("_")}
        toks = [t for t in toks if t not in parts and t not in TU_HOI] or toks
        return toks, np.array([self.ix.idf.get(t, self.ix.idf_max) for t in toks])

    @staticmethod
    def _phu(toks: list[str], w: np.ndarray, doc: set[str]) -> float:
        hit = [
            1.0 if t in doc else (0.6 if "_" in t and all(p in doc for p in t.split("_")) else 0.0)
            for t in toks
        ]
        return float((w * hit).sum() / w.sum())

    def dong(self, q: str, content: str) -> list[tuple[float, str]]:
        """Mức khớp của từng dòng với câu hỏi."""
        toks, w = self._tu(q)
        return (
            [
                (self._phu(toks, w, set(tokenize(x, self.ix.segmenter))), x)
                for x in content.split("\n")
                if x.strip()
            ]
            if len(w)
            else []
        )

    def score(self, q: str, rows: list[int]) -> np.ndarray:
        ix = self.ix
        toks, w = self._tu(q)
        if not len(w):
            return np.zeros(len(rows))
        out = []
        for i in rows:
            c = ix.chunks[i]
            ca, title = (
                self._phu(toks, w, set(ix.tokens[i])),
                self._phu(toks, w, set(tokenize(c["title"], ix.segmenter))),
            )
            if c[
                "meta"
            ].get(
                "don_vi"
            ):  # tài liệu đơn vị: ưu tiên dòng khớp nhất, để mục dài (định nghĩa, trách nhiệm) không thắng nhờ nhiều chữ
                out.append(0.45 * ca + 0.45 * max(x for x, _ in self.dong(q, c["content"])) + 0.1 * title)
            else:
                out.append(0.8 * ca + 0.2 * title)
        return np.array(out)

    def score_plain(self, q: str, rows: list[int]) -> np.ndarray:
        """Câu hỏi gõ không dấu."""
        qs = set(strip_accents(q).lower().split())
        return np.array(
            [len(qs & set(tokenize(self.ix.texts[i], accents=False))) / max(1, len(qs)) for i in rows]
        )


class CrossEncoderReranker:
    def __init__(self, index, model: str):
        from sentence_transformers import CrossEncoder

        self.ix, self.m = index, CrossEncoder(model, local_files_only=True, max_length=1024)

    def score(self, q: str, rows: list[int]) -> np.ndarray:
        if not rows:
            return np.zeros(0)
        s = np.asarray(
            self.m.predict(
                [(q, f"{self.ix.chunks[i]['title']}\n{self.ix.chunks[i]['content']}") for i in rows]
            ),
            dtype=float,
        )
        return s if s.min() >= 0 and s.max() <= 1 else 1 / (1 + np.exp(-s))


def make_reranker(cfg: dict, index):
    r = cfg["retrieval"]["rerank"]
    if r["provider"] == "cross_encoder" and r["enabled"]:
        return CrossEncoderReranker(index, r["model"])
    return LexicalReranker(index)
