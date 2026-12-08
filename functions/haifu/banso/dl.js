// 伴走のダウンロード（前の住所）。2026年11月6日、伴走は全国版（このサイト）の /dougu/banso/ に置いた
// 2026年12月1日（重いタスク194）：試作版0.9の無料配布は11/30で終えた。前の住所から来た人も、数えずに、伴走のページの配布の段へ送る
export async function onRequest({ request }) {
  return Response.redirect("https://asoberu-otera.pages.dev/dougu/banso/#dl", 302); // 2026年12月8日夜から、高島の伴走のページの配布の段へ（全国版を高島へ送る形にした）
}
