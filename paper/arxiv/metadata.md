# 论文归档元数据与构建说明（v7）

> **存档状态（2026-12-05起）**：arXiv及外部投稿计划已永久取消，本文件仅保留论文结构化元数据与本地LaTeX复现构建命令，不再执行对外提交流程。

## 1. 论文归档元数据

| 字段 | 值 |
|---|---|
| 许可协议 | CC BY 4.0（与仓库[NOTICE.md](../../NOTICE.md)一致） |
| 学科分类 | 主类`cs.MA`（Multiagent Systems）；交叉类`cs.DC`（Distributed, Parallel, and Cluster Computing）、`cs.AI` |
| 论文标题 | Murmuration: Federating LLM Agents Across Machines with Nothing but Text |
| 作者 | Lifeng Tian（通讯作者，`xuanjat77@gmail.com`）；Chengxu Han（`chengxuhan0313@163.com`） |
| 纯文本摘要 | 见[abstract.txt](abstract.txt)（无LaTeX命令，1920字符以内） |
| 规模与版式 | 9页、5图、1表、31条参考文献（IEEEtran期刊双栏模板） |
| 仓库与工件 | https://github.com/xuanjat/murmuration |
| ACM分类 | I.2.11 |

## 2. 本地PDF复现构建

```bash
cd paper/arxiv
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex
```

编译说明：参考文献已内联为`thebibliography`环境，无需运行`bibtex`；数学证毕符号使用`\blacksquare`，文献`[12]`中文标题已规范英译并标注`(in Chinese)`，确保标准`pdflatex`在无CJK字库环境下零报错编译。

## 3. 归档打包命令（可选）

```bash
cd paper/arxiv
tar -czf arxiv-source.tar.gz main.tex \
  figures/fig1-overview.pdf \
  figures/figure-b-agent-message-flow.pdf \
  figures/fig2-field-dashboard.pdf \
  figures/fig3-ablation.pdf \
  figures/figure-a-cluster-architecture.pdf
```
