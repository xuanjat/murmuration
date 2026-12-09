# 文献与系统检索日志（Search Log）

- 检索日期：2026-11-02（21:13-21:30 CST）；补充复核：2026-11-02经云端GitHub API完成AverNet README核验。
- 检索手段：`web_search`多词联合查询配合`web_fetch`抓取GitHub仓库API、arXiv元数据与官方文档页。
- 网络访问记录：检索环境对`raw.githubusercontent.com`与部分CDN重定向存在阻断，统一改用`api.github.com/repos/<owner>/<repo>`获取官方描述与星标数，并直连`github.com`与`export.arxiv.org`核实出处。
- 入选准则：进入[novelty-matrix.md](novelty-matrix.md)的每个系统至少保留一条可复核URL；仅凭二手线索或页面不可达的项目标注“待核”。

## 1. 分批检索记录（批次A至Q）

| 批次 | 检索主题与关键词 | 渠道 | 关键发现与核验动作 |
|---|---|---|---|
| A | AutoGen、CrewAI、LangGraph、MetaGPT | `web_search` | 剔除二手列表噪声，转批次N经GitHub API逐仓核验 |
| B | ChatDev、CAMEL、Magentic-One、OpenAI Swarm | `web_search` | 固化ACL 2024论文、Microsoft Learn编排文档与Swarm仓库 |
| C | A2A、MCP、ANP（`did:wba`）、Agora | `web_search` | 采纳A2A、MCP与ANP官方规范及W3C CG追踪；Agora定位待核 |
| D | `ruvnet/claude-flow`、`claude-swarm`、The Hive、DSH | `web_search` | 定位`cj-vana/claude-swarm`、`tt-a1i/hive`与DSH官方页，转API复核 |
| E | AgentScope分布式、agentUniverse、AverNet、Coze Studio | `web_search` | 全量采纳，将AverNet列为头号对比近邻 |
| F | Letta共享记忆块、Mem0、Zep、IoA | `web_search` | 采纳官方共享记忆文档与IoA论文，转API核验仓库 |
| G | `claude-swarm`早期帖、The Hive、`claude-squad` | `web_search` | 确认`munder-difflin`并非Hive编排库；采纳`smtg-ai/claude-squad` |
| H | `personal agent fleet`、`inbox/outbox`、`governance handbook` | `web_search` | 定位`microsoft/agent-governance-toolkit`、OACP、`mcp-agent-mail`与合规工具集 |
| I | OpenHands、AutoGPT Platform、SuperAGI、XAgent | `web_search` | 采纳OpenHands、AutoGPT与XAgent；SuperAGI标待核 |
| J | Generative Agents、Project Sid、AI-town、AgentScope论文 | `web_search` | 采纳斯坦福小镇、Project Sid（arXiv:2411.00114）与AI-town |
| K | OpenClaw、AgentOS、BeeAI、`vibe-kanban` | `web_search` | 全量采纳；AgentOS源码仓地址标待核 |
| L | Ormica、Zep Cloud、IoA文档站 | `web_search` | 确认`OpenBMB/IoA`官方仓与PyPI `ormica`包 |
| M | AverNet仓库、ruflo蜂群、`mcp_agent_mail`、ANP规范 | `web_search` | 确认`claude-flow`更名为`ruvnet/ruflo`，定位`inclusionAI/Avernet`与`mcp_agent_mail` |
| N | 24个核心仓库API核验（R1+R2） | `web_fetch` | 固化星标与官方描述（AG2、CrewAI、LangGraph、MetaGPT、CAMEL、ChatDev、AgentScope、IoA、OpenHands、Letta、OpenClaw、Swarm、AgentVerse、Coze、Zep、ruflo、OACP、`cj-swarm`、Hive、ANP、Microsoft Governance等） |
| O | 近邻与反例复核（AverNet、`ai-night-shift`、CC Agent Teams、两篇2026-10 arXiv论文） | `web_fetch`＋`web_search` | 确认Claude Code官方Agent Teams文档与arXiv:2610.10468/2610.16120摘要；AverNet完成README全文核读 |
| P | 值守专题（`agent on-call`、Cron唤醒、智能体值守） | `web_search` | 梳理`ai-night-shift`与定时脚本资料，未发现跨机多岗位错峰轮值同构实现 |
| Q | 学术组织与基底专题（`persistent agent organization`、`shared substrate`） | `web_search` | 收录arXiv:2610.10468与arXiv:2610.16120 |

## 2. 抓取受限与待核项目清单

1. **已解决项（AverNet）**：初轮因`raw.githubusercontent.com`阻断未取全文，2026-11-02复审经云端GitHub API完整核读README并同步更新矩阵第23行及差异化审查结论；`ruflo`与`mcp-agent-mail`依赖API描述与PyPI元数据。
2. **未定位出处项**：`munder-difflin/the-hive`归属不存在（以`tt-a1i/hive`与`cj-vana/claude-swarm`覆盖同族）；传闻中的早期`tmux`共享Markdown帖未定位原始URL，未列入矩阵。
3. **页面抓取失败或信息不完整项**：`uluckyXH/OpenMOSS`两次抓取失败仅见标题；`agora-protocol`、`agt-team`、SuperAGI与AgentOS源码仓定位不完整，均在矩阵中标注“待核”。

## 3. 检索覆盖度说明

- **重点覆盖**：主流单机与分布式多智能体框架、Claude与DSH生态工具、跨机通信协议（A2A/MCP/ANP）、共享记忆系统、企业治理工具、2025-2026年组织与基底方向学术论文及中文开源生态。
- **覆盖边界**：以中英文公开仓库与arXiv预印本为主，未穷尽非中英文社区、付费墙期刊全文与未公开私有部署。
