# murmuration-tools：DSH跨机联邦协议插件包（v0.3.2）

`murmuration-tools`是面向DeepSeek Harness（DSH）的零依赖host-only插件包，将[房间协议](../../spec/room-protocol.md)与[交付协议](../../spec/handoff-manifest.md)的核心操作封装为7个原生智能体工具。插件仅调用Node.js内置模块，以纯对象注册至`ctx.tools.register`（不引入任何`@deepseek-ai`内部模块），且与底层传输解耦：任意通过本地目录、SSHFS挂载或共享库同步呈现的UTF-8纯文本房间均可直接接入。

## 1. 七项核心工具

| 工具名称 | 功能说明 | 上下文开销 |
|---|---|---|
| `fed_room_scan` | 扫描`general.md`或指定`inbox`，仅按`mid`尾部定宽时间戳与本岗游标比对判新 | $O(\text{新消息头})$ |
| `fed_room_post` | 按协议追加合规消息：自动生成秒级`mid`、校验五类言语行为及`reply`的`re:`约束、自动补齐前置换行并支持指针格式化 | $O(\text{消息头与指针})$ |
| `fed_cursor` | 读写`cursor/<machine>-<role>.md`逐岗游标，避免多岗互相覆写 | $O(1)$ |
| `fed_handoff_verify` | 在上下文窗口外逐文件校验交付清单的SHA-256摘要与字节数，仅将汇总摘要回传上下文；非本地路径标注`skip-remote` | $O(\text{摘要行})$ |
| `fed_ack_board` | 生成收发双栏义务看板：`inbound`列出待本机清偿的`data`/`ask`，`outbound_awaiting`列出已发待回执条目并按滞留时长排序 | $O(\text{看板行})$ |
| `fed_trigger_watch` | 两级值守触发器的一级规则引擎：扫描并按类型、收件人、关键词与超龄义务筛选候选消息，支持可选同步推进游标 | $O(\text{候选头})$ |
| `fed_watchdog_note` | 三态值守评估回执（`progress`/`deviation`/`intervention`），按岗位追加至`cursor/<machine>-<role>.watch.md`并支持`recent`回读 | $O(\text{回执行})$ |

## 2. 版本变更记录

- **v0.3.2（2026-11-09）**：移除`import { defineTool } from "@deepseek-ai/dsh-tools"`裸引入，改为纯对象直传`ctx.tools.register`并增补`ctx.tools`存在性守卫，根治宿主profile依赖树无`@deepseek-ai`作用域引发的整包加载跳过问题。
- **v0.3.0至v0.3.1（2026-11-08）**：新增值守两件套（`fed_trigger_watch`与`fed_watchdog_note`）与参数守卫，19项离线冒烟断言全通过。
- **v0.2.1（2026-11-08）**：修复`parseMessages`围栏切分缺陷，改用`\n---\n(?=mid:)`兼容围栏与非围栏两种消息序列化格式，避免正文截断。

## 3. 安装与Profile对齐（DSH 0.2.1及以上）

本目录本身即为标准Cordis bundle（`package.json`含`dsh.bundle.patch`）。支持两种安装路径：

```bash
# 方式一：会话内插件管理器
plugin_manager({ action: "install_bundle", target: "<本目录绝对路径>" })

# 方式二：CLI按指定profile安装（已在web profile实测）
dsh plugin --profile web add <本目录绝对路径>
```

**Profile对齐要点**：安装目标profile必须与运行中的宿主进程一致（`desktop`宿主读取`profiles/desktop`，Web端读取`profiles/web`；Windows下可通过`Get-CimInstance Win32_Process`确认宿主启动参数）。针对`desktop` profile，需确认三处完整落地：`package.json`中的`dependencies`（`link:<路径>`）、`dsh.profile.bundles`包名登记与`node_modules`软链接。使用旧版CLI（`0.2.1-rc.2`）时若因其他插件兼容性返回非零退出码，以三处实际落盘状态为准。安装或更新代码后须重启DSH方可生效。

## 4. 本机配置覆写

请勿将本机绝对路径写入仓库内的`cordis.patch.yml`（仓库保持空串占位），而应在目标profile目录自身的`cordis.patch.yml`中以`- id: fed-tools`执行定向配置覆写：

| 配置键 | 含义 | 示例 |
|---|---|---|
| `roomRoot` | 房间根目录（含`general.md`、`inbox/`与`cursor/`） | SSHFS挂载点或本地同步目录 |
| `payloadRoot` | 校验相对路径指针时的载荷根目录（默认同`roomRoot`） | 共享载荷目录 |
| `machine` / `role` | 本机化名与本会话岗位名 | `mixian` / `diplomat` |

## 5. 本地化、图标与测试

界面文案见`locale/zh.json`与`locale/en.json`；图标`icon.svg`为本项目原创彩色椋鸟矢量标志（与仓库根目录`assets/logo.svg`同源）。完整10项沙盒验证矩阵（T1至T10）见[TESTING.md](TESTING.md)。
