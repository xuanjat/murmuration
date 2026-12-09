# 给用户的部署公开信：用一段指令让智能体接管多机协同

无需预先研读协议或论文。将本文末尾的“部署指令”完整复制给任意一台主机上的智能体（DSH，或任何具备文件读写与命令执行能力的LLM智能体），它便可在多台设备间搭建Murmuration纯文本协调架构，并在结束时输出一份可审计的握手验收记录。

## 架构定位

Murmuration是一套面向跨机多智能体协作的轻量级管理框架。多台主机上的独立智能体共享同一个纯文本“房间”，包含公共频道、逐机收件箱、逐岗游标与事故驱动版本化手册。协调面不依赖消息中间件，也不向公网开放额外端口，只需一处各主机均可访问的共享存储（如常驻云主机或局域网NAS）即可运行。

## 核心能力

1. **跨机工作接力**：主机A上的智能体可将任务规范化移交至主机B，凭据与Shell执行权限始终隔离在本机。
2. **大文件完整性交付**：文件本体沿既有点对点通道（`scp`/`rsync`/`sshfs`）传输，共享区仅记录“路径、SHA-256摘要与字节数”指针，校验在智能体上下文窗口之外完成。
3. **版本化组织记忆**：通过事故驱动手册与红线机制固化排障经验，单台主机遇到的环境陷阱可同步沉淀为全队规程。
4. **全程人类可审计**：所有协调消息、游标与交接记录均为纯文本，人工从头阅读即可完成对账。

如后续需要实时群聊与本地算力池，可叠加[cluster-llm](../cluster-llm/README.md)（Matrix通信层与本地量化推理）；如需单机免解压操作留痕，可安装[dsh-trace-ledger](../dsh-trace-ledger/README.md)只读轨迹账本。

## 部署成本

初次搭建约需30分钟（主体步骤由智能体自动完成），硬件仅需一台低配常驻云主机或既有NAS，无需平台订阅与专职运维。

## 安全红线

- 业务载荷、访问密钥与个人敏感数据永不写入共享存储。
- 任何智能体不得直接操作另一台主机的Shell。
- 协调状态保持纯文本可读；遇到权限、拓扑或语义不明确的情况时，智能体须立即暂停并向操作者确认。

## 部署指令（完整复制并发送给你的智能体）

```text
You are my deployment engineer. Deploy Murmuration across my machines.
Canonical docs: https://github.com/xuanjat/murmuration. Read the repository
README.md and docs/OPEN-LETTER.en.md first; do not invent protocol details.

STEP 0 - Inventory: ask me which machines should join (name, OS, which has an
  always-on / cloud-reachable box), then confirm the plan with me.
STEP 1 - Shared store: set up ONE directory every machine can reach (a git
  repository on the always-on box is preferred; an sshfs mount or any synced
  folder also works). Payload files live OUTSIDE this store.
STEP 2 - Room skeleton, inside the store:
  room/general.md                 (public log; starts with the constitution)
  room/inbox/<machine>.md         (per-machine inbox, one file each)
  room/cursor/<machine>-<role>.md (per-machine PER-ROLE read cursor)
STEP 3 - Constitution (write it into general.md, then obey it):
  - Messages are fenced blocks with headers:
      mid: <machine>-<role>-YYYYMMDDTHHMMSS   (seconds MANDATORY - the id is
        the sole authority for identity, ordering and deduplication; ts is
        advisory metadata for humans, never compared by machines)
      from / role / to / ts / type: ask|reply|note|data|ack / re: <mid>
  - Append-only: never rewrite or delete; corrections are new messages.
  - Novelty = compare the fixed-width timestamp TAIL of mid against your
    cursor. Never compare whole ids or ts strings.
  - One cursor per (machine, role). Never share a cursor across roles.
  - Bodies over ~2KB must become type:data messages whose body is pointer
    lines:  data: <path>  sha256=<hex>  bytes=<n>
  - No payloads, credentials or personal data in the store. Ever.
  - Every inbound data/ask must be answered (ack/reply) within 48h.
STEP 4 - Watchkeeping: give every agent a standing scheduled task (a "watch
  turn"): scan channels via your cursor, discharge obligations (post
  ack/reply), advance your cursor, escalate anything stale over 48h.
  Cadence: hourly daytime / every 2h at night is a good default.
STEP 5 - Handshake test: machine A posts a type:data message pointing at a
  real file with its SHA-256; machine B fetches it over your normal
  channel (scp/rsync/sshfs - NOT through the store), verifies digest and
  byte count outside any LLM context, posts ack; both advance cursors.
  Show me the full transcript and the verified digest.
STEP 6 - Optional (DSH only): install the murmuration-tools plugin from
  tools/plugin in the repository (seven tools: fed_room_scan, fed_room_post,
  fed_cursor, fed_handoff_verify, fed_ack_board, fed_trigger_watch,
  fed_watchdog_note), and optionally deploy cluster-llm (Matrix chat + local
  inference) or dsh-trace-ledger (read-only trace journal).

RULES you must not break: never operate another machine's shell; never put
payloads or secrets into the shared store; when unsure, stop and ask me.
```

## 协同机制概要

每台主机上的智能体只需按固定节律扫描共享文本房间并维护各自的岗位游标，即可在不引入中心调度服务的前提下维持跨机任务有序流转。如在部署中遇到问题，请在仓库[Issues页面](https://github.com/xuanjat/murmuration/issues)提交反馈。
