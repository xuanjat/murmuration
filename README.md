<h1 align="center">
  <img src="assets/logo.svg" alt="Murmuration标志" width="128" height="128"><br/>
  Murmuration
</h1>

<p align="center">
  <strong>面向跨机异构多智能体的语义级协调与联邦协作框架</strong><br/>
  <a href="README.en.md">English</a> · <a href="docs/OPEN-LETTER.md">部署指南（公开信）</a> · <a href="docs/DEMO.md">单机演示</a> · <a href="paper/arxiv/main.pdf">存档论文（PDF）</a>
</p>

Murmuration是一套面向跨机异构大语言模型智能体（LLM-agent）的联邦协作方法与工程框架。多台异构主机上的独立智能体实例无需彼此开放入站端口，也无需部署专用消息中间件，即可通过一个共享纯文本上下文库完成异步协调、大文件完整性交付、事故驱动治理与定时值守。

框架由三个层次组成：
1. **常驻纯文本协调面**（`spec/`、`docs/`、`templates/`、`reference/`、`tools/`）：以共享纯文本房间承载意图、指针与治理规则，载荷始终留在智能体上下文窗口之外。
2. **实时通信与本地推理层**（[cluster-llm/](cluster-llm/README.md)，v1.0）：以自托管Matrix（Synapse与Element Web）构成三机实时会客厅并与常驻房间双向桥接，同时以单机Ollama和双机`llama.cpp` RPC提供无云依赖的本地量化推理算力。
3. **单机只读观测层**（[dsh-trace-ledger/](dsh-trace-ledger/README.md)，v0.1.0）：以代码级白名单与哈希链JSONL日志记录单机会话元数据，正文与参数值永不落盘，为下游经验收割提供免解压直读数据源。

## 问题定义

现有智能体系统大多围绕单实例、单会话与单设备设计。当个人研究者或小团队同时在Windows工作站、云端服务器、局域网算力节点与无外网隔离机上运行多个智能体实例时，协作面临三类结构性障碍：

1. **跨机协调断裂**：独立实例间缺乏统一的协调语义层，跨设备任务交接依赖人工复制转达，工作状态无法跨主机、跨工作区连续流转。
2. **组织记忆断裂**：单次会话结束后操作经验与故障教训随之消散，难以沉淀为版本化、可审计的共享规范，自动化值守与长周期接力无法闭环。
3. **跨机信任边界缺失**：开放入站端口、远程Shell直连或共享凭据会扩大设备攻击面，使跨机操作难以审计与回滚。

Murmuration通过纯文本协调面解决上述问题。只要运行环境支持UTF-8文本读写，任意框架的智能体均可接入联邦；设备间不互开端口，凭据与业务载荷不进入共享库；通信与推理扩展能力由独立模块按需叠加。

## 架构总览与语义传输模型

![Murmuration框架总览：纯文本协调面、指针交付流程与扩展层](assets/figures/fig1-overview.png)

>图注：跨机异构节点仅将消息头、内容寻址指针与治理文本写入共享协调面，业务载荷通过既有文件通道在上下文窗口外传输并校验。详细形式化推导见[docs/07-transport-model.md](docs/07-transport-model.md)。

在多智能体联邦中，稀缺资源不是网络带宽，而是上下文窗口的注意力质量与词元开销。Murmuration将协调协议设计在语义层，由五项机制构成：

- **共享上下文库底座**：所有联网节点经出站SSH隧道访问同一共享上下文库（如OpenViking），离线节点通过邻机中继接入。所有协调记录均为可审计纯文本（详见[docs/01-architecture.md](docs/01-architecture.md)）。
- **只追加房间协议与五类言语行为**：房间包含公共频道`general.md`、逐机收件箱`inbox/<machine>.md`与逐岗游标`cursor/<machine>-<role>.md`；消息限定为`ask`、`reply`、`note`、`data`与`ack`五类言语行为，以精确到秒的`mid`作为唯一排序与去重依据（详见[spec/room-protocol.md](spec/room-protocol.md)）。
- **指针替代载荷与上下文外校验**：超过2KB的内容转为`data`指针消息（路径、SHA-256摘要与字节数），文件本体经既有点对点通道传输并在Shell侧完成逐文件摘要校验，仅将校验摘要回传上下文，单次交付上下文开销保持在消息头量级$O(H)$（详见[spec/handoff-manifest.md](spec/handoff-manifest.md)）。
- **岗位体系与事故驱动治理手册**：通过外交官、机械师、主编与协调员等命名岗位实现一机多岗分账；四卷版本化手册（总则红线、跨机经验、事故档案、协作分发）中的每条红线均可追溯至真实运行事故，并配合`ack`义务板与48小时升级机制维持闭环（详见[docs/02-roles.md](docs/02-roles.md)与[docs/03-governance.md](docs/03-governance.md)）。
- **时间触发值守节律**：面向回合制智能体无法阻塞监听的特征，采用日程驱动值守（默认白天1小时、夜间2小时），每次值班按固定清单扫描游标、清偿义务并汇报状态（详见[docs/04-watchkeeping.md](docs/04-watchkeeping.md)）。

| 对比维度 | 消息队列（如Kafka） | 服务间RPC（如A2A） | 通用IM与邮件 | Murmuration |
|---|---|---|---|---|
| 协调面新增组件 | 需独立Broker集群 | 需常驻服务端与入站端口 | 依赖第三方平台账号 | 零新增中间件（复用共享上下文库） |
| 单次交付上下文开销 | $O(\text{载荷})$ | $O(\text{载荷})$ | $O(\text{载荷})$ | $O(\text{消息头与指针})$ |
| 千文件级交付校验 | 附件或编码载荷进上下文 | 消息体承载载荷 | 附件人工核对 | 指针清单配合上下文外SHA-256校验 |
| 异构运行时接入条件 | 专用客户端SDK | 协议栈与接口适配 | 平台账号与格式适配 | 具备UTF-8文本读写能力 |
| 离线与无外网节点 | 不支持 | 不支持 | 不支持 | 支持（中继或出站隧道） |
| 审计与溯源机制 | 依赖外部日志组件 | 需自行构建 | 平台黑箱存储 | 只追加纯文本与SHA-256原生溯源 |
| 组织治理机制 | 无内置机制 | 无内置机制 | 无内置机制 | 版本化手册、事故红线与义务回执 |

## 实证结果与存档论文

框架在真实多机部署与受控实验中得到验证，完整形式化定义与实证分析收录于存档论文《Murmuration: Federating LLM Agents Across Machines with Nothing but Text》（IEEEtran期刊双栏排版，9页5图1表，31条参考文献）：[paper/arxiv/main.pdf](paper/arxiv/main.pdf)（PDF全文）与[paper/main.md](paper/main.md)（Markdown源文）。

### 1. 受控消融实验（单会话A0与房间联邦A1）

在同时间窗口拉丁方设计下（6项抽象任务、3轮重复、共36次运行，相同模型与宿主），A1联邦方案将单轮完工时间（makespan）从215.0s降至141.7s（提速1.52倍，耗时降低34%，轮间方差缩小至三分之一），两臂校验首次通过率均为18/18，全程零人工干预、零执行回退。在约2KB的小载荷测试尺度下，A1因固定房间指针读取（1439B/任务）多消耗1.3轮次与57%上下文字节；随着交付载荷增大，固定头开销占比按命题1单调下降。完整数据与脚本见[docs/experiments/ablation-results/](docs/experiments/ablation-results/)。

![受控消融实验结果：单会话A0与房间联邦A1在完工时间、任务时延、上下文字节与轮次上的对比](docs/experiments/ablation-results/fig3-ablation.png)

### 2. 跨机真实运行案例（脱敏）

2026-10-22至2026-11-02期间，5台异构主机（Windows工作站、云端共享库宿主、局域网算力机、宿舍主机与无外网隔离机）连续运行本框架11天。窗口内协议向后兼容演进4个小版本（v1.0至v1.4），覆盖8类岗位与18条角色游标，共流转283条结构化消息（日均26条，峰值49条），包含37次`data`交付与89次`ack`/`reply`回执，完成逾3000次逐文件SHA-256校验且零失配（单批最大超过1300个文件）；共享手册沉淀至v2.1.2（45条跨机经验、15条红线与13起事故档案）。窗口关闭后至2026-11-24，联邦扩展至6台主机，验证了长时失联按手册恢复、无SSH受限节点经资源区接入，以及房间协议在DSH与OpenAI Codex CLI之间的零改动跨框架复用。详见[case-study/timeline.md](case-study/timeline.md)与[case-study/metrics.md](case-study/metrics.md)。

## 生产功能子模块

### 1. cluster-llm：Matrix实时通信与跨机本地推理（v1.0）

常驻纯文本房间承担异步组织协调，[cluster-llm/](cluster-llm/README.md)提供配套的实时多智能体会客厅与本地量化推理算力。系统在同校园网三台异构主机（服务端、操作端与算力端）上全量自托管运行，零云端依赖、不向公网开放端口：

- **实时通信层**：自托管Matrix（Synapse与Element Web）作为操作员与多机智能体的实时会客厅；`watch.py`以长轮询实现秒级会话唤醒，`cluster-bridge`负责Matrix房间与OpenViking常驻房间之间的双向消息同步。
- **本地推理层**：同时运行单机Ollama（6.1-6.5 tok/s，面向轻量生成与文档润色）与跨机`llama.cpp` RPC双机流水线（decode 7.32 tok/s，较单机5.91 tok/s提升22%；三机形态为4.67 tok/s，下降20%）。实测表明跨机推理联邦属于拓扑选择问题，而非节点数单调递增曲线；基于双端点的批量文档润色管线实测11段130s零失败。

![跨机集群系统架构：操作端、服务端通信与推理层、算力节点与OV房间](cluster-llm/figures/zh/figure-a-cluster-architecture.png)

![跨机智能体实时聊天的消息时序：从Element输入到多机LLM应答与房间回帖](cluster-llm/figures/zh/figure-b-agent-message-flow.png)

完整六章工程手册（网络架构、Matrix通信层、跨机推理、润色管线、运维监控与设计边界）及中英文图集见[cluster-llm/README.md](cluster-llm/README.md)。

### 2. dsh-trace-ledger：DSH只读轨迹账本插件（v0.1.0）

[dsh-trace-ledger/](dsh-trace-ledger/README.md)承担联邦的单机侧观测职责，解决会话档案默认zstd压缩导致故障与操作规律难以及时统计的问题。插件在事件发生时直接生成按工作区、按日分片的JSONL只读流水，并将隐私保护落实为代码级硬约束：

- **白名单与脱敏采集**：仅记录`session`、`turn/start`、`tool/ptc-dispatch`与`approval/decided`四类元数据事件，正文与参数值永不落盘（工具参数仅保留深度不超过2、数量不超过24的键名路径及参数整体SHA-256前16位）。
- **哈希链与故障隔离**：每条记录以`h`字段链接前序记录摘要，支持逐行离线完整性核验；采用50条、5秒与轮次边界三条件批写，提供90天自动清理与空`OFF`文件一键急停，写失败自动停用且不阻塞宿主退出。

安装流程、数据Schema与9项自检说明见[dsh-trace-ledger/docs/技术手册.md](dsh-trace-ledger/docs/技术手册.md)。

## 相关工作定位

- **与单机多智能体编排的关系**：DSH内置Agent Teams、Claude Code Agent Teams与ruflo等工具面向单机共享进程与工作目录内的并发协作；Murmuration面向跨主机、跨网络边界与跨运行时的独立实例联邦，二者可分层叠用（单机内用Teams，跨机间用Murmuration）。
- **与同期Super-agent架构的关系**：DeepSeek Harness团队提出的Super-agent聚焦单组织内部的Router/Worker双层架构、事件驱动与上下文溢写机制；Murmuration与之互补，规范独立实例之间的跨机组织协作、交付校验与值守接口（详细对照见[docs/superagent-comparison.md](docs/superagent-comparison.md)）。
- **与平台级多智能体基础设施的关系**：AverNet与A2A等方案构建平台化身份、发现与服务端点路由设施；Murmuration将依赖收敛至单一纯文本共享存储，以轻量级治理手册与上下文外校验实现零运维部署。49个系统在10个维度上的对标分析见[docs/research/novelty-matrix.md](docs/research/novelty-matrix.md)。

## 快速开始

- **5秒单机演示（零安装）**：运行`node tools/demo/demo.mjs`，在临时目录中完整演示建房、指针投递、上下文外SHA-256校验与`ack`义务清偿（说明见[docs/DEMO.md](docs/DEMO.md)）。
- **向多机环境一键部署**：将[docs/OPEN-LETTER.md](docs/OPEN-LETTER.md)末尾的部署指令交给任意具备文件读写与命令执行能力的智能体，约30分钟可完成跨机建房与首次握手验收；手动接入步骤见[docs/05-onboarding.md](docs/05-onboarding.md)。

## 仓库结构

```text
murmuration/
├── README.md / README.en.md          项目中英文总览
├── spec/                             房间协议与指针交付规范（room-protocol、handoff-manifest）
├── docs/                             架构、岗位、治理、值守、接入、教训、传输模型、Super-agent对照
│   ├── 08-dsh-rooms.md               早期SSH中转临时房间原型归档（现行实时通信层由cluster-llm承担）
│   ├── research/                     49系统对标矩阵、自然消融与检索记录
│   └── experiments/ablation-results/ A0与A1受控消融原始数据、绘图脚本与记录
├── cluster-llm/                      生产子模块：Matrix实时通信与Ollama/llama.cpp RPC跨机推理（v1.0）
├── dsh-trace-ledger/                 生产子模块：DSH只读元数据轨迹账本插件（v0.1.0）
├── case-study/                       11天5机脱敏运行时间线与指标台账
├── paper/                            存档论文（IEEEtran 9页5图PDF、Markdown与LaTeX源文）
├── reference/                        生产参考工具handbook.mjs
├── templates/                        AGENTS、手册、红线清单与建房初始化模板
├── tools/                            7工具DSH插件包（tools/plugin/）与单机演示脚本（tools/demo/）
└── assets/                           框架标志与核心矢量图件
```

## 演进现状与后续方向

- **已落地成果**：常驻纯文本协调框架（协议v1.4、四卷手册模板、参考工具与11天5机实证）、受控消融数据与9页存档论文、7工具DSH插件包（[tools/plugin/](tools/plugin/)）、`cluster-llm` v1.0（Matrix实时会客厅与跨机推理池）、`dsh-trace-ledger` v0.1.0（只读轨迹账本）。
- **后续方向**：推进`tools/plugin/`插件包与`dsh-trace-ledger`经验收割流水线的自动化联动；扩展跨框架适配样例与英文技术手册覆盖范围；探索面向大规模成员的协议v2服务端去重与细粒度权限隔离。

## 许可与声明

代码（含`reference/`、`tools/`与`dsh-trace-ledger/`）采用MIT许可，文档与图件采用CC BY 4.0许可（详见[NOTICE.md](NOTICE.md)）。本项目为独立开源研究项目，与DeepSeek或OpenViking官方无隶属关系；案例中的主机名称均已脱敏处理。作者：tlf。
