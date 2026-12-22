/* Widget Trợ lý tri thức: một file, không thư viện ngoài, không CDN. */
(() => {
  const host = document.getElementById("kb-assistant"); if (!host) return;
  const solo = host.dataset.mode === "solo", screen = host.dataset.screenCode || "";
  const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
  const sid = (() => { try { let s = sessionStorage.getItem("ka-sid"); if (!s) sessionStorage.setItem("ka-sid", s = crypto.randomUUID?.() || String(Math.random()).slice(2)); return s; } catch { return "na"; } })();
  const box = el("section", solo ? "ka" : "ka float"); box.setAttribute("aria-label", "Trợ lý tri thức AI"); box.hidden = !solo;
  const head = el("div", "ka-head"); head.append(el("strong", "", "Hệ thống đang tương tác là Trợ lý tri thức AI"));
  const log = el("div", "ka-log"); log.setAttribute("aria-live", "polite");
  const intro = el("p", "muted", "Hỏi về thao tác trên phần mềm hoặc quy định Bộ Y tế, BHYT. Mọi câu trả lời đều kèm nguồn; bấm vào nguồn để xem đoạn gốc."); log.append(intro);
  const form = el("form", "ka-form"), ta = el("textarea"); ta.rows = 2; ta.required = true; ta.maxLength = 1000; ta.placeholder = "Ví dụ: Bảng kê báo BK-03 thì xử lý thế nào?"; ta.setAttribute("aria-label", "Câu hỏi");
  const hint = el("p", "hint", "Không nhập họ tên, mã bệnh nhân, số thẻ BHYT, CCCD của người bệnh.");
  const row = el("div", "row"), dl = el("label", "", "Tra theo ngày"), di = el("input"); di.type = "date"; dl.append(di); const send = el("button", "primary", "Hỏi");
  const dv = el("select"); if (solo) { const ds = JSON.parse(host.dataset.donVi || "{}"), l = el("label", "", "Tài liệu của"); Object.entries(ds).forEach(([k, n]) => { const o = el("option", "", n); o.value = k; dv.append(o); }); dv.value = new URLSearchParams(location.search).get("don_vi") || host.dataset.macDinh; l.append(dv); row.append(l, dl); } else row.append(el("span")); row.append(send); form.append(ta, hint, row); box.append(head, log, form);
  const dlg = el("dialog"); document.body.append(dlg);
  if (solo) host.append(box); else {
    const open = el("button", "ka-open", "Hỏi trợ lý"); open.type = "button"; const close = el("button", "", "Đóng"); close.type = "button"; head.append(close);
    open.onclick = () => { box.hidden = false; open.hidden = true; ta.focus(); fetch("/api/event", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({event: "help_open", screen_code: screen})}); };
    close.onclick = () => { box.hidden = true; open.hidden = false; open.focus(); }; host.append(open, box);
  }
  async function source(id, u) {
    const r = await fetch("/api/source/" + encodeURIComponent(id) + (u ? "?don_vi=" + u : "")); if (!r.ok) return; const s = await r.json();
    dlg.replaceChildren(el("h2", "", s.title), el("p", "muted", s.label + (s.status ? " · " + s.status : "")), el("pre", "", s.content));
    const b = el("button", "", "Đóng"); b.onclick = () => dlg.close(); dlg.append(b); dlg.showModal();
  }
  function inline(parent, text, cits) {
    let rest = text; const labs = cits.map(c => c.label).sort((a, b) => b.length - a.length);
    while (rest) {
      let at = -1, lab = ""; for (const l of labs) { const i = rest.indexOf(l); if (i >= 0 && (at < 0 || i < at)) { at = i; lab = l; } }
      const plain = at < 0 ? rest : rest.slice(0, at);
      plain.split(/(\*\*[^*]+\*\*)/).forEach(p => { if (p.startsWith("**") && p.length > 4) parent.append(el("b", "", p.slice(2, -2))); else if (p) parent.append(p); });
      if (at < 0) break; const c = cits.find(c => c.label === lab), b = el("button", "cite", lab); b.type = "button"; b.onclick = () => source(c.chunk_id, c.don_vi); parent.append(b); rest = rest.slice(at + lab.length);
    }
  }
  function render(d) {
    const a = el("div", "ka-a"); let list = null;
    for (const ln of d.answer.split("\n")) {
      let m; const t = ln.trim(); if (!t) { list = null; continue; }
      if (m = t.match(/^#{2,4}\s+(.*)/)) { list = null; a.append(el("h4", "", m[1])); }
      else if (m = t.match(/^(\d+)[.)]\s+(.*)/)) { if (!list || list.tagName !== "OL") { list = el("ol"); list.start = +m[1]; a.append(list); } const li = el("li"); li.value = +m[1]; inline(li, m[2], d.citations); list.append(li); }
      else if (m = t.match(/^[-*]\s+(.*)/)) { if (!list || list.tagName !== "UL") { list = el("ul"); a.append(list); } const li = el("li"); inline(li, m[1], d.citations); list.append(li); }
      else { list = null; const p = el("p"); inline(p, t, d.citations); a.append(p); }
    }
    const hs = d.record_summary; // số do chương trình đếm từ gói tin, không phải LLM (09_API mục 2)
    if (hs) a.prepend(el("div", "ka-note", "Hồ sơ đang mở: đã ký " + hs.signed + "/" + hs.need + " chữ ký, xong " + hs.forms_done + "/" + hs.forms_total + " phiếu" + (hs.waiting.length ? ". Chờ ký: " + hs.waiting.map(x => x.form + (x.next_role ? " (" + x.next_role + ")" : "")).join(", ") : "")));
    d.warnings.forEach(w => a.append(el("div", "ka-note", w))); if (d.disclaimer) a.append(el("div", "ka-dis", d.disclaimer));
    const fb = el("div", "ka-fb"); fb.append("Câu trả lời này:");
    [["huu_ich", "Hữu ích"], ["khong_huu_ich", "Không hữu ích"], ["sai", "Sai"]].forEach(([k, n]) => { const b = el("button", "", n); b.type = "button"; b.onclick = async () => { const r = await fetch("/api/feedback", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({log_id: d.log_id, rating: k})}); fb.textContent = r.ok ? "Đã ghi nhận: " + n + "." : "Chưa gửi được phản hồi, thử lại sau."; }; fb.append(b); });
    a.append(fb); return a;
  }
  form.onsubmit = async ev => {
    ev.preventDefault(); const q = ta.value.trim(); if (!q) return; const qe = el("div", "ka-q", q), w = el("p", "muted ka-wait", "Đang tra cứu"); log.append(qe, w); ta.value = ""; send.disabled = true; w.scrollIntoView({block: "end"});
    const u = solo ? dv.value : null;
    try { const r = await fetch("/api/ask", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({question: q, screen_code: screen || null, session_id: sid, as_of_date: di.value || null, don_vi: u})});
      const d = await r.json(); if (!r.ok) throw new Error(d.detail || "lỗi máy chủ"); qe.textContent = d.question; d.citations.forEach(c => c.don_vi = u); w.replaceWith(render(d)); qe.scrollIntoView({block: "start"}); }
    catch (e) { w.className = "msg err"; w.textContent = "Chưa trả lời được: " + e.message; }
    send.disabled = false; ta.focus();
  };
  ta.onkeydown = e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); } };
})();
