"""Đánh giá ngoại tuyến: truy xuất, từ chối, hiệu lực. Chạy: python -m src.eval.offline [--mode real] [--ablation] [--answers]"""

from __future__ import annotations

import argparse
import csv
import json
from datetime import date, datetime

from src.common.config import ROOT, load_config
from src.common.text_norm import canon_doc_no
from src.generation.assistant import Assistant
from src.retrieval.temporal import in_force

from .anchors import first_rank
from .stats import boot_ci, mcnemar

BM = ROOT / "data/benchmark"
MISS = 10**6
STEPS = ("bm25", "dense", "rerank", "temporal_filter", "linked_hop")
ABLATION = {
    "01_bm25": STEPS[:1],
    "02_dense": STEPS[1:2],
    "03_hybrid": STEPS[:2],
    "04_rerank": STEPS[:3],
    "05_temporal": STEPS[:4],
    "06_linked": STEPS,
}  # bật dần từng bước


def load(name: str, approved: bool = False) -> list[dict]:
    p = BM / f"{name}.jsonl"
    rows = (
        [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []
    )
    return [r for r in rows if r["nguoi_duyet"]] if approved else rows


def d(r: dict, today: date) -> date:
    return date.fromisoformat(r["as_of"]) if r.get("as_of") else today


def eval_retrieval(bot: Assistant, rows: list[dict], today: date) -> list[dict]:
    """Hạng của nguồn chuẩn trong danh sách xếp hạng của đúng kho. Câu lai: lấy hạng xấu hơn trong hai kho. Định tuyến sai = trượt."""
    out = []
    for r in rows:
        s = bot.retriever.search(r["cau_hoi"], today)
        rk = []
        for k in ("A", "B"):
            if r[f"gold_{k.lower()}"]:
                rk.append(first_rank(r[f"gold_{k.lower()}"], [h.chunk for h in s.ranked.get(k, [])]) or MISS)
        top = [h.chunk for k in s.ranked for h in s.ranked[k][:5] if h.chunk["kho"] == "B"]
        out.append(
            {
                "id": r["id"],
                "nhom": r["nhom"],
                "route": s.route,
                "rank": max(rk),
                "tu_choi": not s.top,
                "co_vb_het_hieu_luc": any(not in_force(c["meta"], today) for c in top),
            }
        )
    return out


def summary(res: list[dict]) -> dict:
    out = {}
    for g in ("tất cả", "thao_tac", "bhyt", "lai"):
        x = [r for r in res if g in ("tất cả", r["nhom"])]
        if not x:
            continue
        h5 = [float(r["rank"] <= 5) for r in x]
        out[g] = {
            "n": len(x),
            "recall@3": sum(r["rank"] <= 3 for r in x) / len(x),
            "recall@5": sum(h5) / len(x),
            "ci95@5": boot_ci(h5),
            "mrr": sum(1 / r["rank"] for r in x if r["rank"] < MISS) / len(x),
            "tu_choi_nham": sum(r["tu_choi"] for r in x) / len(x),
            "co_vb_het_hieu_luc@5": sum(r["co_vb_het_hieu_luc"] for r in x) / len(x),
        }
    return out


def eval_guard(bot: Assistant, today: date) -> dict:
    ood = load("ood")
    bad = [r["cau_hoi"] for r in ood if bot.retriever.search(r["cau_hoi"], today).top]
    trap, fails = load("expired_trap"), []
    for r in trap:
        t = d(r, today)
        a = bot.ask(r["cau_hoi"], t)
        used = [bot.index.chunks[bot.index.pos[c["chunk_id"]]] for c in a["citations"] if c["kho"] == "B"]
        docs = {canon_doc_no(c["meta"]["so_van_ban"]) for c in used}
        ok = all(in_force(c["meta"], t) for c in used)
        if r["mong_doi"] == "tu_choi":
            ok = ok and a["refused"]
        elif r["mong_doi"] == "lich_su":
            ok = ok and canon_doc_no(r["van_ban"]) in docs
        else:  # hỏi đích danh văn bản cũ: phải báo hết hiệu lực và chỉ ra văn bản thay thế
            ok = ok and any("hết hiệu lực" in w and r["van_ban"] in w for w in a["warnings"])
        if not ok:
            fails.append(
                {
                    "id": r["id"],
                    "cau_hoi": r["cau_hoi"],
                    "mong_doi": r["mong_doi"],
                    "thuc_te": "từ chối" if a["refused"] else "; ".join(sorted(docs)) or "chỉ Kho A",
                    "canh_bao": a["warnings"],
                }
            )
    return {
        "ood": {"n": len(ood), "tu_choi_dung": 1 - len(bad) / max(1, len(ood)), "tra_loi_nham": bad},
        "bay_hieu_luc": {"n": len(trap), "dat": 1 - len(fails) / max(1, len(trap)), "khong_dat": fails},
    }


def warn_line(cfg: dict, rows: list[dict]) -> str:
    n = []
    if cfg["generation"]["provider"] == "extractive" or cfg["retrieval"]["dense"]["provider"] == "lsa":
        n.append("cấu hình chạy thử (LSA, xếp hạng từ vựng, không LLM)")
    if any(not r["nguoi_duyet"] for r in rows):
        n.append("bộ câu hỏi AI soạn nháp, chưa duyệt")
    return "KHÔNG dùng làm kết quả đề án: " + "; ".join(n) + "." if n else ""


def md(title: str, note: str, runs: dict[str, dict], extra: str = "") -> str:
    f = lambda x: f"{x * 100:.1f}%"  # noqa: E731
    o = [f"# {title}", "", f"Lúc chạy: {datetime.now():%Y-%m-%d %H:%M}", ""] + (
        [f"> **{note}**", ""] if note else []
    )
    o += [
        "| Cấu hình | Nhóm | n | Recall@3 | Recall@5 (KTC 95%) | MRR | Từ chối nhầm | Có VB hết hiệu lực trong top 5 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for name, s in runs.items():
        for g, v in s.items():
            o.append(
                f"| {name} | {g} | {v['n']} | {f(v['recall@3'])} | {f(v['recall@5'])} ({f(v['ci95@5'][0])}–{f(v['ci95@5'][1])}) | {v['mrr']:.3f} | {f(v['tu_choi_nham'])} | {f(v['co_vb_het_hieu_luc@5'])} |"
            )
    return "\n".join(o) + "\n" + extra


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["demo", "real"])
    p.add_argument("--split", default="dev", choices=["dev", "test", "bo_tai_lieu"])
    p.add_argument("--ablation", action="store_true")
    p.add_argument("--answers", action="store_true", help="xuất câu trả lời ra CSV để hai người chấm")
    a = p.parse_args()
    today, rows = date.today(), load(a.split, approved=a.split == "test")
    if not rows:
        raise SystemExit(
            f"Chưa có câu hỏi {'đã duyệt ' if a.split == 'test' else ''}trong data/benchmark/{a.split}.jsonl"
        )
    cfg = load_config(a.mode)
    note, out = warn_line(cfg, rows), ROOT / "reports"
    out.mkdir(exist_ok=True)
    tag = f"{a.split}_{cfg['mode']}"
    bot = Assistant(cfg)
    if a.ablation:
        runs, raw = {}, {}
        for name, on in ABLATION.items():
            c = load_config(a.mode, retrieval={k: {"enabled": k in on} for k in STEPS})
            raw[name] = eval_retrieval(
                Assistant(c, index=bot.index, registry=bot.registry, llm=bot.llm), rows, today
            )
            runs[name] = summary(raw[name])
        ks = list(raw)
        ex = [
            "",
            "## McNemar trên Recall@5, từng bước thêm thành phần",
            "",
            "| So sánh | Chỉ cấu hình trước đúng | Chỉ cấu hình sau đúng | p |",
            "| --- | --- | --- | --- |",
        ]
        for x, y in zip(ks, ks[1:], strict=False):
            m = mcnemar([r["rank"] <= 5 for r in raw[x]], [r["rank"] <= 5 for r in raw[y]])
            ex.append(f"| {x} → {y} | {m['chi_a_dung']} | {m['chi_b_dung']} | {m['p']:.3f} |")
        text = md(f"Phân rã thành phần – {tag}", note, runs, "\n".join(ex) + "\n")
        (out / f"ablation_{tag}.json").write_text(
            json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8"
        )
        (out / f"ablation_{tag}.md").write_text(text, encoding="utf-8")
        print(text)
        return
    res, g = eval_retrieval(bot, rows, today), eval_guard(bot, today)
    miss = [
        f"- {r['id']} (hạng {'ngoài danh sách' if r['rank'] == MISS else r['rank']}, định tuyến {r['route']}): {q['cau_hoi']}"
        for r, q in zip(res, rows, strict=True)
        if r["rank"] > 5
    ]
    ex = [
        "",
        "## Từ chối và hiệu lực",
        "",
        f"- Câu ngoài phạm vi (n={g['ood']['n']}): từ chối đúng {g['ood']['tu_choi_dung']:.0%}",
        *[f"  - trả lời nhầm: {x}" for x in g["ood"]["tra_loi_nham"]],
        f"- Bẫy hiệu lực (n={g['bay_hieu_luc']['n']}): đạt {g['bay_hieu_luc']['dat']:.0%}",
        *[
            f"  - {x['id']} mong đợi {x['mong_doi']}, thực tế {x['thuc_te']}: {x['cau_hoi']}"
            for x in g["bay_hieu_luc"]["khong_dat"]
        ],
        "",
        "## Câu trượt Recall@5",
        "",
        *(miss or ["Không có."]),
    ]
    text = md(f"Đánh giá ngoại tuyến – {tag}", note, {cfg["version"]: summary(res)}, "\n".join(ex) + "\n")
    (out / f"offline_{tag}.md").write_text(text, encoding="utf-8")
    (out / f"offline_{tag}.json").write_text(
        json.dumps({"kb": bot.index.kb_version, "retrieval": res, "guard": g}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    print(text)
    if a.answers:
        with open(out / f"phieu_cham_{tag}.csv", "w", encoding="utf-8-sig", newline="") as h:
            w = csv.writer(h)
            w.writerow(
                [
                    "id",
                    "nhom",
                    "cau_hoi",
                    "cau_tra_loi",
                    "nguon",
                    "tu_choi",
                    "ms",
                    "dung_sai(dung|mot_phan|sai)",
                    "trich_dan_dung(co|khong)",
                    "bia_dat(co|khong)",
                    "ghi_chu",
                ]
            )
            for r in rows:
                x = bot.ask(r["cau_hoi"], today)
                w.writerow(
                    [
                        r["id"],
                        r["nhom"],
                        r["cau_hoi"],
                        x["answer"],
                        "; ".join(c["label"] for c in x["citations"]),
                        int(x["refused"]),
                        x["latency_ms"],
                        "",
                        "",
                        "",
                        "",
                    ]
                )
        print(
            "Đã xuất phiếu chấm. Mỗi người chấm một bản sao, sau đó chạy: python -m src.eval.agreement a.csv b.csv"
        )


if __name__ == "__main__":
    main()
