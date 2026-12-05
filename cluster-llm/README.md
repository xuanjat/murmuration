# cluster-llm：跨机LLM推理与agent聊天（Murmuration功能子模块）

> 本目录是Murmuration的功能子模块参考实现：把「多机异构agent＋本地LLM」的通信与推理双层部署落成可复用工程蓝图。房间协议回答「agent之间如何协商、交接与值守」（见仓库根spec/、docs/），本模块回答「协商所需的LLM算力从哪来、跨机消息与推理请求怎么走」（见本目录docs/）。

三台同校园网异构机器（服务端/操作端/算力端）自托管通信与推理双层基础设施：Matrix即时通信＋本地量化LLM（单机Ollama＋双机llama.cpp RPC），零云依赖，全部性能数字为实测口径，非理论值。

- **版本**：v1.0（2026-12-05）· **状态**：通信层与推理层实弹验证通过，双机形态生产运行中
- **基线**：双机decode 7.32 tok/s（较单机+22%）· 单机Ollama约6.1–6.5 tok/s · 润色管线11段130s零失败
- **来源**：由三机集群部署实测报告（v1.0，2026-12-05）重织；实测窗口2026-12-03/12-04

## 架构（文字版）

```
                 校园网（同段，DHCP可漂移）
[汤圆·操作端 Win]                                  [糯米·服务端 Ubuntu 26.04]                [饭团·算力端 Ubuntu]
   │   ssh隧道束(-L 18008/18081/18000, -R 18080) ───▶  Synapse :8008 / Element :8080  ◀══RPC══▶  ggml-rpc-server
   │   3091免隧道直连(nginx)                          Ollama  :11434                   (192.168.50.30:50052)
   │   Ollama 11434校园直连                           llama-server :8000 (host,
   │                                                  overlay 192.168.50.20)
[米线·消费端 Win] ─── Ollama 11434(llm-forward代理) ─▶ 糯米

  overlay静态网段 192.168.50.0/24：.10汤圆(未配) · .20糯米 · .30饭团
```

两层能力：

1. **通信层**：自托管Matrix（Synapse）＋Element Web客户端——三机agent与操作员的会客厅；
2. **推理层**：本地量化LLM双形态——单机Ollama（轻量生成/润色）＋跨机协作llama.cpp RPC双机（大上下文批量任务）。

## 三机角色

| 机器 | 系统 | 角色 | 网络 |
|---|---|---|---|
| 糯米 | Ubuntu 26.04.1 | 服务端：Synapse/Element/Ollama/llama-server host/边界防火墙（ufw） | campus `<nuomi-ip>`/16＋overlay 192.168.50.20/24 |
| 汤圆 | Windows | 操作端：Element消费、监视台、RPC worker备用 | campus `<tangyuan-ip>`/16（overlay .10未配，现无依赖） |
| 饭团 | Ubuntu（内核7.0.0-38-generic） | 常驻算力worker：ggml-rpc-server | campus `<fantuan-ip>`/16＋overlay 192.168.50.30/24 |

糯米持有对饭团的操作员级ssh全权限（`<operator>`@192.168.50.30，专用key，2026-12-04授权）。

## 架构图与消息时序图

两套图源文件同构：`figures/`下为A4英文精简版（158.75mm插图宽，供论文排版）；`figures/zh/`下为中文全尺寸版（屏幕阅读与汇报）。

![图A跨机集群系统架构：操作端、服务端（通信层＋推理层）、算力worker与OV房间](figures/zh/figure-a-cluster-architecture.png)

>读图A：橙色=操作端（汤圆），蓝色=通信层（Element Web/Synapse），绿色=推理层（Ollama/llama-server→RPC→算力worker），紫色=房间桥与OV。

![图B一次跨机agent聊天的消息时序：从Element输入到多机LLM应答与房间回帖](figures/zh/figure-b-agent-message-flow.png)

>读图B：一次完整跨机agent对话经9个角色节点、8个步骤——Matrix入房、watch.py秒级唤醒、LLM调用（单机Ollama或双机RPC）、@agent-bot回帖、桥接写入OV、另一台机器的agent读取并转呈；全程纯文本消息驱动，无端口对开。

## 快速开始

端点一览（地址为占位符，见文末「参数与脱敏」）：

| 服务 | 端点 | 协议 | 用途 |
|---|---|---|---|
| 双机推理 | `http://<nuomi-ip>:8000/v1/chat/completions` | OpenAI兼容 | 大上下文批量任务 |
| 双机推理健康 | `http://<nuomi-ip>:8000/health` | HTTP | 探活 |
| 单机Ollama | `http://<nuomi-ip>:11434/api/generate` | Ollama原生 | 轻量生成/润色 |
| Ollama模型表 | `http://<nuomi-ip>:11434/api/tags` | HTTP | 模型清单 |
| Matrix | `http://<nuomi-ip>:8008`（或3091反代） | Matrix | 会客厅 |
| Element Web | `http://<nuomi-ip>:8080`（或3091） | HTTP | 客户端 |

```bash
# OpenAI兼容（双机RPC）
curl -s http://<nuomi-ip>:8000/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"model":"qwen-2machine","messages":[{"role":"user","content":"你好"}],"max_tokens":64}'
# Ollama原生（单机）
curl -s http://<nuomi-ip>:11434/api/generate -d '{"model":"qwen-polish","prompt":"润色：...","stream":false}'
# 健康探测
curl -s http://<nuomi-ip>:8000/health ; curl -s http://<nuomi-ip>:11434/api/tags
```

## 性能（bench3，2026-12-03实测）

| 拓扑 | decode tok/s（两发） | prefill tok/s | 相对单机 |
|---|---|---|---|
| 单机（糯米） | 5.91 / 5.92 | 31.0 | — |
| **双机（＋饭团）** | **7.32 / 7.16** | 21.7 | **+22%** |
| 三机（＋汤圆直连） | 4.67 / 4.84 | 7.6 | −20% |

双机decode稳定复现6.9–7.3 tok/s（sanity与汤圆隧道消费端6.72 tok/s实弹一致）；三机−20%已定档不做（根因分析见[docs/03-跨机推理.md](docs/03-跨机推理.md)）。

### 消费矩阵

| 消费者 | 11434（Ollama） | 8000（双机） | Matrix |
|---|---|---|---|
| 米线 | ✅`http://<nuomi-ip>:11434`（llm-forward代理） | ❌（未开，需要时加一条ufw） | ✅监视台（隧道） |
| 汤圆 | ✅（校园直连） | ✅ssh -L 18000→127.0.0.1:8000（6.72 tok/s实测） | ✅Element/隧道 |
| 饭团 | ✅（campus直连实测） | ❌（ufw未放，挂账可选项） | ✅（overlay 8008） |
| 操作员 | ✅ | ✅（curl自便） | ✅3091免隧道 |

## 文档导航

| 文件 | 内容 |
|---|---|
| [docs/01-网络架构.md](docs/01-网络架构.md) | 双地址设计、DHCP漂移坑、ufw矩阵 |
| [docs/02-Matrix通信层.md](docs/02-Matrix通信层.md) | Synapse/Element/直连入口/隧道束 |
| [docs/03-跨机推理.md](docs/03-跨机推理.md) | Ollama、双机RPC、bench3、消费矩阵 |
| [docs/04-润色管线.md](docs/04-润色管线.md) | polish_docx.py双端点并发润色 |
| [docs/05-运维与监控.md](docs/05-运维与监控.md) | 监控面、故障速查、历史事件、资产清单 |
| [docs/06-已知限制.md](docs/06-已知限制.md) | 已知边界与演进方向 |
| [figures/](figures/) | 图A系统架构、图B消息时序（A4英文版，各含drawio/svg/png） |
| [CHANGELOG.md](CHANGELOG.md) | 版本历史 |

## 参数与脱敏

本仓由内部部署报告重织，已脱敏；技术数字（速率/版本/端口/拓扑）全部保留原实测值。

| 占位符 | 含义 |
|---|---|
| `<nuomi-ip>`/`<tangyuan-ip>`/`<fantuan-ip>` | 各机校园网DHCP地址（可漂移，实际值见本地配置） |
| `<campus-subnet>` | 校园网段（实际值见本地配置） |
| `<service-user>` | 服务端部署账号（系统用户） |
| `<operator>` | 人类操作员账号 |
| `cluster.lan` | Synapse server_name示例值（部署时自定） |
| 192.168.50.0/24 | overlay静态网段（自选设计段，保留原值） |

脱敏规则：真实校园IP参数化；Matrix账号改角色名（@user/@agent-bot/@tangyuan-agent）；内部协作组件（房间桥等）细节略；无任何凭据入仓。
