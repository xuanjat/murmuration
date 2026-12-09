# Murmuration 49系统×10维对标矩阵（Novelty Matrix）

- 检索窗口：2026-11-02（AverNet官方README于同日经GitHub API补充核验），检索明细见[search-log.md](search-log.md)。
- 符号图例：`●`完整具备 ｜ `◐`部分具备或可扩展实现 ｜ `○`未具备 ｜ `?`本轮未核实。
- 评估维度：
  1. 跨机与跨网络拓扑；
  2. 协作底座（共享存储、消息总线、文件或平台）；
  3. 长期性（常设组织对比单次任务）；
  4. 角色体系（含一机多岗分账）；
  5. 治理机制（版本化手册、事故驱动红线）；
  6. 交付完整性协议（SHA-256摘要与通道纪律）；
  7. 值守与唤醒模式（回合制定时轮值）；
  8. 人在环（HITL审批与授权边界）；
  9. 隐私边界纪律；
  10. 真实运行证据（时长与规模）。

## 参考基线：Murmuration

| 系统 | ① | ② | ③ | ④ | ⑤ | ⑥ | ⑦ | ⑧ | ⑨ | ⑩ |
|---|---|---|---|---|---|---|---|---|---|---|
| **Murmuration** | ● 5台异构主机零入站端口，含无外网节点 | ◐ 单一共享纯文本上下文库＋房间协议（超过2KB转指针） | ● 常设跨任务组织（10-22起持续运行） | ● 8类岗位＋一机多岗分账游标 | ● 4卷版本化手册＋主编制度＋48h催办＋事故反推红线 | ● 外交官统一外发＋上下文外SHA-256与字节双校验 | ● 回合制定时值守（白天1h、夜间2h、分钟错峰） | ◐ 决策点人工拍板＋红线授权边界 | ◐ 载荷、凭据与个人文件永不入共享库 | ● 11天5机实证＋受控消融（36运行）＋三机推理实测 |

## A. 单机多智能体编排框架（15项）

| 序号 | 系统 | ① | ② | ③ | ④ | ⑤ | ⑥ | ⑦ | ⑧ | ⑨ | ⑩ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | AutoGen / AG2 | ◐ 进程内为主，v0.4可分布 | Actor消息传递 | ○ 单任务 | ◐ 代码定义角色 | ○ | ○ | ○ | ◐ Human Proxy | ○ | ◐ 社区规模 |
| 2 | CrewAI | ○ | 进程内编排 | ○ | ● Crew角色 | ○ | ○ | ○ | ◐ | ○ | ◐ |
| 3 | LangGraph | ◐ 可部署服务 | 状态图＋检查点 | ◐ 持久化检查点 | ◐ Supervisor | ○ | ○ | ◐ 可外接定时 | ◐ Interrupt | ○ | ◐ |
| 4 | MetaGPT | ○ | 消息与文档流 | ○ | ● SOP角色 | ◐ 静态SOP | ○ | ○ | ○ | ○ | ◐ |
| 5 | ChatDev | ○ | 对话链 | ○ | ● 软件公司角色 | ◐ | ○ | ○ | ○ | ○ | ◐ |
| 6 | CAMEL | ○ | 角色扮演对话 | ○ | ◐ | ○ | ○ | ○ | ○ | ○ | ◐ |
| 7 | AgentVerse | ○ | 仿真环境 | ○ | ◐ | ○ | ○ | ○ | ◐ | ○ | ◐ |
| 8 | Magentic-One / Magentic编排 | ○ | 编排器消息 | ○ | ● 专才角色 | ○ | ○ | ○ | ◐ | ○ | ● 微软官方 |
| 9 | OpenAI Swarm（至Agents SDK） | ○ | 进程内交接 | ○ | ◐ | ○ | ○ | ○ | ○ | ○ | ● 官方框架 |
| 10 | XAgent | ○ | 双层智能体 | ○ | ◐ | ○ | ○ | ○ | ◐ | ○ | ◐ |
| 11 | agentUniverse（蚂蚁） | ○ | PMEMA协作 | ○ | ● 角色与团队 | ○ | ○ | ○ | ◐ | ○ | ◐ |
| 12 | Coze Studio（开源版） | ◐ 单实例自托管 | 平台（编排＋知识库） | ◐ 长期会话 | ◐ | ○ | ○ | ○ | ◐ | ◐ 平台侧 | ● 大规模生产 |
| 13 | OpenHands | ◐ 沙箱可分布 | 工程平台 | ○ | ◐ | ○ | ○ | ○ | ◐ | ○ | ● |
| 14 | AutoGPT Platform | ◐ 云或自托管 | 模块编排 | ◐ | ◐ | ○ | ○ | ◐ | ○ | ○ | ● |
| 15 | SuperAGI | ◐ | 平台＋资源管理 | ◐ | ◐ | ○ | ○ | ○ | ◐ | ○ | ◐ 待核 |

出处索引（1-15）：
1. AG2（原AutoGen）：https://github.com/ag2ai/ag2 （5,040星）；原仓：https://github.com/microsoft/autogen
2. CrewAI：https://github.com/crewAIInc/crewAI （60,420星）
3. LangGraph：https://github.com/langchain-ai/langgraph （44,334星）
4. MetaGPT：https://github.com/FoundationAgents/MetaGPT （71,135星）
5. ChatDev：https://github.com/OpenBMB/ChatDev （34,642星）；ACL 2024 https://aclanthology.org/2024.acl-long.810/
6. CAMEL：https://github.com/camel-ai/camel （18,007星）
7. AgentVerse：https://github.com/OpenBMB/AgentVerse （5,167星）
8. Magentic编排：https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/magentic
9. OpenAI Swarm：https://github.com/openai/swarm （22,094星）
10. XAgent：https://github.com/OpenBMB/XAgent
11. agentUniverse：https://github.com/agentuniverse-ai/agentuniverse
12. Coze Studio：https://github.com/coze-dev/coze-studio （21,793星）
13. OpenHands：https://github.com/OpenHands/OpenHands （92,493星）
14. AutoGPT Platform：https://github.com/Significant-Gravitas/AutoGPT
15. SuperAGI：https://github.com/TransformerOptimus/SuperAGI （定位细节待核）

## B. 跨机网络化协作与协议（12项）

| 序号 | 系统 | ① | ② | ③ | ④ | ⑤ | ⑥ | ⑦ | ⑧ | ⑨ | ⑩ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 16 | A2A协议 | ● 跨网络HTTP RPC | AgentCard任务协议 | ○ 按任务会话 | ○ | ○ | ○ | ○ | ○ | ◐ 鉴权 | ● 基金会多厂商 |
| 17 | MCP | ◐ C/S可跨机 | 工具与上下文协议 | ○ | ○ | ○ | ○ | ○ | ○ | ◐ | ● 事实标准 |
| 18 | ANP | ● 广域跨主体互联 | DID（`did:wba`）协议协商 | ◐ 常设网络愿景 | ○ | ○ | ○ | ○ | ○ | ◐ DID身份 | ◐ 社区阶段 |
| 19 | Agora | ? | ? 互操作试验 | ? | ? | ? | ? | ? | ? | ? | ? |
| 20 | BeeAI | ◐ 局域多框架互操作 | 平台与框架（A2A） | ○ | ○ | ○ | ○ | ○ | ○ | ◐ | ◐ |
| 21 | AgentScope | ● RPC分布式部署 | 消息传递与`msghub` | ○ | ◐ | ○ | ○ | ○ | ◐ | ○ | ● 论文与仿真 |
| 22 | IoA | ● 异构互联网组网 | C/S消息服务 | ○ 按任务 | ◐ | ○ | ○ | ○ | ○ | ○ | ◐ 论文级 |
| 23 | AverNet（蚂蚁inclusionAI） | ● 分布式协调平台 | 协调网络＋容器集群 | ● 常驻组织（12 BG生产） | ◐ 组队与关系 | ◐ 权限与审计组件，非版本化手册 | ○ 无SHA-256指针协议 | ◐ 常驻服务，非回合制值守 | ◐ Web UI人机协作 | ◐ 权限安全演进中 | ● 蚂蚁12 BG生产 |
| 24 | AgentOS | ◐ HTTP进程管理 | 进程与HTTP | ◐ 长驻守护 | ○ | ○ | ○ | ◐ 生命周期调度 | ○ | ○ | ◐ |
| 25 | OpenMOSS | ? 自组织协作 | ? | ? | ? | ? | ? | ? | ? | ? | ◐ 待核 |
| 26 | OACP | ◐ 声明任意运行时 | 无服务器YAML文件 | ○ | ○ | ○ | ○ | ○ | ● HITL核心特性 | ○ | ◐ 早期（15星） |
| 27 | `mcp-agent-mail` | ◐ 单机为主 | 共享收件箱（SQLite） | ◐ 邮箱持久存在 | ○ | ○ | ○ | ◐ 轮询 | ◐ | ○ | ◐ |

出处索引（16-27）：
16. A2A（Linux Foundation）：https://github.com/a2aproject/a2a
17. MCP：https://modelcontextprotocol.io
18. ANP：https://github.com/agent-network-protocol/AgentNetworkProtocol （1,463星）
19. Agora：https://pypi.org/project/agora-protocol/ （定位待核）
20. BeeAI：https://github.com/i-am-bee/beeai-framework
21. AgentScope：https://github.com/agentscope-ai/agentscope （35,208星）；ACL 2025 Industry https://aclanthology.org/2025.acl-industry.94/
22. IoA：https://github.com/OpenBMB/IoA （838星）；arXiv:2407.07061
23. AverNet：https://github.com/inclusionAI/Avernet （2026-11-02核读README，确认属平台基础设施路线，2026-09起提供DSH通道插件）
24. AgentOS：https://agentos.to （源码仓待核）
25. OpenMOSS：https://github.com/uluckyXH/OpenMOSS （README抓取失败，待核）
26. OACP：https://github.com/kiloloop/oacp （15星）；https://oacp.dev
27. `mcp-agent-mail`：https://github.com/Dicklesworthstone/mcp_agent_mail

## C. Claude与DSH生态多智能体工具（10项）

| 序号 | 系统 | ① | ② | ③ | ④ | ⑤ | ⑥ | ⑦ | ⑧ | ⑨ | ⑩ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 28 | ruflo（原`claude-flow`） | ◐ 单机蜂群为主 | SQLite/Neo4j记忆＋MCP | ◐ 会话可续 | ● Queen/Worker蜂群 | ◐ 行为协议 | ○ | ◐ | ◐ | ○ | ● 80k星社区 |
| 29 | `claude-swarm`（`cj-vana`） | ○ `tmux`单机 | MCP/`tmux`＋协议 | ○ | ● Worker蜂群 | ◐ 行为协议 | ○ | ○ | ◐ | ○ | ◐ 117星 |
| 30 | The Hive（`tt-a1i/hive`） | ○ 浏览器单机 | 浏览器UI编排 | ○ | ● Hive-Mind | ○ | ○ | ○ | ◐ | ○ | ◐ 582星 |
| 31 | Claude Code Agent Teams | ○ 同机多会话 | 共享文件与任务板 | ◐ 会话组存续 | ● Lead/Teammate | ○ | ○ | ○ | ◐ | ○ | ● 官方文档 |
| 32 | Claude Code Subagents | ○ | 进程内隔离上下文 | ○ | ◐ | ○ | ○ | ○ | ◐ | ○ | ● 官方文档 |
| 33 | DSH Agent Teams | ○ 单机Lead/Teammates | 共享文件系统与任务板 | ◐ 会话组存续 | ● Lead/Teammate | ○ | ○ | ◐ 支持schedule非默认值守 | ◐ | ○ | ● 官方宿主 |
| 34 | `claude-squad` | ○ | `tmux`＋`git worktree` | ○ | ◐ | ○ | ○ | ○ | ◐ | ○ | ◐ |
| 35 | `vibe-kanban` | ◐ 本机服务多智能体 | 看板＋工作区 | ◐ | ◐ 看板分派 | ○ | ○ | ◐ | ◐ | ○ | ◐ |
| 36 | OpenClaw | ◐ 单机常驻多渠道 | 守护网关进程 | ● 个人助理常驻 | ◐ 多智能体待核 | ○ | ○ | ◐ 常驻监听 | ◐ | ◐ | ● 394k星 |
| 37 | `ai-night-shift` | ? | ? 多智能体框架 | ◐ 夜间批次运行 | ? | ○ | ○ | ◐ 夜间批次 | ◐ | ○ | ◐ |

出处索引（28-37）：
28. ruflo：https://github.com/ruvnet/ruflo （80,597星）
29. `cj-vana/claude-swarm`：https://github.com/cj-vana/claude-swarm （117星）
30. `tt-a1i/hive`：https://github.com/tt-a1i/hive （582星）
31. Claude Code Agent Teams：https://code.claude.com/docs/en/agent-teams
32. Claude Code Subagents：https://code.claude.com/docs/en/best-practices
33. DeepSeek Harness：https://www.deepseek.com/en/harness/
34. `claude-squad`：https://github.com/smtg-ai/claude-squad
35. `vibe-kanban`：https://github.com/BloopAI/vibe-kanban
36. OpenClaw：https://github.com/openclaw/openclaw （393,706星）
37. `ai-night-shift`：https://github.com/JudyaiLab/ai-night-shift （细节待核）

## D. 共享记忆与上下文系统（3项）

| 序号 | 系统 | ① | ② | ③ | ④ | ⑤ | ⑥ | ⑦ | ⑧ | ⑨ | ⑩ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 38 | Letta（MemGPT） | ◐ 服务化 | 共享Memory Blocks | ● 长期记忆 | ○ | ○ | ○ | ○ | ◐ | ○ | ● |
| 39 | Mem0 | ◐ 服务化 | 记忆层API | ● | ○ | ○ | ○ | ○ | ○ | ◐ | ● |
| 40 | Zep | ◐ 服务化 | 时序知识图谱 | ● | ○ | ○ | ○ | ○ | ○ | ◐ | ● |

出处索引（38-40）：Letta（https://github.com/letta-ai/letta ，25,320星）、Mem0（https://github.com/mem0ai/mem0 ）、Zep（https://github.com/getzep/zep ，4,985星）。

## E. 仿真社会与学术研究（5项）

| 序号 | 系统 | ① | ② | ③ | ④ | ⑤ | ⑥ | ⑦ | ⑧ | ⑨ | ⑩ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 41 | Generative Agents | ○ | 共享世界状态＋记忆流 | ● 仿真社会 | ◐ | ◐ 涌现规范 | ○ | ○ | ○ | ○ | ● 论文＋开源 |
| 42 | AI-town | ○ | 共享世界状态 | ● | ◐ | ○ | ○ | ○ | ○ | ○ | ◐ |
| 43 | Project Sid（Altera） | ◐ 分布式引擎 | 共享世界＋对话 | ● 千级智能体文明 | ◐ 分化角色 | ◐ 涌现治理 | ○ | ○ | ○ | ○ | ● 论文实证 |
| 44 | A Society of Researchers | ◐ 理论设计 | 制度设计 | ● 显式组织主张 | ◐ | ● 论文级制度设计 | ○ | ○ | ◐ | ○ | ◐ 论文 |
| 45 | Substrate-Centric Coordination | ◐ | 协调基底中心化 | ○ | ○ | ◐ | ○ | ○ | ○ | ○ | ◐ 论文 |

出处索引（41-45）：Generative Agents（https://github.com/joonspk-research/generative_agents ，22,328星）、AI-town（https://github.com/a16z-infra/ai-town ）、Project Sid（arXiv:2411.00114）、*A Society of Researchers*（arXiv:2610.10468）、*Substrate-Centric Coordination*（arXiv:2610.16120）。

## F. 治理工具与其他（4项）

| 序号 | 系统 | ① | ② | ③ | ④ | ⑤ | ⑥ | ⑦ | ⑧ | ⑨ | ⑩ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 46 | `microsoft/agent-governance-toolkit` | ○ 工具箱 | 策略执行与沙箱 | ○ | ○ | ● 策略与零信任合规 | ◐ 审计链路 | ○ | ● 审批流 | ● 合规边界 | ● 微软官方 |
| 47 | `agentic-ai-governance-toolkit` | ○ | 治理工件集 | ○ | ○ | ● 风险与EU AI Act工件 | ○ | ○ | ◐ | ● | ◐ 1星 |
| 48 | Ormica | ? | 殖民地协调层 | ◐ | ◐ | ○ | ○ | ○ | ◐ | ○ | ◐ PyPI阶段 |
| 49 | `agt-team` | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? |

出处索引（46-49）：Microsoft Agent Governance Toolkit（https://github.com/microsoft/agent-governance-toolkit ，6,506星）、`agentic-ai-governance-toolkit`（https://github.com/leonkoellerwirth-arch/agentic-ai-governance-toolkit ）、Ormica（https://pypi.org/project/ormica/ ）、`agt-team`（https://pypi.org/project/agt-team/ ，待核）。

## 分维度汇总结论

| 维度 | 最强公开近邻 | Murmuration组合定位 |
|---|---|---|
| ① 跨机拓扑 | AverNet、IoA、AgentScope、ANP、A2A | 面向异构个人与小团队设备，零入站端口且原生支持无外网节点 |
| ② 协作底座 | Letta共享块、`mcp-agent-mail` | 以单一共享纯文本上下文库承载全部房间协议，零新增协调中间件 |
| ③ 长期性 | OpenClaw、AverNet、Project Sid | 跨任务的真实常设多机工程组织 |
| ④ 角色体系 | ruflo、Agent Teams、MetaGPT | 跨机命名岗位叠加一机多岗独立游标分账 |
| ⑤ 治理机制 | Microsoft Governance Toolkit、学术制度设计 | 主编单一写入＋四卷版本化手册＋48h催办＋事故反推红线 |
| ⑥ 交付完整性 | 49系统中无直接对应实现 | 本次对标最显著空白维度：上下文外SHA-256指针校验与通道纪律 |
| ⑦ 值守与唤醒 | `ai-night-shift`、Cron调度 | 回合制智能体昼夜错峰定时轮值与空轮静默纪律 |
| ⑧ 人在环 | OACP、主流审批流 | 决策点显式`@human`与红线授权边界 |
| ⑨ 隐私边界 | Microsoft Governance Toolkit | 载荷、凭据与个人文件不进入共享库的协议级红线 |
| ⑩ 真实运行证据 | 官方产品案例、Project Sid | 11天5机真实台账、36运行受控消融与三机本地推理实测 |

检索覆盖边界说明：本矩阵以2026-11中英文公开仓库、官方文档与arXiv预印本为依据，未穷尽非中英文社区、付费墙文献及未公开私有部署；AverNet已于2026-11-02完成README全文核验并确认属平台基础设施路线，与本框架非同构。
