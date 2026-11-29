// 配布物のダウンロード回数を見る（/haifu/count）。2026年10月21日
export async function onRequest({ env }) {
  const headers = { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" };
  if (!env.DL) return new Response(JSON.stringify({ note: "KV（DL）がまだつながっていません" }), { headers });
  const out = {};
  // 見た数（pv:・vi:）は /pv/count で読むので、ここではとばす（2026年11月29日）
  for (const k of (await env.DL.list()).keys) if (!/^(pv|vi):/.test(k.name)) out[k.name] = Number(await env.DL.get(k.name));
  return new Response(JSON.stringify(out, null, 1), { headers });
}
