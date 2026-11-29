// 見た数を数える口（/pv）。2026年11月29日・重いの257
// ページの下のスクリプト（_build.py の PV_SCRIPT）が、開かれたページの住所と、
// サイトに着いた最初の1ページのときだけ「どこから来たか」の種類（検索・SNSの名前など）を送ってくる
// 残すのは数だけ。だれが見たか（IP・端末・名前）は残さない
// 置き場は、短いリンクやダウンロードの数と同じKV（DL）
//   pv:日付:ページ            ＝そのページが開かれた数
//   vi:日付:来たところ:ページ  ＝サイトに着いた数（最初の1ページ）
// 数は metadata にも入れる（/pv/count が一度に読めるように）。数えられないときも、何も起きない（ページはそのまま見られる）
// 目安：KVの無料の枠は、書きこみが1日1,000回まで（短いリンク・ダウンロードの数と合わせて）
import { PAGES } from "./pv-pages.js";

const SRC = ["direct", "search", "x", "threads", "insta", "facebook", "note", "substack", "youtube", "line", "takashima", "other"];
// 機械は数えない（go/lib.js と同じ）
const BOT = /bot|crawl|spider|preview|facebookexternalhit|meta-external|embedly|headless|curl|wget|python|okhttp|go-http/i;
const DONE = () => new Response(null, { status: 204, headers: { "cache-control": "no-store", "x-robots-tag": "noindex" } });

async function add(env, key) {
  const n = parseInt((await env.DL.get(key)) || "0", 10) + 1;
  await env.DL.put(key, String(n), { metadata: { n } });
}

export function onRequestPost({ env, request, waitUntil }) {
  const u = new URL(request.url);
  const ua = request.headers.get("user-agent") || "";
  const from = request.headers.get("sec-fetch-site");
  if (env.DL && ua && !BOT.test(ua) && (!from || from === "same-origin")) {
    const p0 = u.searchParams.get("p") || "";
    const p = PAGES.includes(p0) ? p0 : "other";
    const s0 = u.searchParams.get("s");
    const day = new Date(Date.now() + 9 * 36e5).toISOString().slice(0, 10);
    waitUntil((async () => {
      try {
        await add(env, `pv:${day}:${p}`);
        if (s0) await add(env, `vi:${day}:${SRC.includes(s0) ? s0 : "other"}:${p}`);
      } catch (e) {
        // 数えられなくても、何もしない
      }
    })());
  }
  return DONE();
}

// 送る（POST）のほかは、何も数えない
export const onRequest = DONE;
