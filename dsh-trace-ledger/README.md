# dsh-trace-ledger：DSH只读轨迹账本插件（v0.1.0）

`dsh-trace-ledger`是Murmuration联邦的单机侧只读观测子模块，亦可作为独立DSH（DeepSeek Harness）插件单独安装。插件在会话运行期间以零依赖方式将白名单元数据事件持续写入带哈希链的JSONL流水，为下游经验收割与故障统计流水线提供免解压直读数据源。

> Read-only metadata-only event journal for DSH with per-day hash chaining, batched writes, an instant kill switch, and 90-day retention. Message content and raw argument values never touch disk.

## 1. 设计动因

DSH默认采用zstd压缩归档历史会话快照。当需要定期统计高频失败工具、异常错误码分布或反复出现的操作路径时，事后批量解压检索的开销过高。`dsh-trace-ledger`在事件触发时直接按工作区、按日沉淀结构化元数据流水，并将隐私隔离落实为代码级硬约束。

## 2. 核心特性

- **代码级白名单采集**：仅记录`session`、`turn/start`、`tool/ptc-dispatch`与`approval/decided`四类元数据事件，`user/message`等一切正文与响应事件直接丢弃。
- **参数脱敏与键路径蒸馏**：工具调用仅保留参数键名路径（嵌套深度不超过2、单层键数不超过20、总数不超过24）及参数对象整体的SHA-256前16位十六进制摘要，原始参数值永不落盘。
- **每日哈希链防篡改**：每个工作区每日维护一条独立哈希链，每条记录的`h`字段为前序记录JSON字符串的SHA-256前16位，支持离线逐行校验完整性。
- **低开销三条件批写**：满足缓冲达50条、5秒定时或`turn/start`轮次边界任一条件时批量落盘，避免逐事件阻塞磁盘I/O。
- **90天自动保留期**：启动时按文件`mtime`清理超过90天的历史账本，每日最多扫描一次。
- **宿主故障完全隔离**：全链路包裹异常捕获，写失败后立即自停用（`enabled = false`）并记录单行错误日志；定时器调用`unref()`，不阻止宿主正常退出。
- **一键急停开关**：在账本根目录放置空文件`OFF`即可全量旁路，删除后恢复。

## 3. 安装步骤

前置环境：DSH桌面版（实测`0.2.2-rc.5`，Windows 11）、Node.js `^22.19.0`或`>=24`，以及`pnpm`。

由于`desktop` profile由Electron应用独占管理，CLI命令`dsh plugin --profile desktop add <路径>`会被拒绝，须按以下两步手动安装：

```powershell
# 1. 在desktop profile目录创建本地依赖软链接
cd $HOME\.dsh\profiles\desktop
pnpm add <本插件目录的绝对路径>

# 2. 手动在package.json的 dsh.profile.bundles 数组中加入 "dsh-trace-ledger"
#    （须与 dependencies 中的键名完全一致）
```

安装完成后，`node_modules\dsh-trace-ledger`应为指向本插件目录的符号链接（SymbolicLink）。

## 4. 安装验证与自检

```powershell
# 1. 运行9项离线断言自检（不依赖DSH运行）
node <本插件目录>\selftest.mjs
# 期望输出：9/9 ALL PASS

# 2. 核验模块导出结构
node --input-type=module -e "import('file:///' + process.env.USERPROFILE.replace(/\\\\/g,'/') + '/.dsh/profiles/desktop/node_modules/dsh-trace-ledger/index.mjs').then(m => console.log('OK', m.name, m.inject))"
```

随后重启DSH并开启新会话执行任意工具调用，核查账本落盘：

```powershell
Get-ChildItem $HOME\.dsh\trace-ledger -Recurse -File
# 期望输出：<workspace>/ledger-YYYY-MM-DD.jsonl，首条含 "e":"session" 的boot探针记录
```

## 5. 日常使用与数据格式

### 读取与检索

```powershell
# 查看指定工作区当日轨迹流水
Get-Content $HOME\.dsh\trace-ledger\<workspace>\ledger-$(Get-Date -Format yyyy-MM-dd).jsonl

# 筛选失败的工具调用（jq示例）
jq -c 'select(.e=="tool/ptc-dispatch" and .d.ok==false)' ledger-*.jsonl
```

### 紧急旁路与恢复

```powershell
New-Item $HOME\.dsh\trace-ledger\OFF -ItemType File   # 创建空文件即全旁路
Remove-Item $HOME\.dsh\trace-ledger\OFF               # 删除即恢复采集
```

### 单行JSONL数据结构

```json
{"v":1,"h":"a3f9c2...","t":"2026-12-05T13:42:50.101Z","ws":"my-project","sid":"sess-1","seq":3,"e":"tool/ptc-dispatch","d":{"c":"c1","n":"read","ok":true,"ec":null,"k":["file_path"],"a":"9d8f21e0b1a2c3d4"}}
```

| 字段 | 含义 |
|---|---|
| `v` | Schema版本号（当前为`1`） |
| `h` | 前一条记录的SHA-256前16位（当日首条链头为`null`） |
| `t` | 事件时间戳（ISO-8601） |
| `ws` | 工作区标识（取会话`cwd`末段，非字母数字下划线连字符替换为`_`） |
| `sid` | 会话标识 |
| `seq` | 该工作区当日事件递增序号 |
| `e` | 白名单事件类型 |
| `d` | 蒸馏后的元数据载荷（`d.a`恒为摘要哈希而非参数原文） |

完整Schema定义、哈希链离线校验脚本与宿主集成规范见[docs/技术手册.md](docs/技术手册.md)。

## 6. 常见问题排查

- **安装后未生成账本文件**：依次确认（1）已完成DSH重启（旧会话不会热加载新插件）；（2）`~/.dsh/trace-ledger/OFF`不存在；（3）目录具备写权限；（4）DSH日志中无`[trace-ledger] disabled after write failure`提示（修复权限后重启恢复）。
- **性能开销评估**：事件采集仅在内存中完成键名遍历与SHA-256计算，磁盘写入采用三条件批写，单轮耗时远低于一次常规工具调用。
- **隐私边界核验**：`d.k`仅含键名路径，`d.a`为参数整体不可逆摘要，账本文件不包含任何路径值、命令文本或对话正文。
- **自定义存储目录**：默认根目录为`~/.dsh/trace-ledger`，构造`TraceLedger`时传入`{root: "<路径>"}`即可覆盖。

## 7. 卸载流程

```powershell
# 1. 恢复安装前备份的package.json，或手动移除dependencies与dsh.profile.bundles中的"dsh-trace-ledger"
# 2. 在desktop profile目录重新执行 pnpm install，并移除 node_modules\dsh-trace-ledger
# 3. 重启DSH
# 4. 按需清理本地历史账本：Remove-Item $HOME\.dsh\trace-ledger -Recurse
```

## 8. 兼容性与许可

- 实测环境：DSH桌面版`0.2.2-rc.5`（Windows 11，`desktop` profile）。
- 运行时要求：Node.js `^22.19.0 || >=24`，零第三方运行时依赖，不引用宿主内部`@deepseek-ai`模块。
- 开源许可：[MIT](LICENSE)。
