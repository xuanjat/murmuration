import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, unlinkSync, appendFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { homedir } from "node:os";

// 事件类型白名单：只记元数据丰富的四类，消息正文类事件一律不记。
const TYPES = new Set(["session", "turn/start", "tool/ptc-dispatch", "approval/decided"]);
const VERSION = "dsh-trace-ledger/0.1.0";
const BUF_LIMIT = 50;        // 缓冲条数上限，达到即落盘
const SWEEP_DAYS = 90;       // 账本保留期（天）

const sha16 = (s) => createHash("sha256").update(s).digest("hex").slice(0, 16);

// 从会话对象防御性提取身份字段（字段名随版本可能变化）
function sessionInfo(session) {
  const header = (session && session.header) || {};
  const sid = (session && (session.id || session.sessionId || session.uuid))
    || header.sessionId || header.id || null;
  const cwd = header.cwd || (session && session.cwd) || null;
  return { sid, cwd };
}

function wsSlug(cwd) {
  if (!cwd) return "unknown";
  const tail = String(cwd).replace(/\\+/g, "/").split("/").filter(Boolean).pop() || "unknown";
  return tail.replace(/[^a-zA-Z0-9_-]/g, "_").slice(0, 40);
}

// 参数形状：只取键路径与键名（不含值），值整体哈希成16位
function argShape(args) {
  if (!args || typeof args !== "object") return { k: [], a: null };
  const keys = [];
  const walk = (obj, prefix, depth) => {
    if (depth > 2 || !obj || typeof obj !== "object") return;
    for (const key of Object.keys(obj).slice(0, 20)) {
      keys.push(prefix + key);
      walk(obj[key], prefix + key + ".", depth + 1);
    }
  };
  walk(args, "", 0);
  let a = null;
  try { a = sha16(JSON.stringify(args)); } catch { /* 值不可序列化则只记键 */ }
  return { k: keys.slice(0, 24), a };
}

export class TraceLedger {
  constructor(input = {}, logger) {
    this.root = input.root || join(homedir(), ".dsh", "trace-ledger");
    this.enabled = true;          // 写失败后置 false，防止反复砸盘
    this.buffer = [];             // 待落盘记录
    this.chain = new Map();       // ws -> 上一条的哈希（文件内链）
    this.seq = new Map();         // ws -> 事件序号
    this.timer = null;
    this.logger = logger || console;
    this.offFile = join(this.root, "OFF");
    this.lastSweep = join(this.root, ".last-sweep");
    try {
      mkdirSync(this.root, { recursive: true });
      this.sweepOld();
      this.timer = setInterval(() => this.flush().catch(() => {}), 5000);
      if (this.timer.unref) this.timer.unref(); // 不阻止宿主退出
    } catch (e) {
      this.enabled = false;
    }
  }

  // kill switch：root下存在OFF文件即旁路
  get killed() { return existsSync(this.offFile); }

  capture(session, event) {
    if (!this.enabled || this.killed) return;
    const type = event && event.type;
    if (!TYPES.has(type)) return;
    const { sid, cwd } = sessionInfo(session);
    const ws = wsSlug(cwd);
    let d = null;
    if (type === "session") {
      d = { boot: VERSION }; // 判活探针：新会话首事件即留痕
    } else if (type === "turn/start") {
      const data = event.data || {};
      d = { turn: data.turnId ?? data.turn ?? null };
    } else if (type === "tool/ptc-dispatch") {
      const data = event.data || {};
      const shape = argShape(data.arguments);
      const err = data.error || {};
      d = {
        c: data.callId ?? null,
        n: data.name || "?",
        ok: !data.isError,
        ec: data.isError ? (err.code || err.name || "?") : null,
        k: shape.k,
        a: shape.a,
      };
    } else if (type === "approval/decided") {
      const data = event.data || {};
      d = { ap: data.approved ?? data.decision ?? null };
    }
    const s = (this.seq.get(ws) || 0) + 1;
    this.seq.set(ws, s);
    const prev = this.chain.get(ws + "|" + this.dayStamp()) || null;
    const rec = { v: 1, h: prev, t: event.time || new Date().toISOString(), ws, sid, seq: s, e: type, d };
    this.chain.set(ws + "|" + this.dayStamp(), sha16(JSON.stringify(rec)));
    this.buffer.push(rec);
    if (this.buffer.length >= BUF_LIMIT || type === "turn/start") {
      this.flush().catch(() => {});
    }
  }

  dayStamp(d = new Date()) {
    return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  }

  wsDir(ws) { return join(this.root, ws); }

  async flush() {
    if (!this.enabled || this.killed || this.buffer.length === 0) return;
    const pending = this.buffer;
    this.buffer = [];
    const byFile = new Map();
    for (const rec of pending) {
      const file = join(this.wsDir(rec.ws), "ledger-" + this.dayStamp() + ".jsonl");
      if (!byFile.has(file)) byFile.set(file, []);
      byFile.get(file).push(JSON.stringify(rec));
    }
    for (const [file, lines] of byFile) {
      try {
        mkdirSync(join(file, ".."), { recursive: true });
        appendFileSync(file, lines.join("\n") + "\n", "utf8");
      } catch (e) {
        this.enabled = false; // 写失败即停用：账本是观测者，绝不当阻塞者
        try { this.logger.error?.("[trace-ledger] disabled after write failure:", e?.message || e); } catch { }
        return;
      }
    }
  }

  // 90天保留：每天最多扫一次
  sweepOld() {
    try {
      const today = this.dayStamp();
      if (existsSync(this.lastSweep) && readFileSyncSafe(this.lastSweep) === today) return;
      writeFileSync(this.lastSweep, today, "utf8");
      const cutoff = Date.now() - SWEEP_DAYS * 86400000;
      for (const ws of readdirSync(this.root, { withFileTypes: true })) {
        if (!ws.isDirectory()) continue;
        for (const f of readdirSync(join(this.root, ws.name))) {
          if (!/^ledger-\d{4}-\d{2}-\d{2}\.jsonl$/.test(f)) continue;
          const p = join(this.root, ws.name, f);
          if (statSync(p).mtimeMs < cutoff) unlinkSync(p);
        }
      }
    } catch { /* 清理失败不影响采集 */ }
  }

  async dispose() {
    if (this.timer) clearInterval(this.timer);
    await this.flush().catch(() => {});
  }
}

function readFileSyncSafe(p) {
  try { return readFileSync(p, "utf8").trim(); } catch { return ""; }
}
