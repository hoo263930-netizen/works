// 最初に着く場所の短いリンク（2026年11月6日・案_HPからの動線の3の2）
// /s/top?from=note・/s/top?from=substack・/s/top?from=radio＝記事の署名とラジオの概要欄 → トップ
// /s/irai?from=meishi＝名刺 → ご依頼／/s/taka?from=qr＝紙のQR → たかしまーじゃん
// 数え方は /line と同じ（go/lib.js）：残すのは数だけ。数えられなくても行き先へは必ず送る
// 2026年12月8日夜（重いの299の続き）：全国版を「高島へ送る形」にしたので、行き先を高島のサイトの同じ中身に替えた
//   トップ → 高島のトップ／ご依頼 → 高島の「団体・施設の方へ」（/request）／たかしまーじゃん → 高島のたかしまーじゃん。数え方はそのまま
//   （もと＝全国版の / ・/irai/ ・/takashimahjong/）
import { go } from "../go/lib.js";

const TAKASHIMA = "https://asoberu-otera.pages.dev";
const TO = { top: "/", irai: "/request", taka: "/takashimahjong/" };

export function onRequest(ctx) {
  const { name } = ctx.params;
  const url = (path) => new URL(path, TAKASHIMA).toString();
  if (!Object.hasOwn(TO, name)) return Response.redirect(url("/"), 302); // 知らない名前は数えない
  return go(ctx, `zenkoku-${name}`, () => url(TO[name]));
}
