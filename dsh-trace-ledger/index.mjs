import { TraceLedger } from "./ledger.mjs";

export const name = "dsh-trace-ledger";
export const inject = ["agents", "sessions", "tools"];

/**
 * 只读轨迹账本：监听 session/event，把白名单事件的元数据
 *（不含任何消息正文与参数值）追加进 ~/.dsh/trace-ledger/<ws>/ledger-日期.jsonl。
 * 设计红线：
 *  1. 任何异常绝不外抛——账本是观测者，不能阻塞或弄崩宿主；
 *  2. 写失败即自停用（enabled=false），恢复靠重启；
 *  3. kill switch：touch ~/.dsh/trace-ledger/OFF 即全旁路；
 *  4. 记录字段白名单+参数值哈希化，不落任何用户内容；
 *  5. 批写（50条/5秒/轮界）+90天保留。
 */
export function apply(ctx, input = {}) {
  let ledger = null;
  try {
    ledger = new TraceLedger(input, ctx && ctx.logger);
  } catch {
    return; // 构造失败：整插件静默旁路
  }
  try { ctx.provide && ctx.provide("traceLedger", ledger); } catch { }
  try {
    ctx.effect && ctx.effect(() => () => { ledger.dispose().catch(() => { }); }, "traceLedger.dispose()");
  } catch { }

  ctx.on("session/event", (session, event) => {
    try { ledger.capture(session, event); } catch { /* never break host */ }
  });
  ctx.on("session/flush", async () => {
    try { await ledger.flush(); } catch { }
  });
}
