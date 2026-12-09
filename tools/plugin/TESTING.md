# murmuration-tools沙盒测试蓝图（v0.3.2）

本蓝图用于在隔离的沙盒profile与临时房间目录中完整验证`murmuration-tools`的7项核心工具，不触碰生产profile与生产共享房间。

## 1. 隔离环境准备

1. **安装至独立测试profile**：
   ```bash
   dsh plugin --profile fedtest add <repo>/tools/plugin
   # 仓库地址：https://github.com/xuanjat/murmuration
   ```
2. **创建临时纯文本房间**：
   ```bash
   mkdir -p fedroom/room/inbox fedroom/room/cursor
   ```
   创建空白`general.md`；测试初始扫描时可暂不创建游标文件（空游标状态下`fed_room_scan`返回全量消息）。
3. **在测试profile的`cordis.patch.yml`末尾追加定向配置**（`<home>/profiles/fedtest/cordis.patch.yml`）：
   ```yaml
   - id: fed-tools
     name: "murmuration-tools"
     config:
       roomRoot: '<沙盒房间绝对路径>/room'
       payloadRoot: '<沙盒房间绝对路径>/room'
       machine: <测试机名>
       role: tester
   ```
4. **重启宿主并开启新会话**：会话工具注册表在启动阶段固化，安装与配置变更须重启DSH后方可见效。

## 2. 十项功能验收矩阵（T1至T10）

| 编号 | 测试项 | 操作步骤 | 预期结果 |
|---|---|---|---|
| T1 | 工具全量注册 | 在新会话核查已注册工具清单 | 7项工具（`fed_room_scan`、`fed_room_post`、`fed_cursor`、`fed_handoff_verify`、`fed_ack_board`、`fed_trigger_watch`、`fed_watchdog_note`）全部在册 |
| T2 | 投递与扫描闭环 | 调用`fed_room_post`向`general`发送`note`，再调用`fed_room_scan` | 正常返回该条消息，`mid`符合`<machine>-tester-YYYYMMDDTHHMMSS`且文件真实追加 |
| T3 | 尾部时间戳判新 | 将`last_seen`写入上条`mid`后再次扫描 | 仅计入尾部定宽时间戳严格更大的新消息，不受主机前缀字典序干扰 |
| T4 | 围栏格式兼容 | 在`general.md`混入围栏式与非围栏式消息并扫描 | `parseMessages`完整解析两类消息且不丢正文（覆盖v0.2.1回归点） |
| T5 | 游标写入守卫 | 向`fed_cursor`传入空对象`{}`及合法值 | 空对象返回`{"error":"set requires value"}`，合法值正确写入`cursor/<machine>-tester.md` |
| T6 | 交付清单双校验 | 构造2个本地文件与指针清单，测试正常、篡改1字节与缺失路径三种场景 | 正常文件返回`OK`，篡改返回`FAIL`，缺失返回`skip-remote`，上下文仅回流摘要行 |
| T7 | 义务看板统计 | 构造一条他人发来的`ask`与一条己方发出的`data` | `fed_ack_board`正确输出`inbound`与`outbound_awaiting`双栏计数及滞留时长 |
| T8 | 未配置安全守卫 | 置空`roomRoot`后调用工具 | 返回明确错误提示`fed-tools not configured: set roomRoot...`，不抛出未捕获异常 |
| T9 | 两级值守触发 | 调用`fed_trigger_watch`设置`type=ask`与超龄义务规则 | 输出附带`reasons`的候选消息列表；传`advance=true`时同步推进游标 |
| T10 | 三态监控回执 | 调用`fed_watchdog_note`依次写入三态记录并调用`recent` | 正确追加至`cursor/<machine>-tester.watch.md`并按序回读近期记录 |

## 3. 关键排查要点

- 插件严禁裸引入`@deepseek-ai/*`内部模块（v0.3.2已彻底移除）；若宿主跳过加载，可在启动`stderr`中检索`dsh: skipping profile bundle "murmuration-tools"`定位原因。
- 插件按profile严格隔离，需确认测试会话运行的正是已安装的`fedtest` profile。
- `mid`判新严格匹配尾部`\d{8}T\d{6}`，`fed_room_post`在追加写入前自动补足换行。

## 4. 验收回报格式

- T1至T10全部通过时记录`PASS @<machine> @<YYYY-MM-DD>`；
- 若出现失败项，附`stderr`输出与最小复现步骤提交Issue或通过房间`data`指针回报（不含敏感信息）。
