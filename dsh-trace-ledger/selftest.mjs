// 离线自测：模拟DSH事件流验证账本行为。node selftest.mjs
import { TraceLedger } from "./ledger.mjs";
import { existsSync, mkdirSync, readFileSync, rmSync, utimesSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const ROOT = join(process.cwd(), ".selftest-ledger");
rmSync(ROOT, { recursive: true, force: true });
mkdirSync(ROOT, { recursive: true });

const results = [];
const check = (name, ok, detail) => { results.push([name, ok, detail]); };

const sess = { id: "sess-1", header: { cwd: "D:/work/my-project" } };
const ev = (type, data, time) => ({ type, data, time: time || new Date().toISOString() });

// 1) 正常捕获：session头 + turn + dispatch×3（含1失败）+ approval
const led = new TraceLedger({ root: ROOT }, { error: () => { } });
led.capture(sess, ev("session", {}));
led.capture(sess, ev("turn/start", { turnId: 7 }));
led.capture(sess, ev("tool/ptc-dispatch", { callId: "c1", name: "read", arguments: { file_path: "D:/x/y.md", offset: 1, limit: 100 } }));
led.capture(sess, ev("tool/ptc-dispatch", { callId: "c2", name: "pwsh", arguments: { command: "Get-ChildItem" }, isError: true, error: { code: "FS_NOT_FOUND" } }));
led.capture(sess, ev("user/message", { text: "机密内容不该被记录" })); // 应被白名单丢弃
led.capture(sess, ev("approval/decided", { approved: true }));
await led.dispose();

const wsDir = join(ROOT, "my-project"); // 跟随sess.header.cwd末段
const files = existsSync(wsDir) ? readFileSync(join(wsDir, "ledger-" + new Date().toISOString().slice(0, 10) + ".jsonl"), "utf8") : "";
const lines = files.trim() ? files.trim().split("\n") : [];
check("落盘5条(session+turn+2dispatch+approval)", lines.length === 5, "got " + lines.length);
const msgs = lines.map(l => JSON.parse(l));
check("user/message被丢弃", !msgs.some(m => m.e === "user/message"));
const disp = msgs.filter(m => m.e === "tool/ptc-dispatch");
check("dispatch字段ok/ec/k/a", disp.length === 2 && disp[0].d.ok === true && disp[1].d.ok === false && disp[1].d.ec === "FS_NOT_FOUND" && Array.isArray(disp[0].d.k) && disp[0].d.k.includes("file_path") && typeof disp[0].d.a === "string");
check("参数值不落盘(哈希化)", !files.includes("D:/x/y.md") && !files.includes("Get-ChildItem"));
check("哈希链头为null且逐条链接", msgs[0].h === null && msgs[1].h !== null && msgs[2].h !== null);

// 2) 哈希链可验证
import { createHash } from "node:crypto";
const sha = s => createHash("sha256").update(s).digest("hex").slice(0, 16);
let chainOk = true, prev = null;
for (const l of files.trim().split("\n")) {
  const m = JSON.parse(l);
  if (m.h !== prev) { chainOk = false; break; }
  prev = sha(l);
}
check("链可逐行重算验证", chainOk);

// 3) kill switch
writeFileSync(join(ROOT, "OFF"), "", "utf8");
const led2 = new TraceLedger({ root: ROOT }, { error: () => { } });
led2.capture(sess, ev("tool/ptc-dispatch", { callId: "c9", name: "read", arguments: {} }));
await led2.dispose();
const files2 = readFileSync(join(wsDir, "ledger-" + new Date().toISOString().slice(0, 10) + ".jsonl"), "utf8");
check("OFF文件旁路", files2 === files, "len " + files2.length + " vs " + files.length);
rmSync(join(ROOT, "OFF"), { force: true });

// 4) 90天保留
const oldWs = join(ROOT, "ds02");
mkdirSync(oldWs, { recursive: true });
const old = join(oldWs, "ledger-2020-01-01.jsonl");
writeFileSync(old, "{}\n");
utimesSync(old, new Date("2020-01-01T00:00:00Z"), new Date("2020-01-01T00:00:00Z")); // 保留期按mtime判，把旧文件mtime真设为2020年
rmSync(join(ROOT, ".last-sweep"), { force: true }); // 复位每日清理标记，才能观察到本次清理
const led3 = new TraceLedger({ root: ROOT }, { error: () => { } });
await new Promise(r => setTimeout(r, 200));
check("90天前旧账本被清理", !existsSync(old));
await led3.dispose();

// 5) 写失败自停用
const led4 = new TraceLedger({ root: "Z:\\definitely\\not\\writable" }, { error: () => { } });
led4.capture(sess, ev("tool/ptc-dispatch", { callId: "c1", name: "read", arguments: {} }));
await led4.dispose();
check("写失败不抛异常且停用", led4.enabled === false);

let fail = 0;
for (const [n, ok, d] of results) {
  console.log((ok ? "PASS" : "FAIL") + " " + n + (ok ? "" : "  [" + d + "]"));
  if (!ok) fail++;
}
console.log(fail === 0 ? "ALL PASS" : fail + " FAILED");
// 全过才清理临时目录；失败保留现场便于排查
if (fail === 0) rmSync(ROOT, { recursive: true, force: true });
process.exit(fail === 0 ? 0 : 1);
