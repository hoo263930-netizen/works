// 売り場（Brain）への短いリンク（2026年11月29日）
// /brain/banso?from=zenkoku … 伴走の売る版1.0の商品ページへ。品が増えたら、下の TO に1行足す
// 数え方は /line と同じ（go/lib.js）：残すのは数だけ。数えられなくても行き先へは必ず送る
// 鍵の名前は go:日付:brain-banso:印。数は /pv/count の「売り場へ送った数」で見られる
import { go } from "../go/lib.js";

const TO = {
  banso: "https://brain-market.com/u/hoo263930/a/bzEjN4cjMgoTZsNWa0JXY",
};

export function onRequest(ctx) {
  const { name } = ctx.params;
  if (!Object.hasOwn(TO, name)) return Response.redirect("https://asoberu-otera.pages.dev/ouen/", 302); // 知らない名前は数えずに、お店のページへ（2026年12月8日夜から、高島の応援・お店のページ）
  return go(ctx, `brain-${name}`, () => TO[name]);
}
