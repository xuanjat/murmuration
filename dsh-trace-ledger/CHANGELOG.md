# Changelog

## v0.1.0（2026-12-05）

初版：DSH只读轨迹账本插件，以murmuration功能子树入仓。

- 白名单只记4类元数据事件（session/turn-start/tool-ptc-dispatch/approval-decided），消息正文与参数值永不落盘；
- 隐私边界代码级硬约束：工具参数只留键名路径（深度≤2、≤24个）＋整体sha256前16位；
- JSONL按天分文件、按工作区分目录，每工作区每日一条哈希链，逐行可离线验证；
- 批写三触发（50条/5秒/轮次边界）＋90天mtime保留期＋OFF文件紧急停用＋写失败自停用；
- 零依赖（仅Node内置模块），离线selftest 9项断言全过（实测DSH桌面版0.2.2-rc.5）。
