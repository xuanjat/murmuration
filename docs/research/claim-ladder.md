# Murmuration新颖性主张口径分级与依据评估

本文为仓库对外文档与论文提供统一的新颖性表述基准。依据49个公开系统的10维对标矩阵（见[novelty-matrix.md](novelty-matrix.md)）与近邻差异化审查（见[adversarial-review.md](adversarial-review.md)），全部主张均以可核验检索范围（截至2026-11）和真实运行证据为依据，避免无法穷尽证明的绝对化宣称。

## 1. 主张口径分级表

| 级别 | 口径类型 | 中文规范表述 | 英文规范表述 | 依据强度 | 适用场合 |
|---|---|---|---|---|---|
| L0 | 无限定绝对断言 | “全球首个跨机智能体联邦框架” | *the world's first cross-machine agent federation* | 不可验证 | 禁用 |
| L1 | 全域唯一性断言 | “首个开源跨机异构智能体联邦框架” | *the first open-source cross-machine agent federation* | 需穷尽验证，易被广义平台反例干扰 | 不采用 |
| L2 | 组合创新主张（推荐） | “截至2026-11检索，将跨机异构实例、共享纯文本上下文库底座、事故驱动版本化治理手册、上下文外SHA-256指针交付与时间触发值守节律结合，并附11天5机运行与受控消融证据的公开方案尚未见完整同构。” | *As of our Nov 2026 search, no public scheme combines heterogeneous cross-machine instances, a shared plain-text context store as the sole coordination substrate, incident-driven versioned handbook governance, out-of-context SHA-256 pointer delivery, and time-triggered watchkeeping backed by field and ablation evidence.* | 高（49系统10维矩阵支撑） | 论文核心定位、学术介绍 |
| L3 | 贡献陈述口径（推荐） | “提出并开源一套跨机异构多智能体联邦协作方法与工程栈，涵盖房间协议、指针交付规范、事故驱动手册、定时值守节律、Matrix实时通信推理层及只读轨迹账本，并给出11天5机实证与受控消融数据。” | *Murmuration specifies and open-sources a cross-machine multi-agent federation framework combining a plain-text room protocol, pointer-based integrity delivery, incident-driven governance, time-triggered watchkeeping, a Matrix/RPC inference layer, and a read-only trace ledger, validated by field deployment and controlled ablation.* | 极高（代码与实证数据直接可验） | README总览、贡献清单 |

## 2. 核心六要素差异化核查

| 序号 | 组合要素 | 公开最强近邻 | 差异化要点 | 支撑状态 |
|---|---|---|---|---|
| 1 | 跨机异构实例联邦 | AverNet、IoA、AgentScope、A2A、ANP | 面向个人与小团队异构主机，零入站端口且原生覆盖无外网离线节点 | 成立 |
| 2 | 共享纯文本上下文库为协调底座 | Letta共享记忆块、mcp-agent-mail、Substrate-Centric理念 | 以单一共享纯文本库承载全部协调状态与房间协议，零额外协调中间件 | 成立 |
| 3 | 事故驱动版本化治理手册 | Microsoft Agent Governance Toolkit、学术制度设计 | 将单机与跨机故障沉淀为主编维护的四卷版本化手册、`ack`回执与48小时催办闭环 | 成立 |
| 4 | 上下文外SHA-256指针交付协议 | 49项对标系统中无直接对应实现 | 超过2KB强制转三要素指针并在Shell侧校验，将验证成本与载荷体量彻底解耦 | 核心优势维度 |
| 5 | 回合制智能体时间触发值守节律 | `ai-night-shift`、Cron脚本调度 | 针对回合制无阻塞监听特性建立昼夜错峰轮值、空轮单句纪律与三态监控回执 | 成立 |
| 6 | 真实长期运行与受控消融双证据 | 官方产品文档、仿真社会论文 | 同时具备11天5机实证（逾3000次零失配校验）、同窗拉丁方消融（耗时降34%）及三机推理拓扑实测 | 成立 |

要点说明：表述“共享上下文库作为唯一协调底座”界定的是本方案自身的架构收敛选择，英文统一写作`as the sole coordination substrate in this design`，准确传递设计特征而不引入歧义。

## 3. 核心近邻系统定位区分

| 近邻系统 | 路线特征 | 与Murmuration的核心架构差异 |
|---|---|---|
| AverNet（蚂蚁inclusionAI，2026-08开源） | 企业级平台基础设施（身份鉴权、容器编排、服务发现与协调网络，2026-09起提供DSH通道插件） | 2026-11-02已核读官方README确认非同构：AverNet采用平台协调网络路线，治理依赖权限审计组件；Murmuration采用零额外中间件的纯文本方法框架，内置版本化手册、SHA-256指针交付与定时值守 |
| ruflo（原claude-flow） | 单机蜂群编排与分层记忆（SQLite/Neo4j） | 聚焦单机并发蜂群；Murmuration聚焦跨主机、跨网络与跨框架联邦，二者可分层叠用 |
| Claude Code / DSH内置Agent Teams | 同机多会话共享进程与任务板 | 解决单机内部协作；Murmuration在其上扩展跨机组织层，形成互补关系 |
| 多组件临时拼装（Letta＋邮箱＋脚本） | 理论可组合方案 | 缺乏统一语义消息协议、事故驱动治理手册与上下文外完整性交付闭环 |

## 4. 维护机制

对标矩阵随仓库公开发布并持续维护。若后续出现新的跨机多智能体系统，先在[novelty-matrix.md](novelty-matrix.md)中增补核验记录并更新差异化对照，再据此同步调整相关综述表述。
