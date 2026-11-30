// 伴走のダウンロードの口（2026年10月21日に works で作り、10月24日に今のHPへ移した）
// 2026年12月1日（重いタスク194）：試作版0.9の無料配布は11/30で終えた。zip へは送らず、数えずに、伴走のページの配布の段へ送る
// （それまでは KV「works-downloads」（変数名 DL）の banso-0.9 に1つ足してから zip へ送っていた。数はそのまま残っている＝/haifu/count）
// 戻すとき＝控え_伴走0.9を外す前（2026年12月1日）/functions/dougu/banso/dl.js
export async function onRequest({ request }) {
  return Response.redirect(new URL("/dougu/banso/#dl", request.url).toString(), 302);
}
