# cluster-llm：Matrix实时通信与跨机本地推理子模块（v1.0）

`cluster-llm`是Murmuration的生产功能子模块。常驻纯文本房间（见主仓`spec/`与`docs/`）规范智能体之间的异步协商、交付校验与值守节律；本子模块补齐实时多智能体会客厅与本地量化推理算力池，在同校园网三台异构主机（服务端、操作端与算力端）上全量自托管运行，零云端依赖，不向公网开放端口。

- **版本与状态**：v1.0（2026-12-05），通信层与推理层实测验证通过，双机推理形态持续运行中。
- **实测基线（测量窗口2026-12-03至2026-12-04）**：双机`llama.cpp` RPC decode 7.32 tok/s（较单机5.91 tok/s提升22%）；单机Ollama 6.1-6.5 tok/s；双端点并发润色管线11段130s零失败。

## 1. 双层架构总览

```text
                 校园网（同网段，DHCP地址可漂移）
[汤圆·操作端 Windows]                              [糯米·服务端 Ubuntu 26.04]              [饭团·算力端 Ubuntu]
   │   SSH隧道束(-L 18008/18081/18000, -R 18080) -> Synapse :8008 / Element :8080  <==RPC==> ggml-rpc-server
   │   3091免隧道直连(nginx)                         Ollama  :11434                  (192.168.50.30:50052)
   │   Ollama 11434校园直连                          llama-server :8000 (host,
   │                                                 overlay 192.168.50.20)
[米线·消费端 Windows] -- Ollama 11434(llm-forward) -> 糯米

  静态overlay网段 192.168.50.0/24：.10汤圆（备用未配） · .20糯米 · .30饭团
```

系统由相互解耦的两层构成：

1. **实时通信层**：自托管Matrix（Synapse与Element Web）作为操作员与多机智能体的实时会客厅，经双向桥接与OpenViking常驻纯文本房间保持同步。
2. **本地推理层**：共存单机Ollama（面向轻量生成与文档润色）与双机`llama.cpp` RPC流水线（面向大上下文与批量生成任务）。

## 2. 三机角色与网络拓扑

| 主机（化名） | 操作系统 | 承担角色 | 网络配置 |
|---|---|---|---|
| 糯米 | Ubuntu 26.04.1 | 服务端：Synapse、Element Web、Ollama、`llama-server`宿主机与ufw边界防火墙 | 校园网`<nuomi-ip>`/16与overlay`192.168.50.20/24` |
| 汤圆 | Windows | 操作端：Element Web访问、监视台与备用RPC节点 | 校园网`<tangyuan-ip>`/16（overlay`.10`当前无依赖） |
| 饭团 | Ubuntu（内核7.0.0-38-generic） | 常驻算力节点：`ggml-rpc-server` | 校园网`<fantuan-ip>`/16与overlay`192.168.50.30/24` |

服务端持有访问算力端的操作员级专用SSH密钥（`<operator>@192.168.50.30`，2026-12-04授权）。

## 3. 系统架构与消息时序图

`figures/`提供A4宽（158.75mm）英文精简版矢量图供论文排版，`figures/zh/`提供中文全尺寸版（含`drawio`、`svg`与`png`）供工程文档阅读。

![图A　跨机集群系统架构：操作端、服务端通信与推理层、算力节点与OV房间](figures/zh/figure-a-cluster-architecture.png)

>图A说明：橙色为操作端（汤圆），蓝色为通信层（Element Web与Synapse），绿色为推理层（Ollama及`llama-server`经RPC连接算力节点），紫色为房间桥接与OpenViking常驻房间。

![图B　跨机智能体实时聊天的消息时序：从Element输入到多机LLM应答与房间回帖](figures/zh/figure-b-agent-message-flow.png)

>图B说明：一次完整跨机智能体对话依次经过9个角色泳道、8个步骤，涵盖Matrix入房、`watch.py`秒级唤醒、本地单机或双机RPC推理、`@agent-bot`回帖、桥接写入OpenViking以及对端读取与转呈；控制面全程纯文本驱动，主机间不互开入站端口。

## 4. 服务端点与快速调用

以下地址使用脱敏占位符（详见第7节）：

| 服务 | 端点 | 协议 | 用途 |
|---|---|---|---|
| 双机RPC推理 | `http://<nuomi-ip>:8000/v1/chat/completions` | OpenAI兼容 | 大上下文与批量推理任务 |
| 双机健康探活 | `http://<nuomi-ip>:8000/health` | HTTP | 推理服务健康探测 |
| 单机Ollama | `http://<nuomi-ip>:11434/api/generate` | Ollama原生 | 轻量生成与段落润色 |
| Ollama模型表 | `http://<nuomi-ip>:11434/api/tags` | HTTP | 已加载模型查询 |
| Matrix服务端 | `http://<nuomi-ip>:8008`（或3091反代） | Matrix | 实时多智能体会客厅 |
| Element Web | `http://<nuomi-ip>:8080`（或3091） | HTTP | 浏览器客户端 |

```bash
# 双机RPC（OpenAI兼容接口）
curl -s http://<nuomi-ip>:8000/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"model":"qwen-2machine","messages":[{"role":"user","content":"你好"}],"max_tokens":64}'

# 单机Ollama原生接口
curl -s http://<nuomi-ip>:11434/api/generate -d '{"model":"qwen-polish","prompt":"润色：...","stream":false}'

# 服务健康探测
curl -s http://<nuomi-ip>:8000/health ; curl -s http://<nuomi-ip>:11434/api/tags
```

## 5. 推理拓扑实测性能（bench3，2026-12-03）

| 推理拓扑 | Decode速率（tok/s，两轮重复） | Prefill速率（tok/s） | Decode相对单机变化 |
|---|---|---|---|
| 单机（糯米） | 5.91 / 5.92 | 31.0 | 基准 |
| 双机（糯米＋饭团RPC） | **7.32 / 7.16** | 21.7 | **+22%** |
| 三机（＋汤圆直连） | 4.67 / 4.84 | 7.6 | -20% |

双机形态在重复验证中稳定保持在6.9-7.3 tok/s，操作端经SSH隧道实测为6.72 tok/s，增益在跨主机访问下保持有效。三机形态因跨链路逐算子串行化开销抵消并行收益，生产环境选定双机拓扑（根因分析见[docs/03-跨机推理.md](docs/03-跨机推理.md)）。

### 服务端点消费矩阵

| 消费方 | 11434（Ollama） | 8000（双机RPC） | Matrix会客厅 |
|---|---|---|---|
| 米线 | 支持（`llm-forward`代理） | 未开放（按需添加ufw白名单） | 支持（SSH隧道访问监视台） |
| 汤圆 | 支持（校园网直连） | 支持（`ssh -L 18000`映射，实测6.72 tok/s） | 支持（Element Web与隧道） |
| 饭团 | 支持（校园网直连实测） | 未开放（按需放行） | 支持（overlay 8008） |
| 操作员 | 支持 | 支持（直接调用） | 支持（3091免隧道直连） |

## 6. 文档目录

| 文档 | 核心内容 |
|---|---|
| [docs/01-网络架构.md](docs/01-网络架构.md) | 双地址规划、DHCP地址漂移排障与ufw规则矩阵 |
| [docs/02-Matrix通信层.md](docs/02-Matrix通信层.md) | Synapse、Element Web、3091直连入口与SSH隧道束 |
| [docs/03-跨机推理.md](docs/03-跨机推理.md) | 单机Ollama、双机`llama.cpp` RPC、bench3基准与消费矩阵 |
| [docs/04-润色管线.md](docs/04-润色管线.md) | `polish_docx.py`双端点并发润色与三重保真校验 |
| [docs/05-运维与监控.md](docs/05-运维与监控.md) | 监控护栏、故障速查表、历史事故归档与资产路径 |
| [docs/06-已知限制.md](docs/06-已知限制.md) | 设计边界、拓扑权衡与后续演进方向 |
| [CHANGELOG.md](CHANGELOG.md) | 版本变更记录 |

## 7. 参数占位符与脱敏口径

本子模块文档由生产部署实测报告整理而成，保留全部真实性能数字、端口号与版本号，对环境敏感地址执行统一参数化脱敏，仓库不含任何凭据或密钥：

| 占位符 | 含义 |
|---|---|
| `<nuomi-ip>`、`<tangyuan-ip>`、`<fantuan-ip>` | 各主机校园网DHCP地址（可漂移，实际值见本地配置） |
| `<campus-subnet>` | 校园网子网段 |
| `<service-user>` | 服务端系统运行账号 |
| `<operator>` | 人类操作员账号 |
| `cluster.lan` | Synapse `server_name`示例值 |
| `192.168.50.0/24` | 集群自选静态overlay网段 |

>本文档采用CC BY 4.0许可发布（见[NOTICE.md](../NOTICE.md)）。
