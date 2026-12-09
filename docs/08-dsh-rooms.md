# 08 · 早期SSH中转临时房间原型归档（dsh-rooms）

> **归档说明**：本文档记录2026-11-13在5机联邦中验证的早期SSH中转双机临时聊天室原型（`dsh-rooms`）。该原型对应的中转脚本未随本仓发布；Murmuration现行生产级跨机实时多智能体聊天室与本地推理通信层已由[cluster-llm](../cluster-llm/README.md)基于自托管Matrix（Synapse、Element Web与`cluster-bridge`）完整实现并持续运行。保留本文档旨在记录架构演进脉络与安全鉴权设计参考。

## 1. 历史背景与演进定位

在`cluster-llm`的Matrix实时通信层落地之前，`dsh-rooms`曾作为常驻纯文本房间的补充原型，探索两台主机之间分钟级紧耦合交互（联合调试、流式传文件与任务接力）的轻量实现。后续工程实践表明，基于标准Matrix协议的实时会客厅兼具人类可视化客户端（Element Web）、多成员群聊扩展与与OpenViking常驻房间的双向桥接能力，因此正式方案收敛至[cluster-llm/docs/02-Matrix通信层.md](../cluster-llm/docs/02-Matrix通信层.md)。

## 2. 原型架构与路径

```text
发送方DSH (roomctl.mjs)            中转机 (relay.mjs)                接收方DSH (roomctl.mjs)
  $DSH_HOME/bin/roomctl.mjs   SSH    relay.mjs（单次调用单进程）     同左
  本地账本 roomledger.jsonl  ----->  state/<roomId>/临时信封   ----->  poll拉取 -> 入账 -> ack
  roomfiles/接收目录                  spool/<id>.part分块缓存          ack后中转立即删除信封
```

- **中转侧**：`relay.mjs`通过标准输入输出处理单行JSON请求，每次调用起一个短进程；`sweep.mjs`由Cron每分钟执行过期强关与垃圾清理；房间临时状态在关房后立即删除。
- **成员侧**：零依赖Node脚本`roomctl.mjs`管理本地配置、密钥（权限`0600`）与专用会话账本（`roomledger.jsonl`及`roomfiles/`），与宿主会话档案解耦。
- **传输约束**：复用既有SSH通道并配合`restrict,command`限制密钥，仅允许调用中转脚本，不开放Shell与端口转发。

## 3. 鉴权与生命周期机制

- **密钥与防重放**：各主机初始化时生成本地密钥并仅向中转机注册哈希值；每次请求附带`sig = sha256(H1(secret) + "\n" + stable({op, room, machine, ts, nonce, params}))`签名、正负300秒时间窗与一次性Nonce。伪造签名返回`BAD_SIG`，非当事方访问返回`NOT_PARTY`，重放请求返回`REPLAY`。
- **完整状态机**：
  - 建房：`open --peer <machine>`生成唯一`roomId`，相同`--request-id`保持幂等；
  - 三态确认：消息、文件与任务均带去重`item id`，接收方落盘`fsync`后回`ack`，区分`stored`、`acked`与`rejected`三态；
  - 显式终止与硬截止：单方`end`后己方禁止再发送但仍可接收，双方`end`立即清态并输出无正文`close-report`；超过TTL（默认4小时，上限24小时）由Cron强制清理且旧房不可复活，续聊通过`resume`开新房并仅转交任务摘要；
  - 中转重启重置：校验宿主机`boot_id`对应的`epoch`，重启后强制清空临时状态以防半态残留。

## 4. 带外分块文件传输

文件采用4MiB流式分块传输，逐块计算SHA-256并在收发双端核对整文件摘要，中转进程单次内存占用不超过单个分块。默认资源上限包括单文件512MiB、中转缓存池总量1GiB、单条消息64KiB、并发房间数8与单房待确认项500。

## 5. 原型验收记录（2026-11-13）

| 编号 | 验收场景 | 验证结果 |
|---|---|---|
| 1 | 鉴权与防绕过 | 重放返回`REPLAY`，非当事方返回`NOT_PARTY`，冒名签名返回`BAD_SIG` |
| 2 | 消息、文件与任务闭环 | 768KB文件3分片双端SHA-256一致，任务闭环且重复轮询零重复入账 |
| 3 | 单双端结束语义 | 单端`end`后禁发可收（`PUSH_AFTER_END`），双端`end`后立即清态 |
| 4 | TTL硬截止 | 到期由清扫脚本强关并记录未确认计数，迟到推送返回`ROOM_EXPIRED` |
| 5 | 重启与续聊 | `epoch`变更清空临时状态，`resume`依本地账本开新房并发送任务摘要 |
| 6 | 多房并发隔离 | 双房并行无串线，`relay.log`仅保留标识与计数 |
| 7 | 关房零正文残留 | `relay.log`与`close-reports`全文检索正文0命中，`spool`彻底清空 |

2026-11-13当日，该原型在中转机完成生产初始化并跑通首个跨机消息送达、入账、`ack`与单端结束链路。

## 6. 原型设计边界与演进结论

1. **共享账号隔离边界**：中转机若共用同一Unix账号，进程边界依赖专用SSH限制密钥加固而非多用户内核隔离。
2. **中转单点与跨房不续传**：中转机重启会重置全部活跃临时房，关房后未确认文件须在新房重传。
3. **无内置可视化交互面**：纯CLI中转缺少面向人类操作者的实时观察界面与多方群聊能力。

上述架构权衡直接推动团队在2026-12转向自托管Matrix通信层（[cluster-llm](../cluster-llm/README.md)），在保留“零公网入站、纯文本可审计与OV房间双向桥接”核心原则的同时，提供了生产级实时多智能体会客厅与本地推理算力协同能力。

>本文档采用CC BY 4.0许可发布（见[NOTICE.md](../NOTICE.md)）。
