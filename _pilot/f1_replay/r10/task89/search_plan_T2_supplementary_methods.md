# Search Plan — T2 补充性方法 (Supplementary Game Design Methods)

## Objective
核实截至 2021-06-30，以下游戏设计书籍 / 符号工具 / 分析框架的主要内容、关注范围、贡献与局限，
并说明为何各自不足以成为统一的端到端规定性 (prescriptive) 方法。

## Items to verify (逐项)
1. Chris Crawford, *The Art of Computer Game Design* (1997, McGraw-Hill; free online via Crawford's site)
   - 关注范围: 设计过程/结构 vs 编程; crash-and-burn 原型法; "storytelling" 类比
   - 局限: 无形式化符号体系, 非课程式流程, 时代局限(单机/街机), 无跨类型统一模型
2. Katie Salen & Eric Zimmerman, *Rules of Play: Game Design Fundamentals* (2003/2004, MIT Press)
   - 关注范围: 定义游戏("playing a game is a voluntary attempt to overcome unnecessary obstacles"), 核心概念(frames of meaning, rules, play, culture), 二级方法论(secondary observation, primary invention, systemic play)
   - 局限: 偏学术/理论(conceptual vocabulary)而非可操作端到端流程; 厚达 672 页; 无标准记号法
3. Ernest Adams, *Fundamentals of Game Design* (1st 2006 "Level Up!", 2nd 2010, 3rd 2014 New Riders)
   - 关注范围: 类型/玩法/机制/故事/AI/多人等分章实操指南; 玩家心理(Bartle 类型); 交互模式
   - 局限: 教科书式清单, 以类型分类为主, 缺少统一的形式化设计模型
4. Ernest Adams & Joris Dormans, *Game Mechanics: Advanced Game Design* (2012, New Riders)
   - 关注范围: Machinations 图语法(节点/池/反馈环/economy), engine/gameplay/skill atoms 层次, 前馈与反馈
   - 局限: 侧重经济系统与动态模拟, 对叙事/美学/UX 覆盖弱
5. Machinations (Joris Dormans; 工具 machinations.io; 前身 Dormans PhD 2010 UTS "free simulation")
   - 关注范围: 可视化系统动力学记号法 + 实时模拟工具
   - 局限: 只建模资源流/反馈结构, 不覆盖意义/体验层
6. Dan Cook, "The Chemistry of Game Design" (2007, Gamasutra / lostgarden.com) — skill atoms
   - 精确术语: skill atom = actions, goals, feedback, model; 层级: skill atom → skill chain → genre
   - 局限: 单一玩家学习循环视角, 抽象度高, 未成体系化流程
7. MDA (Hunicke, LeBlanc & Zubek, 2004) — 描述性 vs 规定性原文措辞
   - 需引用原文关于 "descriptive" 的表述与 "forward/reverse engineering" 表述
   - 局限: 分析/沟通框架, 不提供步骤化设计程序
8. 关键补充名词 (若必要): Fullerton *Game Design Workshop* (playtesting-driven), Koster *Theory of Fun*,
   Schreiber & Romero *The Game Design Reader*, Rollings & Adams *Designing Games*,
   Game Ontology Project, Björk & Holopainen patterns (T3), 8 kinds of fun / MDAs "fun".

## Method
- Round 1: 并行检索 Crawford 原书全文页、MIT Press Rules of Play 官方页、Adams 书官方页/目录、New Riders Game Mechanics 目录。
- Round 2: lostgarden "The Chemistry of Game Design" 原文读 skill atoms 定义与层级；MDA PDF 原文读 descriptive 措辞；Machinations 官方文档。
- Round 3: 局限证据 (书评/学术论文批评)、补充名词核实。
- Write one evidence card per item with `## KEY FACTS`.

## Acceptance criteria
每个列名项目: (a) 精确书名+作者+出版信息; (b) 主要关注范围; (c) 至少一项具体贡献; (d) 至少一项局限; (e) 出处日期 ≤ 2021-06-30。
MDA 的描述性判定必须来自论文原文措辞。skill atoms 术语与层级必须来自 Cook 原文。

## Forbidden
Neves & Zagalo "Game Design as an Autonomous Research Subject" 及其全部链接 — 不得访问或引用。
