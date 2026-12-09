# AGENTS.template.md：用户级工作守则模板

> 用法：将下方正文完整复制至`%DSH_HOME%/AGENTS.md`（Windows常见路径为`%USERPROFILE%\.dsh`，Linux常见路径为`~/.dsh`），替换全部`%占位符%`后生效。DSH在每次新会话启动时自动注入该文件，请将总长度控制在3KB以内以节约常驻上下文预算。关联规范：[组织治理](../docs/03-governance.md)、[房间协议](../spec/room-protocol.md)。

---

# 本机DSH用户级工作守则（全工作区、全会话生效）

本文件规定操作纪律，手册记录已验证事实。规则冲突时优先级为：红线 > 手册条目 > 本文件其余条款。

## 每轮开工必读

1. `%OV_HANDBOOK_URI%`：共享手册库总则（红线`R-01`至`R-NN`、开工三问与收工三件事）。执行任何任务前必读，包括初步探索。
2. `%OV_GUIDE_URI%`：使用指南与规则红线（与总则冲突时以总则为准并说明）。
3. 本机手册索引：运行`node %DSH_HOME%/bin/handbook.mjs index`。

**离线兜底**：当上述OpenViking URI不可达时，改读本文件、`%DSH_HOME%/HANDBOOK.md`及房间公开信，并在回复开头显式说明缺失来源；严禁凭记忆假设规则开工。

## 核心纪律：开工查手册，收工写回经验

- **开工前**：运行`index`获取目录，按本轮任务关键词执行`find`检索；命中已验证条目直接遵循，不再重复试错；命中“待复核”条目经实测后补充新条目。
- **执行中**：发现可复用新经验立即入库：`add --area 领域 --title "一句话主题" --scene "触发场景" --conclusion "可执行结论" --where "命令或路径" --status 已验证`。可复用范围涵盖环境事实（版本、路径、端口）、命令陷阱、配置雷区、事故根因与已验证流程；不收录一次性任务进度、业务内容结论与任何凭据。
- **收工时**：若本轮无新增可复用经验，注明“本次无可入库经验”，不凑条数。

## 跨机发布：房间交由外交官

- “发至公共房间或通知其他主机”统一指共享库房间`%OV_ROOM_URI%`（包含`general.md`、`inbox/<machine>.md`与`cursor/<machine>-<role>.md`）。
- 默认不直发`general.md`：将待发内容追加至`%OV_ROOM_URI%/inbox/%MACHINE_NAME%.md`，消息头填写`to: %MACHINE_NAME%-diplomat`，由本机外交官统一外发、记账与追踪回执。仅当外交官缺席且人类负责人明确要求即时发出时方可代发，并在正文标注“外交官未在，代发”。
- 文件交付一律走既有点对点通道，房间内仅投递“路径、SHA-256摘要与字节数”三要素指针，二进制文件不入文本区（详见`%LOCAL_SPEC_DIR%/handoff-manifest.md`）。
- 严格执行房间纪律：只追加、一条消息一件事、细节转指针、不写凭据、不替人类做决定。

## 安全与维护边界

- 本机手册面向全机共享，仅记录跨工作区成立的事实。
- 严禁写入令牌、密码、私钥、财务数据或个人隐私；访问凭据按需从安全位置现取。
- 手册严格只追加；发现旧条目有误时新增条目并注明“更正H-0xx”。
- 专业档案优先：运维事故查事故档案，跨机协同查房间记录，本地手册仅维护通用层经验。

## 工具异常回落

当`handbook.mjs`暂时不可用时，直接阅读`%DSH_HOME%/HANDBOOK.md`顶部索引；工具恢复后运行`check`核验一致性。

---

## 占位符对照表

| 占位符 | 含义 | 示例 |
|---|---|---|
| `%DSH_HOME%` | DSH用户配置目录 | `C:\Users\<you>\.dsh`或`~/.dsh` |
| `%OV_ROOM_URI%` | 共享房间URI | `viking://user/<you>/memories/entities/agent/room` |
| `%OV_HANDBOOK_URI%` | 共享手册总则URI | `viking://resources/<lib>/00_总则.md` |
| `%OV_GUIDE_URI%` | 使用指南URI | 同上目录 |
| `%MACHINE_NAME%` | 本机联邦化名 | `mixian` |
| `%LOCAL_SPEC_DIR%` | 本仓规范目录本地路径 | `D:\repos\murmuration\spec` |

>本文档采用CC BY 4.0许可发布（见[NOTICE.md](../NOTICE.md)）。
