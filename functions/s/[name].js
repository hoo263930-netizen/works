// 最初に着く場所の短いリンク（2026年11月6日・案_HPからの動線の3の2）
// /s/top?from=note・/s/top?from=substack・/s/top?from=radio＝記事の署名とラジオの概要欄 → トップ
// /s/irai?from=meishi＝名刺 → ご依頼／/s/taka?from=qr＝紙のQR → たかしまーじゃん
// 数え方は /line と同じ（go/lib.js）：残すのは数だけ。数えられなくても行き先へは必ず送る
import { go } from "../go/lib.js";

const TO = { top: "/", irai: "/irai/", taka: "/takashimahjong/" };

export function onRequest(ctx) {
  const { name } = ctx.params;
  const url = (path) => new URL(path, ctx.request.url).toString();
  if (!Object.hasOwn(TO, name)) return Response.redirect(url("/"), 302); // 知らない名前は数えない
  return go(ctx, `zenkoku-${name}`, () => url(TO[name]));
}
