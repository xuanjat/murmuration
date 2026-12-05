# dsh-trace-ledger

**DSH（DeepSeek Harness）只读轨迹账本插件**：把宿主里发生的会话事件元数据持续记录成带哈希链的JSONL流水，为“挖掘agent操作经验”的下游流水线提供免解压的直读数据源。

Read-only metadata-only event journal for DSH, with hash chain, batched writes, kill switch and 90-day retention. It never records message content or argument values.

> 本目录是[murmuration](../README.md)主仓的功能子树（联邦的单机侧观测层），也可作为独立DSH插件单独安装。

## 为什么需要它

DSH的会话档案默认压缩存储（zstd快照），想统计“哪类工具调用常失败、哪种操作套路反复出现”就得先解压考古，成本高、做不勤。经验固化真正缺的是**活水数据**：事件发生时顺手留痕，按天分文件、按工作区分目录，收割脚本直接读表。

本插件就是那个留痕器——并且把隐私边界做成了代码级硬约束，而不是口头承诺。

## 核心特性

- **白名单采集**：只记`session`、`turn/start`、`tool/ptc-dispatch`、`approval/decided`四类元数据事件；`user/message`等一切正文事件直接丢弃
- **参数值不落盘**：工具调用只记参数键名路径（深度≤2、≤24个）＋参数整体的sha256前16位
- **哈希链防篡改**：每条记录`h`字段=前条记录的sha256前16位，可逐行验证账本完整性
- **90天自动保留期**：按文件mtime过期清理，每日最多扫一次
- **批写低开销**：50条/5秒/轮次边界三条件触发落盘，不逐条写盘
- **绝不弄崩宿主**：全部逻辑try-catch包裹，写失败即自停用，定时器unref不阻止宿主退出
- **一键急停**：账本根目录放一个空`OFF`文件即全旁路

## 安装

**前置要求**：DSH桌面版（实测0.2.2-rc.5）＋Node.js ^22.19.0或≥24＋pnpm。

> 注意：`dsh plugin --profile desktop add <本地路径>`会被CLI拒绝（desktop profile归Electron应用独占管理），所以走手动流程：

```powershell
# 1. 在desktop profile目录安装（建立symlink并写入dependencies）
cd $HOME\.dsh\profiles\desktop
pnpm add <本仓库的绝对路径>

# 2. 手动把插件名加进package.json的 dsh.profile.bundles 数组
#    （与dependencies两处必须一致）
```

`pnpm add`完成后`node_modules/dsh-trace-ledger`应是指向本仓库的SymbolicLink。

## 验证安装

```powershell
# 离线自测（不依赖DSH运行）
node <仓库路径>\selftest.mjs        # 期望输出 9/9 ALL PASS

# 加载自检
node --input-type=module -e "import('file:///' + process.env.USERPROFILE.replace(/\\\\/g,'/') + '/.dsh/profiles/desktop/node_modules/dsh-trace-ledger/index.mjs').then(m => console.log('OK', m.name, m.inject))"
```

然后**重启DSH**→开新会话→随便跑几个工具→查账本：

```powershell
Get-ChildItem $HOME\.dsh\trace-ledger -Recurse -File
# 期望：<工作区名>/ledger-<当天日期>.jsonl，内有 "e":"session" 的 boot 探针记录
```

## 使用

### 读账本

```powershell
# 看今天的工具调用流水
Get-Content $HOME\.dsh\trace-ledger\<工作区名>\ledger-$(Get-Date -Format yyyy-MM-dd).jsonl

# 只提取失败的工具调用（jq示例）
jq -c 'select(.e=="tool/ptc-dispatch" and .d.ok==false)' ledger-*.jsonl
```

### 紧急停用（kill switch）

```powershell
New-Item $HOME\.dsh\trace-ledger\OFF -ItemType File   # 空文件即全旁路
Remove-Item $HOME\.dsh\trace-ledger\OFF              # 删除即恢复
```

### 数据格式速览

每行一个JSON对象：

```json
{"v":1,"h":"a3f9c2…","t":"2026-12-05T13:42:50.101Z","ws":"my-project","sid":"sess-1","seq":3,"e":"tool/ptc-dispatch","d":{"c":"c1","n":"read","ok":true,"ec":null,"k":["file_path"],"a":"9d8f21e0b1a2c3d4"}}
```

| 字段 | 含义 |
|---|---|
| `v` | 记录格式版本（当前1） |
| `h` | 前条记录的sha256前16位（文件内链，链头为null） |
| `t` | 事件时间（ISO 8601） |
| `ws` | 工作区名（取会话cwd末段，特殊字符替换为_） |
| `sid` | 会话ID |
| `seq` | 该工作区当日事件序号 |
| `e` | 事件类型（见白名单） |
| `d` | 事件载荷（`d.a`永远是哈希，不是参数值） |

完整字段与事件载荷说明见[docs/技术手册.md](docs/技术手册.md)。

## 常见问题

**装好了但没有数据？**
①确认DSH重启过（旧会话看不到新插件）；②检查`~/.dsh/trace-ledger/OFF`不存在；③账本目录可写；④写失败会自停用——看DSH日志里有无`[trace-ledger] disabled after write failure`，修复权限后重启即恢复。

**它会让DSH变慢吗？**
采集路径纯内存操作（字符串拼接+sha256），落盘批写（50条/5秒/轮界）。单轮次开销远低于一次工具调用本身。

**参数会被记录吗？**
不会。`d.k`只是键名（如`file_path`），`d.a`是参数整体的sha256前16位。从账本里反推不出任何路径、命令或正文。

**想自定义数据目录？**
账本根目录默认`~/.dsh/trace-ledger`；构造`TraceLedger`时传`{root: <路径>}`可覆盖（见技术手册§配置）。

## 卸载

```powershell
# 1. 还原profile的package.json（装之前备份的），或在其中删掉两处条目：
#    dependencies里的 "dsh-trace-ledger": "link:…" 与 dsh.profile.bundles 数组里的 "dsh-trace-ledger"
# 2. 在profile目录跑 pnpm install，删 node_modules\dsh-trace-ledger
# 3. 重启DSH
# 4. 数据清理（可选）：Remove-Item $HOME\.dsh\trace-ledger -Recurse
```

## 文档

- [docs/技术手册.md](docs/技术手册.md)——架构设计、数据schema、隐私安全模型、宿主集成协议、故障处理、开发指南

## 兼容性

- 实测环境：DSH桌面版0.2.2-rc.5（Windows 11，desktop profile）
- Node.js ^22.19.0 || >=24；无任何运行时依赖（零依赖，只用Node内置模块）
- 不import任何宿主内部模块（`@deepseek-ai`scope），规避插件加载红线

## License

[MIT](LICENSE)
