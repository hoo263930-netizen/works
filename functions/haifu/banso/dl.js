// 伴走のダウンロード（前の住所）。2026年11月6日、伴走は全国版（このサイト）の /dougu/banso/ に置いた
// 前の住所から来たダウンロードも、/dougu/banso/dl（回数を数えてから zip へ送る）へ送る
export async function onRequest({ request }) {
  return Response.redirect(new URL("/dougu/banso/dl", request.url).toString(), 302);
}
