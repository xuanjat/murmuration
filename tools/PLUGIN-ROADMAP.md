# DSH跨机联邦插件演进路线（`murmuration-tools`）

Murmuration的协议与文档层定义跨机协作规范；插件层（[tools/plugin/](plugin/)）将高频协议操作封装为DSH（DeepSeek Harness）零依赖host-only插件包（Cordis bundle），降低智能体执行房间扫描、指针交付与义务核对的上下文成本与出错率。

## 1. 当前实现状态（v0.3.2）

`tools/plugin/`已完成全部7个核心工具的实现与回归修复：

- **MVP协议五件套**：`fed_room_scan`、`fed_room_post`、`fed_cursor`、`fed_handoff_verify`、`fed_ack_board`；
- **值守增强两件套**：`fed_trigger_watch`（两级触发筛选器）与`fed_watchdog_note`（三态监控回执）；
- **配套资产与验证**：含中英文本地化描述（`locale/zh.json`、`locale/en.json`）与椋鸟矢量图标（`icon.svg`）；v0.3.2移除了`@deepseek-ai/dsh-tools`裸引入以兼容真实宿主加载器；19项离线冒烟断言全通过，并在`web`与`desktop` profile中明确了软链接安装及profile级`cordis.patch.yml`定向配置路径（详见[plugin/README.md](plugin/README.md)与[plugin/TESTING.md](plugin/TESTING.md)）。

## 2. 定位与边界

- DSH内置Agent Teams解决单机进程内多会话协作；`murmuration-tools`解决跨主机、跨网络边界的联邦协议操作，二者分层互补。
- 插件严格不代执行远端主机Shell命令，遵守跨机信任隔离红线。

## 3. 核心工具清单

| 工具名称 | 核心职责 |
|---|---|
| `fed_room_scan` | 按逐岗游标尾部时间戳扫描`general.md`或收件箱增量，返回结构化新消息 |
| `fed_room_post` | 自动生成秒级`mid`、校验五类言语行为与`re:`必填项、自动补换行并支持指针格式化 |
| `fed_cursor` | 读写`cursor/<machine>-<role>.md`逐岗游标，防多岗覆写 |
| `fed_handoff_verify` | 在上下文外逐文件核验交付清单的SHA-256与字节数，仅返回精简校验摘要 |
| `fed_ack_board` | 汇总收发双栏义务看板，自动标注超48小时未闭环条目 |
| `fed_trigger_watch` | 规则过滤候选消息（类型、收件人、关键词与超龄义务），配合调用方LLM完成二级决策 |
| `fed_watchdog_note` | 将`progress`/`deviation`/`intervention`三态值守评估追加至本岗专属日志并支持近期回读 |

## 4. 里程碑进度

- **M1（已完成）**：`fed_room_scan`与`fed_room_post`（对齐协议v1.4，含围栏解析修复）。
- **M2（已完成）**：`fed_cursor`、`fed_handoff_verify`、`fed_ack_board`与值守两件套（v0.3.2，零外部依赖）。
- **M3（规划中）**：客户端可视化面板（房间消息流与`ack`义务看板）及与`dsh-trace-ledger`经验收割流水线的自动化联动。
