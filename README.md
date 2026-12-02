# deep-research-agent-optimization

把一个 deep research agent 拿去跑 **DeepResearch Bench II**（132 题、每题一份 rubric、共约 9,400 条要求），
单变量地改了 16 次，看分数动不动。**结论是：没有一次改动越过判分噪声，唯一一次"越线"是参照臂偏低造成的假阳性。**
真正有价值的是副产品：**一张"分数到底丢在哪"的损失地图**，以及一套"怎么判断自己的改动有没有用"的测量纪律。

> **只想快速了解进展：请读 [`docs/01-研究进展总览.md`](docs/01-研究进展总览.md)**（表格化、约 5 分钟）。

---

## 1. 先做这一步（约 1 分钟，零依赖）

仓库内所有被引用的数字都能自动重新推导，不需要网络、不需要 API key、不需要 GPU：

```bash
cd _analysis
python3 audit_summary_claims.py     # Python 3.8+ 即可，只用标准库
```

期望：末尾打印 `N/N claims reproduced from artifacts` 与 `all quoted numbers reproduce exactly`，
退出码 0（`N` 会随文档更新变化，不要当成固定常数）。任一数字对不上会打印差异并以非零退出。

## 2. 文档导航

| 文档 | 给谁看 | 内容 |
|---|---|---|
| **[`docs/01-研究进展总览.md`](docs/01-研究进展总览.md)** | **接手人 / 导师（先看这个）** | 结论、结果表、损失地图、反面实验、建议、未花的钱 |
| [`docs/02-复现与验证.md`](docs/02-复现与验证.md) | 要动手验证的人 | 三条验证路径、外部依赖从哪来、期望输出、常见报错 |
| [`docs/03-材料清单.md`](docs/03-材料清单.md) | 要找文件的人 | 每个目录/文件是什么、哪些没放进仓库、怎么补 |
| [`_analysis/REPORT_TO_ADVISOR.md`](_analysis/REPORT_TO_ADVISOR.md) | 导师 | 2 页中文简报（本文档的详细版） |
| [`_analysis/TRANSFERABLE_SUMMARY.md`](_analysis/TRANSFERABLE_SUMMARY.md) | 任何做 deep research 的人 | 可迁移结论的证据分级总表（`proven` / `sized` / `null`） |
| [`_analysis/TRANSFERABLE_ASSETS.md`](_analysis/TRANSFERABLE_ASSETS.md) | 复用代码的人 | A1–A12 可复用资产（仪器 + 方法） |
| [`_analysis/TRANSFERABLE_PLAYBOOK.md`](_analysis/TRANSFERABLE_PLAYBOOK.md) | 要做类似实验的人 | 操作手册：怎么做单变量实验、怎么避免仪器骗你 |
| [`_analysis/TRANSFERABLE_OPTIMIZATIONS.md`](_analysis/TRANSFERABLE_OPTIMIZATIONS.md) | 同上（按主题检索） | 逐条发现 + 每条的证据与定价 |
| [`_analysis/RUNBOOK_rounds.md`](_analysis/RUNBOOK_rounds.md) | 要追细节/时间线的人 | 原始实验日志（§1–§90，含每次改动的动机与数据） |

## 3. 仓库结构

```
.
├── README.md                  ← 你在这里
├── docs/                      ← 给人读的三份文档（中文）
└── _analysis/                 ← 实验主目录：117 个脚本 + 10 份研究文档（其中 6 份被校验器逐条回推）+ 155 个派生结果
    ├── audit_summary_claims.py    全量校验器（唯一保证"仓库内自足可跑"的入口）
    ├── *_common.py / *_probe.py … 各仪器的实现
    ├── results/                   派生结果（JSON/TSV，gate 的事实来源）
    ├── judge_outputs/             3 份裁判原始输出（10 MB，使 gate 脱离上游仓库自足）
    └── _freeze/                   9 个臂的 git 头哈希 + worktree diff（代码状态的精确快照）
└── _pilot/f1_replay/          ← 12 个写入侧重放 cell（r10 控制组 / r11 处理组，6 题×2 臂）
```

## 4. 数据与复现边界（重要）

| 材料 | 在仓库里？ | 原因 / 获取方式 |
|---|---|---|
| 我们自己的脚本、文档、派生结果、裁判输出、重放 cell | ✅ 约 57 MB | 足以**重新推导文档里的每一个数字** |
| 11 GB 原始运行目录（每题的笔记、网页、报告、日志） | ❌ | 体积过大。**损失地图、重放类仪器需要它才能重跑**；见 `docs/02-复现与验证.md` |
| 上游基准 `imlrz/DeepResearch-Bench-II` | ❌ | 公开仓库，按 commit pin 自行 clone（题面 + rubric） |
| 上游 agent `modelscope/ms-agent` | ❌ | 公开仓库，按 commit pin 自行 clone（被测代码） |
| API key、密钥池、本会话记录 | ❌ | 隐私与安全 |

**清洗声明**：本仓库内**没有**任何本机绝对路径、用户名、密钥或 token（已做全局替换与扫描）。
基准 rubric 从未被喂给被测写作者，仓库内也不含 rubric 数据本身。

## 5. 状态

- 研究阶段：**已收口**（三个候选方向全部以"不花钱的证伪"结束，付费臂一个未开）。
- 校验状态：`_analysis/audit_summary_claims.py` 全绿（见第 1 节命令）。
- 本仓库为导师接手准备的交接快照；结论文档的日期见各文档首尾。
