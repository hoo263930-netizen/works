// 見た数を読む（/pv/count）。2026年11月29日・重いの257
// /pv/count?days=35 … きょうから35日ぶん（何も書かなければ35日・長くて400日）
// 返すもの：{ pv: { 日付: { ページ: 数 } }, vi: { 日付: { 来たところ: { ページ: 数 } } }, go: { 日付: { 売り場: 数 } } }
// pv＝そのページが開かれた数／vi＝サイトに着いた数（最初の1ページと、どこから来たか）／go＝売り場（Brain）へのボタンが押された数（短いリンク /brain/○○・11/29夜に足した）
// ブラウザで開くと、読める表で出る（プログラムから読むとき、または ?json=1 のときはJSON）
import { NAMES } from "../pv-pages.js";

export async function onRequest({ env, request }) {
  const headers = { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", "x-robots-tag": "noindex" };
  if (!env.DL) return new Response(JSON.stringify({ note: "KV（DL）がまだつながっていません" }), { headers });
  const q = parseInt(new URL(request.url).searchParams.get("days") || "35", 10);
  const days = Math.min(Math.max(isNaN(q) ? 35 : q, 1), 400);
  const since = new Date(Date.now() + 9 * 36e5 - (days - 1) * 864e5).toISOString().slice(0, 10);
  const out = { pv: {}, vi: {}, go: {} };
  for (const pre of ["pv:", "vi:", "go:"]) {
    let cursor;
    do {
      const r = await env.DL.list({ prefix: pre, cursor });
      for (const k of r.keys) {
        const parts = k.name.split(":");
        const day = parts[1];
        if (!day || day < since) continue;
        const n = (k.metadata && k.metadata.n) || 0;
        if (pre === "go:") {
          // 短いリンクのうち、売り場（brain-○○）へ送った分だけ。印（?from=）はまとめる
          if (!/^brain-/.test(parts[2] || "")) continue;
          const m = (out.go[day] ||= {});
          m[parts[2]] = (m[parts[2]] || 0) + n;
        } else if (pre === "pv:") {
          (out.pv[day] ||= {})[parts.slice(2).join(":")] = n;
        } else {
          ((out.vi[day] ||= {})[parts[2]] ||= {})[parts.slice(3).join(":")] = n;
        }
      }
      cursor = r.list_complete ? undefined : r.cursor;
    } while (cursor);
  }
  // ブラウザで開いたとき（か ?view=1）は、読める表で出す。プログラムからは、前と同じJSON
  const u = new URL(request.url);
  const asPage = u.searchParams.has("view") || (!u.searchParams.has("json") && (request.headers.get("accept") || "").includes("text/html"));
  if (!asPage) return new Response(JSON.stringify(out, null, 1), { headers });
  return new Response(page(out, days), { headers: { ...headers, "content-type": "text/html; charset=utf-8" } });
}

const SRC_NAME = { direct: "直接（ブックマーク・アプリ・QRなど）", search: "検索", x: "X", threads: "スレッズ", insta: "インスタ", facebook: "Facebook",
  note: "note", substack: "Substack", youtube: "YouTube", line: "LINE", takashima: "高島のサイト", other: "そのほか" };
const GO_NAME = { "brain-banso": "伴走（Brain・1,980円）" };
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const sum = (o) => Object.values(o || {}).reduce((a, b) => a + (typeof b === "number" ? b : sum(b)), 0);

function page(out, days) {
  const today = new Date(Date.now() + 9 * 36e5).toISOString().slice(0, 10);
  const dayN = (n) => new Date(Date.now() + 9 * 36e5 - n * 864e5).toISOString().slice(0, 10);
  const d7 = dayN(6);
  const allDays = [...new Set([...Object.keys(out.pv), ...Object.keys(out.vi)])].sort().reverse();
  const byDay = allDays.slice(0, 14).map((d) => `<tr><th>${esc(d)}${d === today ? "（きょう）" : ""}</th><td>${sum(out.vi[d])}</td><td>${sum(out.pv[d])}</td></tr>`).join("");
  const pages = {};
  for (const [d, m] of Object.entries(out.pv)) for (const [p, n] of Object.entries(m)) { const r = (pages[p] ||= [0, 0]); r[1] += n; if (d >= d7) r[0] += n; }
  const byPage = Object.entries(pages).sort((a, b) => b[1][1] - a[1][1])
    .map(([p, r]) => `<tr><th>${esc(NAMES[p] || (p === "other" ? "そのほか（ないページなど）" : p))}<small>${esc(p === "other" ? "" : p)}</small></th><td>${r[0]}</td><td>${r[1]}</td></tr>`).join("");
  const srcs = {};
  for (const [d, m] of Object.entries(out.vi)) for (const [s, pm] of Object.entries(m)) { const r = (srcs[s] ||= [0, 0]); const n = sum(pm); r[1] += n; if (d >= d7) r[0] += n; }
  const bySrc = Object.entries(srcs).sort((a, b) => b[1][1] - a[1][1])
    .map(([s, r]) => `<tr><th>${esc(SRC_NAME[s] || s)}</th><td>${r[0]}</td><td>${r[1]}</td></tr>`).join("");
  const gos = {};
  for (const [d, m] of Object.entries(out.go || {})) for (const [g, n] of Object.entries(m)) { const r = (gos[g] ||= [0, 0]); r[1] += n; if (d >= d7) r[0] += n; }
  const byGo = Object.entries(gos).sort((a, b) => b[1][1] - a[1][1])
    .map(([g, r]) => `<tr><th>${esc(GO_NAME[g] || g)}</th><td>${r[0]}</td><td>${r[1]}</td></tr>`).join("");
  const none = '<tr><td colspan="3">まだ数がありません</td></tr>';
  return `<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>全国版HPの見た数</title>
<style>body{font-family:system-ui,sans-serif;margin:0;padding:16px;color:#23323a;background:#f6fbfd;line-height:1.7}main{max-width:640px;margin:0 auto}
h1{font-size:20px;margin:4px 0}h2{font-size:16px;margin:26px 0 6px}p{margin:6px 0;font-size:14px}
table{width:100%;border-collapse:collapse;background:#fff;border-radius:10px;overflow:hidden;font-size:14px}
th,td{padding:8px 10px;border-bottom:1px solid #e3ecef;text-align:left;vertical-align:top}td{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
thead th{background:#23323a;color:#fff;font-weight:600}thead th+th{text-align:right}th{font-weight:500}small{display:block;color:#7b8a91;font-size:12px}
td[colspan]{text-align:center;color:#7b8a91}</style></head><body><main>
<h1>全国版HPの見た数</h1>
<p>残しているのは数だけです（だれが見たかは残していません）。直近${days}日ぶん。「着いた数」は、サイトに来た回数（最初の1ページ）。「開かれた数」は、ページが開かれた回数です。</p>
<h2>日ごと（新しい順・14日まで）</h2>
<table><thead><tr><th>日</th><th>着いた数</th><th>開かれた数</th></tr></thead><tbody>${byDay || none}</tbody></table>
<h2>ページごと（開かれた数）</h2>
<table><thead><tr><th>ページ</th><th>7日</th><th>${days}日</th></tr></thead><tbody>${byPage || none}</tbody></table>
<h2>どこから来たか（着いた数）</h2>
<table><thead><tr><th>来たところ</th><th>7日</th><th>${days}日</th></tr></thead><tbody>${bySrc || none}</tbody></table>
<h2>売り場へ送った数（ボタンが押された数）</h2>
<table><thead><tr><th>売り場</th><th>7日</th><th>${days}日</th></tr></thead><tbody>${byGo || none}</tbody></table>
<p>買われた数ではありません。買われた数は、Brainの画面で見ます。この数は、/?nopv=1 を開いたブラウザの分も入ります。</p>
<p>自分の分を数えたくないときは、そのスマホやPCで1回、<a href="/?nopv=1">/?nopv=1</a> を開いてください（戻すときは /?nopv=0）。</p>
</main></body></html>`;
}
