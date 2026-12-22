/* Trang quản lý nguồn tài liệu. Không thư viện ngoài. Mọi chữ lấy từ file đều đưa vào bằng textContent. */
(() => {
  const $ = id => document.getElementById(id), el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
  const nho = {get: k => { try { return localStorage.getItem(k) || ""; } catch { return ""; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* trình duyệt chặn thì thôi */ } }};
  const TT = {dang_hieu_luc: "Đang hiệu lực", sap_het_han: "Sắp hết hạn", het_hieu_luc: "Hết hiệu lực", chua_hieu_luc: "Chưa đến ngày hiệu lực", cho_duyet: "Chờ duyệt", thieu_ngay: "Thiếu ngày hiệu lực", chua_co_file: "Chưa có file", ngung: "Ngừng dùng"};
  const O = [["so_van_ban", "Số hiệu hoặc mã tài liệu"], ["ten_van_ban", "Tên tài liệu", "wide"], ["kho", "Nhóm", "", {A: "Tài liệu của đơn vị", B: "Văn bản pháp quy"}], ["loai_van_ban", "Loại"], ["co_quan_ban_hanh", "Nơi ban hành"], ["phien_ban", "Phiên bản"],
    ["ngay_ky", "Ngày ban hành", "", "date"], ["ngay_hieu_luc", "Hiệu lực từ", "", "date"], ["ngay_het_hieu_luc", "Hết hiệu lực từ", "", "date"],
    ["thay_the_cho", "Thay thế cho văn bản nào (cách nhau bằng dấu chấm phẩy)", "wide"], ["sua_doi_cho", "Sửa đổi, bổ sung cho văn bản nào", "wide"], ["ghi_chu", "Ghi chú", "wide"]];
  let S = {nguon: []}, chon = new Set(), dangSua = null;
  const vn = s => s ? s.split("-").reverse().join("/") : "";
  async function goi(url, opt = {}) {
    const h = {"X-Nguon": "1"}; if (opt.json) { h["Content-Type"] = "application/json"; opt.body = JSON.stringify(opt.json); }
    const r = await fetch(url, {method: opt.method || "GET", headers: h, body: opt.body}); const d = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(typeof d.detail === "string" ? d.detail : "máy chủ báo lỗi " + r.status); return d;
  }
  const bao = (s, loi) => { const m = el("div", "msg " + (loi ? "err" : "ok"), s); $("tb").replaceChildren(m); if (loi) m.scrollIntoView({block: "center"}); };
  async function ban(nut, chu, f) { const c = nut.textContent; nut.disabled = true; nut.textContent = chu; try { await f(); } catch (e) { bao(e.message, true); } finally { nut.disabled = false; nut.textContent = c; } }

  async function tai() {
    const q = new URLSearchParams(); if ($("don-vi").value) q.set("don_vi", $("don-vi").value); if ($("ngay").value) q.set("ngay", $("ngay").value);
    S = await goi("/api/nguon?" + q);
    if (!$("don-vi").options.length) Object.entries(S.ds_don_vi).forEach(([k, n]) => { const o = el("option", "", n); o.value = k; $("don-vi").append(o); });
    $("don-vi").value = S.don_vi; $("ngay").value = S.ngay; $("ap").hidden = !S.can_ap_dung; $("l-hoi").href = "/tro-ly?don_vi=" + S.don_vi; ve();
  }
  function nut(chu, f, cls) { const b = el("button", "small " + (cls || ""), chu); b.type = "button"; b.onclick = () => f(b); return b; }
  function oTen(r) {
    const td = el("td", "ten"); td.append(el("b", "", r.so_van_ban), el("div", "", r.ten_van_ban));
    const p = [r.loai_van_ban, r.phien_ban && "bản " + r.phien_ban, r.kho === "B" ? "văn bản pháp quy" : r.don_vi === "chung" ? "dùng chung" : ""].filter(Boolean).join(", "); if (p) td.append(el("div", "muted", p));
    if (r.ghi_chu) td.append(el("div", "ghi", r.ghi_chu)); if (r.loi) td.append(el("div", "tt loi", "Không đọc được: " + r.loi)); return td;
  }
  function oQH(r) {
    const td = el("td", "qh"); [["Thay thế cho", r.thay_the_cho], ["Bị thay bởi", r.bi_thay_the_boi], ["Sửa đổi", r.sua_doi_cho], ["Được sửa bởi", r.sua_doi_boi]].forEach(([n, v]) => { if (v) { const d = el("div"); d.append(el("span", "muted", n + " "), v); td.append(d); } }); return td;
  }
  function oNgay(v, thieu) { return el("td", "ngay" + (v ? "" : " thieu"), vn(v) || thieu || ""); }
  function hang(tb, cot) { const tr = el("tr"); cot.forEach(c => tr.append(el("th", "", c))); tb.replaceChildren(tr); }
  function ve() {
    const cho = S.nguon.filter(r => r.tinh_trang === "cho_duyet").sort((a, b) => a.so_van_ban.localeCompare(b.so_van_ban, "vi", {numeric: true})), t1 = $("t-cho"); $("cho").hidden = !cho.length; $("cho-h").textContent = `Chờ duyệt: ${cho.length} tài liệu`;
    chon = new Set([...chon].filter(i => cho.some(r => r.id === i)));
    hang(t1, ["", "Tài liệu", "Ban hành", "Hiệu lực từ", "Hết hiệu lực", "Quan hệ", ""]);
    const tat = el("input"); tat.type = "checkbox"; tat.setAttribute("aria-label", "Chọn tất cả"); tat.checked = cho.length && chon.size === cho.length; tat.onchange = () => { chon = new Set(tat.checked ? cho.map(r => r.id) : []); ve(); }; t1.rows[0].cells[0].append(tat);
    cho.forEach(r => {
      const tr = el("tr"), c = el("input"), td = el("td"); c.type = "checkbox"; c.checked = chon.has(r.id); c.setAttribute("aria-label", "Chọn " + r.so_van_ban); c.onchange = () => { c.checked ? chon.add(r.id) : chon.delete(r.id); tat.checked = chon.size === cho.length; }; td.append(c);
      const a = el("div", "acts"), ac = el("td"); a.append(nut("Xem đoạn", () => xem(r)), nut("Sửa", () => sua(r)), nut("Bỏ", b => { if (b.dataset.ok) ban(b, "Đang bỏ", async () => { await goi("/api/nguon/" + r.id, {method: "DELETE"}); await tai(); }); else { b.dataset.ok = 1; b.textContent = "Bấm lần nữa để bỏ"; } }, "ghost")); ac.append(a);
      tr.append(td, oTen(r), oNgay(r.ngay_ky, "Chưa rõ"), oNgay(r.ngay_hieu_luc, "Cần điền"), oNgay(r.ngay_het_hieu_luc, "Không thời hạn"), oQH(r), ac); t1.append(tr);
    });
    const loc = $("loc"), cu = loc.value, dem = {}; S.nguon.forEach(r => dem[r.tinh_trang] = (dem[r.tinh_trang] || 0) + 1);
    loc.replaceChildren(new Option("Tất cả (" + S.nguon.length + ")", "")); Object.keys(TT).forEach(k => { if (dem[k]) loc.append(new Option(`${TT[k]} (${dem[k]})`, k)); }); loc.value = dem[cu] ? cu : "";
    const k = $("tim").value.trim().toLowerCase(), t = $("t"); hang(t, ["Tài liệu", "Tình trạng", "Hiệu lực từ", "Hết hiệu lực", "Quan hệ", "Số đoạn", "Người duyệt", ""]);
    const ds = S.nguon.filter(r => r.tinh_trang !== "cho_duyet" && (!loc.value || r.tinh_trang === loc.value) && (!k || (r.so_van_ban + " " + r.ten_van_ban).toLowerCase().includes(k)));
    ds.sort((a, b) => a.kho.localeCompare(b.kho) || !!b.so_doan - !!a.so_doan || a.so_van_ban.localeCompare(b.so_van_ban, "vi", {numeric: true}));
    ds.forEach(r => {
      const tr = el("tr", ["het_hieu_luc", "ngung", "chua_co_file"].includes(r.tinh_trang) ? "mo" : ""), tt = el("td"), a = el("div", "acts"), ac = el("td"); tt.append(el("span", "tt " + r.tinh_trang, TT[r.tinh_trang]));
      if (r.con_lai > 0) tt.append(el("div", "muted", `còn ${r.con_lai} ngày`));
      if (r.co_file) a.append(nut("Xem đoạn", () => xem(r))); if (r.id) a.append(nut("Sửa", () => sua(r)));
      if (r.co_file && r.id) a.append(nut(r.su_dung === "khong" ? "Dùng lại" : "Ngừng dùng", b => ban(b, "Đang lưu", async () => { await goi(`/api/nguon/${r.id}/ngung`, {method: "POST"}); await tai(); }), "ghost")); ac.append(a);
      tr.append(oTen(r), tt, oNgay(r.ngay_hieu_luc), oNgay(r.ngay_het_hieu_luc), oQH(r), el("td", "n", r.so_doan || ""), el("td", "", r.nguoi_kiem_tra || (r.co_file ? "Chưa có" : "")), ac); t.append(tr);
    });
    if (!ds.length) { const tr = el("tr"), td = el("td", "muted", "Không có tài liệu nào khớp."); td.colSpan = 8; tr.append(td); t.append(tr); }
  }

  async function nhap(files, nutBam) {
    const fs = [...files]; if (!fs.length) return; const tong = {moi: [], bo_sung: [], da_co: [], khong_doc: []};
    await ban(nutBam, `Đang đọc 0/${fs.length} file`, async () => {
      for (let i = 0; i < fs.length; i += 5) { // gửi từng nhóm nhỏ để thấy tiến độ và không giữ hết trong bộ nhớ
        const fd = new FormData(); fd.append("don_vi", S.don_vi); fs.slice(i, i + 5).forEach(f => { fd.append("files", f, f.name); fd.append("paths", f.webkitRelativePath || f.name); });
        const d = await goi("/api/nguon/nhap", {method: "POST", body: fd}); d.ket_qua.forEach(k => tong[k.ket_qua].push(k)); nutBam.textContent = `Đang đọc ${Math.min(i + 5, fs.length)}/${fs.length} file`;
      }
    });
    const o = $("kq"), n = tong.moi.length + tong.bo_sung.length; o.replaceChildren(el("p", "", n ? `Đã nhập ${n} tài liệu, đang chờ duyệt ở bên dưới.` : "Không có tài liệu mới."));
    [["khong_doc", "không đọc được"], ["da_co", "đã có từ trước, bỏ qua"], ["bo_sung", "bổ sung file cho văn bản đang thiếu"]].forEach(([k, t]) => { if (!tong[k].length) return; const d = el("details"), u = el("ul"); d.open = k === "khong_doc"; d.append(el("summary", "", `${tong[k].length} file ${t}`)); tong[k].forEach(x => u.append(el("li", "", x.file + (x.ly_do ? ": " + x.ly_do : "")))); d.append(u); o.append(d); });
    chon = new Set([...chon, ...tong.moi.map(k => k.id), ...tong.bo_sung.map(k => k.id)]); await tai();
  }
  function sua(r) {
    dangSua = r; $("sua-h").textContent = r.so_van_ban; $("sua-goc").textContent = [r.ten_goc && "File: " + r.ten_goc, r.can_cu_hieu_luc && "Căn cứ hiệu lực: " + r.can_cu_hieu_luc].filter(Boolean).join(" · "); $("sua-loi").hidden = true;
    const o = $("sua-o"); o.replaceChildren(); O.forEach(([k, n, c, loai]) => {
      const l = el("label", c || "", n); let i; if (typeof loai === "object") { i = el("select"); Object.entries(loai).forEach(([v, x]) => i.append(new Option(x, v))); } else { i = el(k === "ghi_chu" ? "textarea" : "input"); if (loai) i.type = loai; }
      i.name = k; i.value = r[k] || ""; l.append(i); o.append(l); });
    const l = el("label", "", "Người duyệt"), i = el("input"); i.name = "_nguoi"; i.value = nho.get("nguon-nguoi"); l.append(i); o.append(l); $("b-luu-duyet").hidden = !r.co_file; $("d-sua").showModal();
  }
  $("f-sua").onsubmit = async ev => {
    ev.preventDefault(); const d = Object.fromEntries(new FormData(ev.target)), ng = d._nguoi, duyet = ev.submitter?.value === "duyet"; delete d._nguoi; nho.set("nguon-nguoi", ng); $("nguoi").value = ng;
    const doi = Object.fromEntries(Object.entries(d).filter(([k, v]) => v !== (dangSua[k] || "")));
    try { await goi("/api/nguon/" + dangSua.id, {method: "PUT", json: {du_lieu: doi, duyet, nguoi_duyet: ng}}); $("d-sua").close(); bao(duyet ? "Đã lưu và duyệt." : "Đã lưu."); await tai(); }
    catch (e) { $("sua-loi").hidden = false; $("sua-loi").textContent = "Chưa lưu được: " + e.message; }
  };
  async function xem(r) {
    $("xem-h").textContent = r.so_van_ban + ". " + r.ten_van_ban; $("xem-p").textContent = "Đang đọc file"; $("xem-d").replaceChildren(); $("d-xem").showModal();
    try { const d = await goi(`/api/nguon/${r.id}/xem`); $("xem-p").textContent = `Trợ lý đọc thành ${d.so_doan} đoạn` + (d.chua_chot ? `, có ${d.chua_chot} chỗ chưa chốt` : "") + (d.so_doan > d.doan.length ? `. Hiện ${d.doan.length} đoạn đầu.` : ".");
      d.doan.forEach(x => { const s = el("section"), p = el("pre"); s.append(el("b", "", x.label)); x.content.split("(chưa chốt)").forEach((c, i) => { if (i) p.append(el("mark", "", "(chưa chốt)")); p.append(c); }); s.append(p); $("xem-d").append(s); }); }
    catch (e) { $("xem-p").textContent = "Không đọc được: " + e.message; }
  }
  $("b-tm").onclick = () => $("f-tm").click(); $("b-f").onclick = () => $("f-f").click();
  $("f-tm").onchange = async e => { await nhap(e.target.files, $("b-tm")); e.target.value = ""; }; $("f-f").onchange = async e => { await nhap(e.target.files, $("b-f")); e.target.value = ""; };
  $("b-duyet").onclick = () => ban($("b-duyet"), "Đang duyệt", async () => {
    if (!chon.size) throw new Error("Chưa chọn tài liệu nào."); nho.set("nguon-nguoi", $("nguoi").value);
    const d = await goi("/api/nguon/duyet", {method: "POST", json: {ids: [...chon], nguoi_duyet: $("nguoi").value, ngay_hieu_luc: $("h-tu").value, ngay_het_hieu_luc: $("h-den").value}}); chon.clear(); $("kq").replaceChildren(); bao(`Đã duyệt ${d.so} tài liệu. Bấm Áp dụng để trợ lý đọc.`); await tai(); });
  $("b-ap").onclick = () => ban($("b-ap"), "Đang đọc tài liệu, có thể mất vài phút", async () => { const d = (await goi("/api/nguon-ap-dung", {method: "POST"})).don_vi, loi = Object.values(d).flatMap(x => x.loi);
    bao(loi.length ? "Đã áp dụng, trừ: " + loi.map(x => x.so_van_ban + " (" + x.loi + ")").join("; ") : "Đã áp dụng. Trợ lý trả lời theo bộ tài liệu mới.", loi.length > 0); await tai(); });
  $("b-an").onclick = () => { $("an-nd").value = S.an_ten; $("d-an").showModal(); };
  $("b-an-luu").onclick = () => ban($("b-an-luu"), "Đang lưu", async () => { await goi("/api/nguon-an-ten", {method: "PUT", json: {noi_dung: $("an-nd").value}}); $("d-an").close(); bao("Đã lưu danh sách tên cần ẩn. Bấm Áp dụng để có tác dụng."); await tai(); });
  document.querySelectorAll("[data-dong]").forEach(b => b.onclick = () => b.closest("dialog").close());
  $("don-vi").onchange = $("ngay").onchange = () => { chon.clear(); tai().catch(e => bao(e.message, true)); }; $("tim").oninput = $("loc").onchange = ve;
  $("nguoi").value = nho.get("nguon-nguoi"); const u = new URLSearchParams(location.search).get("don_vi"); if (u) { $("don-vi").append(new Option(u, u)); $("don-vi").value = u; }
  tai().then(() => { if (u) { $("don-vi").replaceChildren(); Object.entries(S.ds_don_vi).forEach(([k, n]) => $("don-vi").append(new Option(n, k))); $("don-vi").value = S.don_vi; } }).catch(e => bao(e.message, true));
})();
