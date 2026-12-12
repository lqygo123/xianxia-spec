# Xianxia Spec — 可计算的严谨修仙世界观设定集

这是一个以**物理学、生态学与经济学第一性原理**构建的修仙世界观规范工程。

核心目标不是堆砌形容词，而是建立一套**数值可控、逻辑闭环、数学可算**的底层世界规则，让人口承载上限、生产成本底线、种族生态张力与不同制度选择的物理代价从底层约束中**自然涌现**。

---

## 核心设计原则

1. **反“品阶倒果为因”（Emergent Taxonomy）**
   - 境界（炼气/筑基/金丹/元婴/化神/炼虚/合体/大乘）、灵石品阶（下/中/上/极品）、法器/丹药/灵脉品阶，**都不是世界运行的底层原因**，而是修士社会为了便于交流、分级与交易，对连续物理量（灵能密度 $\rho$、总量 $E$、纯度 $\eta$、吞吐功率 $P$）划分出的**观测刻度与相变区间**。
2. **类物理定律的硬约束**
   - 第 0 层只新增一种灵能场。意识由物理介质承载，物质和灵能通过可复现的调制过程交换能量与动量。八境是稳定性分析需要解释的参考结构。见[主规范](spec/00-axioms-and-units.md)、[场论推导](spec/00b-field-theory.md)和两轮方案原文（[灵能场](proposals/00-1-qi-field.md)、[形式化](proposals/00-2-formalism.md)）。
3. **低魔写实、上限可控**
   - 能量、战力与寿元采用温和可控的对数尺度，所有客观宏观约束（如灵脉年通量、稳态人口承载、一颗筑基丹的热力学与工时成本底线、跨洲传讯/物流代价）均由底层参数推导并由脚本验算；具体成交价、宗门财政与组织形态则作为叠加特定制度与分配方案后的衍生结果。
4. **单一数据源（Single Source of Truth）**
   - 所有硬参数集中存放在 `data/*.yaml`，`spec/*.md` 负责阐述物理逻辑与公式，`model/*.py` 负责自动计算与守恒律校验。修改任意一个底层常数，全盘数值同步联动。

---

## 工程范围界定

- **核心定位**：**0–5 层纯客观规律底座**（不以人的意志或政体为转移的物理、材料、生态、个体动力学、人口承载与客观生产/基建成本规律）。
  - **覆盖位面**：人界（炼气 → 筑基 → 金丹 → 元婴 → 化神）+ 灵界（炼虚 → 合体 → 大乘）及同级平行异质位面。
  - **政治与治理剥离**：封建宗门、修仙王朝、现代工业科层制或公有制计划统筹均属于**运行在 0–5 层客观规律之上的不同制度解**，不硬编码进底层 Spec。
- **体系边界**：**大乘之上（神界 / 概念级法则改写）不纳入考虑**
  - 超出能量守恒与常量表约束的高维法则体系不在本工程支撑范围内，仅将大乘飞升作为最上层的净流出接口（见 [99-future-interfaces.md](spec/99-future-interfaces.md)）。

---

## 目录结构

```text
xianxia-spec/
├── README.md                      # 项目总览与设计原则
├── AGENTS.md                      # 架构原则与第一性原理建模约束
├── TODO.md                        # 各层待闭合方程清单
├── spec/                          # 核心设定规范（0–5 层纯客观规律，严格无环依赖 DAG）
│   ├── 00-axioms-and-units.md     # 第 0 层基本场、宏观原语与参考标尺
│   ├── 00a-bottlenecks-and-auxiliaries.md # 跃迁速率与破境辅料
│   ├── 00b-field-theory.md         # 场耦合、候选凝聚条件与稳定性检验
│   ├── 00c-information-and-consciousness.md # 意识、调制与身份连续性
│   ├── 01-elements-and-races.md   # [已定稿] 第1层：五行、异种灵气、本源时空、灵材与种族内秉硬件
│   ├── 02-cosmology-and-veins.md  # [规划中] 第2层：位面尺度、灵脉通量、生态收支与量劫/潮汐宏周期
│   ├── 02a-scale-and-population-target.md # [校准靶心] 人界与灵界空间、灵脉与人口规模参考锚点
│   ├── 03-cultivation-model.md    # [规划中] 第3层：个体修炼 dE/dt、寿元函数、神识与战斗动力学
│   ├── 04-demographics.md         # [规划中] 第4层：客观稳态人口承载、金字塔与空间密度分布
│   ├── 05-economy-and-pricing.md  # [规划中] 第5层：客观生产函数、热力学成本锚与物流/传讯/培训成本
│   └── 99-future-interfaces.md    # 体系边界说明：大乘之上不纳入考虑，仅留飞升净流出接口
├── proposals/                     # 设计讨论原文，采纳范围以 spec/ 为准
├── appendix/                      # 番外试算与衍生专题（与主规范目录隔离）
│   ├── appendix-01-yield-scaling.md # [番外 01] 当量与破坏尺度对照
│   ├── appendix-02-mobility-and-modern-warfare.md # [番外 02] 人界飞行、神识、防御与现代武器对抗
│   ├── appendix-03-civilization-breakthroughs.md # [番外 03] 文明级科技破局与合法“物理外挂”备忘
│   ├── appendix-04-scale-benchmark-and-mortal-comparison.md # [番外 04] 全八境体量校准、凡人军力对抗与古典修仙对标
│   ├── appendix-05-five-spirit-root-late-game.md # [番外 05] 五灵根的高阶宽带天线红利推论
│   ├── appendix-06-game-design-concept.md # [番外 06] 游戏化设计构想：尺度升维开放世界（B→A→C）
│   └── appendix-07-sarenmir.md     # [番外 07] 岑脊语的语法、文字和词典
├── data/                          # 单一数据源（YAML 参数表）
│   ├── physics.yaml               # 第 0 层物理约束、八阶参考标尺与空间泡拓扑
│   └── elements_races.yaml        # [已定稿] 第1层五行、异种灵气、灵材、灵根与种族常数
└── model/                         # Python 数值推演与一致性校验引擎
    ├── physics.py                 # 两层共用的提纯保留率
    ├── test_checks.py             # 参数边界与反例回归测试
    ├── check_layer0.py            # [已通过] 第0层公理、相变刻度与位面拓扑验算脚本
    └── check_layer1.py            # [已通过] 第1层属性、本源时空、灵材与灵根验算脚本
```

---

## 快速校验

需要 Python 3.9+ 及 `PyYAML`：

```bash
python3 model/check_layer0.py
python3 model/check_layer1.py
python3 -m unittest model.test_checks
```
