# paper/：Murmuration存档论文与构建说明

> **存档状态（2026-12-05起）**：外部投稿计划（含arXiv）已由项目负责人取消。本目录作为仓库内的完整学术成果档案长期保留与维护，不再执行对外投稿流程。

## 1. 论文基本信息

- **标题**：*Murmuration: Federating LLM Agents Across Machines with Nothing but Text*
- **作者**：Lifeng Tian（通讯作者，`xuanjat77@gmail.com`）、Chengxu Han（`chengxuhan0313@163.com`）
- **版式与规模**：IEEEtran期刊双栏排版，9页、5图、1表、31条参考文献
- **许可协议**：CC BY 4.0（与仓库[NOTICE.md](../NOTICE.md)一致）

## 2. 目录文件清单

| 文件路径 | 说明 |
|---|---|
| [main.md](main.md) | 论文权威Markdown源文（覆盖摘要、第1至第9节与31条参考文献） |
| [arxiv/main.tex](arxiv/main.tex) | 同步更新的IEEEtran LaTeX源文（内联`thebibliography`，双遍`pdflatex`直接编译） |
| [arxiv/main.md](arxiv/main.md) | 与[main.md](main.md)保持同步的归档源文副本 |
| [arxiv/abstract.txt](arxiv/abstract.txt) | 纯文本精简摘要（1920字符以内，不含LaTeX命令） |
| [arxiv/metadata.md](arxiv/metadata.md) | 论文归档元数据与本地`pdflatex`构建命令 |
| `figures/`与`arxiv/figures/` | 论文引用的5幅核心图件（`fig1-overview`、`figure-b-agent-message-flow`、`fig2-field-dashboard`、`fig3-ablation`、`figure-a-cluster-architecture`） |
| `review-r1.md`、`review-r2.md` | 2026-11-08至11-09两轮内部隔离审稿与闭环修订台账（历史记录） |

## 3. 章节结构与仓库工件对应关系

- **第1至第2节（引言与系统设定）**：跨机异构智能体协作的三重结构性障碍、与Super-agent及平台级方案的定位区分、零入站端口与可审计约束。
- **第3节（纯文本协调房间）**：对应[spec/room-protocol.md](../spec/room-protocol.md)与6条设计规则（R1至R6），配图1（总览）与图2（单轮跨机消息时序）。
- **第4节（语义级传输模型）**：对应[docs/07-transport-model.md](../docs/07-transport-model.md)，包含定义1至5、命题1至3及成本界推导、MAST失效分类对位与学术谱系。
- **第5节（组织治理层）**：对应[docs/03-governance.md](../docs/03-governance.md)与[docs/04-watchkeeping.md](../docs/04-watchkeeping.md)，涵盖岗位分账、事故驱动版本化手册、`ack`义务与时间触发值守。
- **第6节（实证研究与第二部署）**：整合11天5机田野运行台账（[case-study/](../case-study/)，配图3）、自然对照（[docs/research/natural-ablation.md](../docs/research/natural-ablation.md)）、同窗拉丁方受控消融（[docs/experiments/ablation-results/](../docs/experiments/ablation-results/)，配图4）及三机本地推理拓扑实测（[cluster-llm/](../cluster-llm/README.md)，配表1与图5）。
- **第7至第9节（对比评估、设计边界与结论）**：对应[docs/research/novelty-matrix.md](../docs/research/novelty-matrix.md)的49系统×10维对标分析、系统假设边界与总结。

## 4. 本地PDF重建命令

```bash
cd paper/arxiv
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex
```
