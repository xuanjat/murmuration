# reference/：生产参考工具（`handbook.mjs`）

`handbook.mjs`是从生产工作站直接提取的本地经验手册管理工具，零第三方依赖，兼容Node.js 18及以上版本，负责维护只追加本地手册及其自动索引。

## 1. 命令速查

```bash
node handbook.mjs index                                  # 输出索引目录、总条数与最新编号
node handbook.mjs find <关键词>                           # 多关键词不区分大小写检索
node handbook.mjs show H-001                             # 查看指定条目全文
node handbook.mjs add --area <领域> --title <标题> \
     --scene <场景> --conclusion <结论> \
     --where <命令或路径> --status <状态>                 # 原子追加条目并自动重建索引
node handbook.mjs check                                  # 校验编号递增、索引一致与字段完整
node handbook.mjs archive <H-NNN>                        # 归档历史条目
```

## 2. 推荐部署步骤

1. 将`handbook.mjs`复制至`~/.dsh/bin/handbook.mjs`（Windows常见路径为`C:\Users\<user>\.dsh\bin\handbook.mjs`）。
2. 参考[templates/AGENTS.template.md](../templates/AGENTS.template.md)，将“开工查手册、收工写回、只追加维护”纪律注入用户级`AGENTS.md`。
3. 参考[templates/HANDBOOK.template.md](../templates/HANDBOOK.template.md)初始化`~/.dsh/HANDBOOK.md`。

## 3. 核心设计约束

- **只追加审计链**：发现既有条目需修订时，通过`add`追加新条目并在结论中注明“更正H-0xx”，保留原始记录以维持可追溯性。
- **双锚点原子更新**：工具通过顶部`<!-- INDEX:BEGIN/END -->`与正文`<!-- ENTRIES -->`定位锚点，写入采用临时文件加原子重命名，每次新增自动重建索引并通过`check`校验一致性。
- **全机通用范围**：本地手册面向同一主机下全部工作区共享，仅记录跨工作区成立的环境事实与已验证流程，不存放一次性任务进度或敏感凭据。
