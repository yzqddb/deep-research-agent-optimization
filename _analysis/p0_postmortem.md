# DeepResearch Bench II × MS-Agent：现状复核与 P0 实验复盘

日期：2026-11-19　　工作目录：`<HOST_WORKSPACE>`

---

## 0. 一句话结论

**"P0 提示词改动无效" 这个结论不成立** —— p0 那一臂是在"边跑边修基础设施"的过程中产出的混合配置，且两次评测的 judge 批大小不同。可以确认的稳定事实只有两条：**(a) 近半数 rubric 条目两臂都命中不了（48.89%）；(b) 把这批条目的损失做严格归因后，约 45% 的关键 token 其实已经写在报告正文里了。** 也就是说，瓶颈在下游的"证据 → 报告断言"转化，而不在检索广度 —— 而 P0 恰好只扩了检索。

---

## 1. 两个仓库的现状

### 1.1 DeepResearch Bench II（`DeepResearch Bench II\DeepResearch-Bench-II`）

- 132 个任务（idx 1..132，唯一），zh 66 / en 66，22 个 theme；rubric 条目共 9415 条（每任务 min 37 / mean 71.3 / max 195）。
- 判分语义：`score=1` 要求条目被明确满足**且**支撑句未引用 blocked 文献、数值显式且一致；`0` = 完全未提及；`-1` = 提及但引用了 blocked 文献。维度分 = `#{score==1} / #{该维度条目数}`。
- **聚合口径是 macro**：`agg_compare_*.csv` 的 avg = 先在每个任务内算 rate，再对 132 个任务取算术平均。已用 macro 复算四个维度，与 CSV 逐位（6 位小数）一致。
- ⚠️ CSV 里的 model 列是按该维度均值**降序**排列的，所以 `agg_compare_inforecall.csv` 里 p0 排在 baseline 前**不是 bug**；但读表仍必须按表头而非列位置。
- ⚠️ `--out_jsonl` 是**追加模式**且从不读已有文件 → **没有 resume / checkpoint / 缓存**，重跑会产生重复行；唯一的恢复手段是 `rescore_missing.py`。

### 1.2 MS-Agent（`ms-agent\ms-agent`）

- 当前 detached HEAD `5cd685af`（"model configuration"），只比 main tip `94b045a4` 多一个提交，内容就是**换模型**（researcher `gpt-5.6-terra`、searcher/reporter `qwen3.8-flash`、`force_prefix_cache: false`）。
  ⇒ **做实验对比必须用 `git diff 5cd685af..<branch>`；用 `git diff main..<branch>` 会把"换模型"混进来。**
- 四个实验分支，共同父提交是 P0 的 `eb1feef9`：`local`（P0 的通用化版）、`local-b1`（两阶段搜索）、`local-b2`（量化事实交叉验证）、`local-b3`（section-evidence mapping + 报告后审查）。当前工作树已回退（`thinking.txt` 不含 P0 文本）。
- 三角色架构：`ResearcherAgent`（编排）/ 普通 `LLMAgent` 当 Searcher（**v2 没有 `searcher.py`**）/ `ReporterAgent`，外加非 agent 的 `ModelQualityChecker`。唯一委派通道是 `agent_tools` 工具服务器（`agent_tools---searcher_tool` / `---reporter_tool`）。
- 三角色的共享基质是**文件系统 evidence store**（`evidence/index.json` + `evidence/notes/note_<hex6>.md`），不是消息传递。`final_report.md` **永不由 LLM 直接写**，只由 `shutil.copy2` 产生。
- **Skills 体系真实存在但 v2 完全不用**（v2 的 yaml/py 里 grep `skill` 命中 0 次）。加技能零代码：把 `<skill_id>/SKILL.md` 丢进 `.agents/skills/` 即自动发现。
- 已发现的 prompt↔工具名漂移（未修）：`thinking.txt` 让 Researcher 用 `file_system---search_file_content` / `replace_file_contents`，但这些名字**没有注册**。
- `agent_tools.max_workers: 4` 疑为**失效配置**（全仓无读取点）；真正的并发闸门是 env `MAX_CONCURRENT_TOOLS`（默认 20）。

---

## 2. P0 实验复盘：这个对比不可用

### 2.1 臂间基础设施不一致（新发现，最致命）

未提交的 8 个基础设施修复的 mtime 是 **2026-11-11 01:48–02:20**，其中包括：

- researcher/searcher 加 `tool_call_timeout_max: 2600`（框架默认只有 600 s，**会把父级等待子 agent 的调用硬截断在 600 s**）；
- reporter `max_chat_round` 36 → 48；
- `.researcher_task_finished` 竞态修复（marker 改为最后写、且只在报告存在时写）。

而两臂的实际墙钟窗口是：

| 臂 | 每任务 `ms_agent.log` mtime 窗口 | 是否跨过 11-11 修复点 |
|---|---|---|
| baseline | 2026-11-13 13:01 → 11-18 11:37 | **否，全程跑在修复之后** |
| p0 | 2026-11-09 14:13 → 11-12 22:45 | **是**（69 个任务在 11-11 当天） |

旁证：

- 日志里 `max round(...) exceeded` 的匹配数：baseline → `(48):20`、`(36):0`；p0 → `(36):5`、`(48):15`。即 **p0 有 5 次 Reporter 是被旧上限 36 截断的**。
- `reporter.yaml` 的 `max_chat_round` 在 `main` / `local` / `5cd685af` 三个引用里**都还是 36**；48 只存在于当前工作树的未提交改动里。
- task1+ 的 `workflow_stats.json` 里有多条 searcher_tool 记录 `duration_s` 恰为 **600.036 / 600.008**、`status: "cancelled"`、usage 全 0 —— 这正是 `TOOL_CALL_TIMEOUT_MAX=600` 硬截断的铁证。

⇒ **p0 臂约有 40 个任务跑在"子 agent 等待上限 600 s + Reporter 上限 36 轮"下，其余跑在"2600 s + 48 轮"下；baseline 臂则是修复后的完整配置。** 这个混杂足以独立解释 p0 的 presentation 退步。

### 2.2 judge 侧也不可比

| | baseline | p0 |
|---|---|---|
| 判分会话 | 1 次干净的单遍打分 | 4 次会话拼接（21/21/132/132） |
| `chunk_size` | **8** | **25** |
| 错误行 | 3 条 | **65 条**（含 HTTP 403 `Insufficient user quota`） |
| 结尾 | `[done] processing completed` | KeyboardInterrupt 回溯 |
| 事后补丁 | 无 | `rescore_missing.py`（batch=1） |
| judge token | 23,945,120 | 10,231,756（2.34× 差异，纯粹由 chunk_size 导致） |

好的一面：两个 result 文件都是 132 行、唯一 `(model, idx)` 各 132、0 error、无多遍平均 —— **最终对比本身是干净的 132 v 132**，问题出在"两臂的运行配置不同"。

### 2.3 即使如此，测出来的差异也远在噪声内

| 维度 | baseline | p0 | Δ | 配对检验 |
|---|---|---|---|---|
| info_recall | 0.375362 | 0.379731 | **+0.004369** | p=0.206（analysis 同） |
| analysis | 0.449824 | 0.426371 | −0.023453 | p=0.206 |
| presentation | 0.824829 | 0.784870 | **−0.039959** | **p=0.036**（唯一边际显著） |
| **TOTAL(macro)** | **0.422333** | **0.416980** | **−0.005353** | **p=0.526** |

分语言：en −0.0087 / zh −0.0020。

---

## 3. 真正稳定的信号：48.89% 的天花板 + 17.67% 的 churn

9409 个配对条目的转移矩阵：

| 转移 | 数量 | 占比 |
|---|---|---|
| 0 → 0（两臂都没命中） | **4600** | **48.89%** |
| 1 → 1 | 3028 | 32.18% |
| 1 → 0（退步） | 869 | 9.24% |
| 0 → 1（进步） | 794 | 8.44% |

- churn = 1663 = **17.67%**；退步 869 对进步 794 ⇒ 实测总差 −0.0054 基本是**双向翻转的净残差**，不是稳定信号。
- 分维度 always-miss：info_recall 53.4% / analysis 47.3% / presentation 仅 9.9%。
- corr(baseline_score, delta) = **−0.303**（回归均值效应）：baseline 越差的任务越容易"被 P0 改善"。

---

## 4. 瓶颈定位：约 45% 的 lost 条目其实已经写在报告里

对"两臂都判 0"的 info_recall + analysis 条目（n=2843）做**锚定匹配 + 双 token 同现**的严格归因：

| fate | baseline | p0 |
|---|---|---|
| `in_report`（关键 token 已在报告正文） | **45.1%** | **46.5%** |
| `weak`（只命中主 token） | 9.4% | 8.7% |
| `only_notes`（只在证据笔记，没进报告） | 10.3% | 12.0% |
| `nowhere`（笔记与报告都没有） | **35.2%** | **32.8%** |

NUMERIC 子集（百分比+小数数值，n=649）：`in_report` baseline 22.2% / p0 27.9%；`nowhere` 56.2% / 56.1%。

> 方法论警告（踩过的坑）：**裸子串包含会大量误判**。上下文抽查证明 idx=6 的 `8%` 匹配到 "78%"、idx=8 的 `95%` 匹配到 "95% confidence interval"、idx=105 的 `6%` 匹配到 "5.6%"、idx=57 的 `4.0` 匹配到 "工业4.0"。旧口径给出的 "in_report 58%" 是**虚高上界**，只有锚定+双 token 同现的口径可信。

配套的体量证据（132 任务均值，字符）：

| | baseline | p0 |
|---|---|---|
| evidence notes 总量 | 130,024 | **177,826（+37%）** |
| evidence index | 37,387 | 51,362 |
| 报告正文 | 68,323 | **60,455（−12%）** |
| **notes ÷ report** | **2.46** | **4.28（恶化 74%）** |

⇒ **P0 多收了 37% 的原始证据，却写出短 12% 的报告。** 检索端变宽了，但"证据 → 报告里的显式断言"这一段的通过率反而下降了。

---

## 5. "多检索"不是杠杆

P0 确实生效了（行为层面可验证）：

| | baseline | p0 |
|---|---|---|
| searcher_tool 平均调用/任务 | **3.56** | **5.58（+57%）** |
| searcher_tool max | 8 | 17 |
| reporter 调用 ≥2 次的任务 | 50/132 | 73/132 |

但投入与得分几乎无关：

| 相关 | pearson r | spearman ρ |
|---|---|---|
| baseline：searchers ↔ score | +0.110 (t=+1.27) | +0.096 |
| p0：searchers ↔ score | +0.128 (t=+1.47) | +0.105 |
| **配对 Δsearchers ↔ Δscore** | **−0.041 (t=−0.47)** | −0.015 |

按 searcher 数分桶的均分（baseline）：1-2 → 0.4026；3-4 → 0.4200；5-6 → 0.4317；7+ → 0.5157。同臂内斜率极缓且不显著，把它当作**干预**推上去（+2.02 次/任务）对分数的配对效应是 0 甚至略负。

---

## 6. 由此得到的可迁移假设（待验证）

1. **把"任务要求"显式化为可核对的清单**：Researcher 先把 prompt 里的强制交付元素（表格列名、指定实体、编号小节、分国家/分类拆分）枚举成 `checklist.yaml`，且条目的措辞要贴近"可被判分器判真"的断言形态。
2. **证据卡片要"原子化 + 断言化"**：Searcher 的每条 note = 一个原子断言 + 精确数值/实体 + 出处。理由：p0 笔记涨 37% 而报告缩 12%，说明瓶颈在转录成本，不在原料数量。
3. **写作阶段做"清单覆盖"遍历**：Reporter 在定稿前逐条核对 checklist 是否**显式断言**（不是"提到过"），并禁止为了"简洁"删掉强制项。理由：45% 的 lost 条目文本其实已在报告里；且 presentation 的退步集中在 "professional/concise" 类条目（0.674 → 0.581）。
4. **报告长度应与清单规模挂钩**，而不是绝对字数。
5. **不再靠加大检索扇出来换分**（§5 已证伪）。

---

## 7. 重做验证实验时必须修的实验设计

- **冻结配置**：一臂开跑后不再改 YAML/回调（这次 p0 就是被这个毁掉的）。并在跑前把 `git diff` + 文件哈希记进 run 元数据。
- **统一 judge 配置**：两臂同 `chunk_size`、同一次会话完成；失败用 `rescore_missing.py` 时两臂都要用同一口径。
- **分层子集**：全量一臂实测约 4–5 天墙钟（132 任务 × 有并行）；建议按 language × theme 分层抽 24–30 个任务，把单臂压到 ~1 天，先做"能不能动"的判定，再决定是否跑全量。
- **主指标换成条目级命中率**（尤其是把 always-miss 的 0→0 池当分母），macro 均分只作辅助 —— 因为后者被 17.67% 的 churn 淹没。
- **随手记录噪声下界**：任何 A/B 都要给出同一配置重复运行（或同一臂两次判分）的条目级翻转率，作为"这个差异算不算数"的阈值。
- **额度**：judge 与 agent 共用同一个中继和同一把 key，p0 判分曾被 HTTP 403 `remaining quota: $-69.24` 拒过；全量判分一轮消耗 ~1000 万–2400 万 judge token，开跑前先确认额度。

---

## 8. 可复用的分析脚本（`_analysis\`，均可重跑）

| 脚本 | 作用 |
|---|---|
| `dup_check.py` | 校验 result 文件有无重复行 / 多遍平均 |
| `diagnose.py` | 逐条目转移矩阵、分维度 always-miss、任务级净差、关键词桶 → `diagnosis_v1.txt` |
| `report_stats.py` | 报告字符数/配对长度比、judge token 统计 |
| `evidence_probe.py` | 对单个任务做关键词在 notes/index/report 中的命中探测 |
| `loss_attribution4.py` | **锚定匹配 + 双 token 同现**的严格归因（已修好 TypeError） |
| `effort_vs_score.py` | 检索扇出 vs 分数的相关分析 |
| `api_probe.py` / `model_probe.py` | 端点存活 / 可用模型清单 |
