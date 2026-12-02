[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md) · [Français](README.fr.md)

<div align="center">

<img src="assets/assistant-hero.png" alt="Algorithm Engineer Loop — Your general-purpose algorithm engineering assistant" width="100%" />

# Algorithm Engineer Loop

**你的通用算法工程师助手：把实际需求，变成可执行、可验证的算法方案。**

理解需求 · 定义问题 · 设计实验 · 迭代模型 · 验收交付

[![Core tests](https://github.com/algocove/algo-engineer-loop/actions/workflows/tests.yml/badge.svg)](https://github.com/algocove/algo-engineer-loop/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Core dependencies](https://img.shields.io/badge/Core-standard_library-16877A)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

[观看 Demo](#看它如何工作) · [快速开始](#快速开始) · [能力矩阵](#能力矩阵) · [系统设计](#系统设计) · [数据合同](contracts/optimization.md) · [Agent 入口](SKILL.md)

</div>

---

## 说出问题，让助手组织解决路径

“暗场识别总出错”“读数偶尔跳变”“模型太慢”“数据很多，却不知道该先清洗哪一批”——你面对的通常是一个实际问题，而不是已经定义好的模型任务。

**Algo Engineer Loop 把需求理解、问题建模、数据诊断、实验设计和验收组织成一条连续的工作流。** 它帮助宿主 AI Agent 检查已有实现，选择合适方法，使用工具验证假设，再根据证据推进下一步。

> 通用的是工程方法与分析接口。当前提供21种任务定义与路由，原有视觉路线附带专业子Skill约定；各类训练器、合成器与领域适配器需要接入已有项目。它不是独立聊天模型，也不承诺自动解决所有算法问题。

![从用户需求到算法定义和验收约束](assets/requirement-map.png)

<table>
<tr>
<td width="33%"><strong>Understand the problem</strong><br/>先明确输入、输出、数据与成本，把业务描述转成可验证任务。</td>
<td width="33%"><strong>Engineer the solution</strong><br/>检查现有代码与模型，选择规则、数据优化、训练或运行时修复。</td>
<td width="33%"><strong>Prove the result</strong><br/>覆盖、质量和性能分别验收，留下完整证据与下一步行动。</td>
</tr>
</table>

## 看它如何工作

![通用算法工程师助手的需求到验收Demo](assets/assistant-demo.gif)

**演示过程**：实际需求 → 分组主动选样 → 域差异分析 → 拒识阈值选择 → 多目标验收 → 下一轮行动。

动图是对工具实际命令结果的排版回放，不是交互式应用录屏。需求拆解为Agent工作流示例；命令使用构造数据，图中数值不代表真实模型成绩。请求、报告和退出码见[演示证据](assets/showcase-evidence.json)。[静态预览](assets/demo-poster.png)适合不能播放GIF的阅读器。

## 不只给建议，也给可检查的结果

![分布差异、风险覆盖率与多目标验收图表](assets/optimization-reports.png)

- **左图：数据覆盖差异。** 找出合成与真实验证样本在不同场景的数量缺口，再决定定向补样。
- **中图：风险与保留率。** 调阈值时同时看错误风险与拒识代价，不能只留下少数容易样本。
- **右图：同时满足约束。** 示例精度达标，但延迟超过预算，工具仍拒绝放行。

以上图表由`optimization.py`的构造样本输出绘制；只演示判断逻辑，不是性能基准。

### 一条命令，从需求开始

把下面的请求交给能读取本仓库的Agent：

> 请使用 algo-engineer-loop。我的需求是：**[实际问题]**。数据在：**[路径]**，已有代码在：**[路径]**，约束是：**[质量/延迟/设备/预算]**。先把需求转成算法问题，检查现有实现，建立可验证基线；按证据迭代，并报告未解决项。不要把小子集成功当作全量完成。

详见[需求到算法问题](workflows/requirement-to-algorithm.md)。需求理解由宿主Agent完成；本仓库的脚本执行确定性分析与门禁。

## 快速开始

核心工具只需要 **Python 3.12+**，不需要 GPU，也不安装机器学习框架。

```bash
git clone https://github.com/algocove/algo-engineer-loop.git
cd algo-engineer-loop

# 运行测试
python -m unittest discover -s tests -v

# 跑通全部六项通用分析，生成请求和报告
python scripts/demo_optimization.py --output-dir work/optimization-demo

# 初始化真实任务的状态记录
python scripts/harness_state.py init --task-dir work/my-game --task-id my-game --task-type detection --requirement "审核全部指定视频帧"
```

私有仓库克隆需要自己的 GitHub 授权。Demo 使用**程序构造的测试样本**，用于验证接口与报告；其中数值不是游戏模型实测结果。真实任务按[全池协议](workflows/full-pool.md)生成解码清册和逐帧审核记录。

<details>
<summary><strong>在云端或 Agent 中使用</strong></summary>

- **GitHub Codespaces**：仓库 `Code → Codespaces → Create codespace on main`；项目提供开发容器，创建后自动运行测试。云实例需自行启动，可能消耗账号配额。
- **Codex Cloud**：授权此私有仓库作为环境源，使用 `python -m unittest discover -s tests -v` 验证环境。
- **本地 Agent**：让 Agent 读取 [SKILL.md](SKILL.md)，或将整个仓库放到其支持的 `skills/algo-engineer-loop` 目录。
- **GPU/训练**：开发容器不包含 CUDA；按任务配置训练环境和专业子 Skill。远程GPU查询为可选适配器，依赖 `requirements-optional.txt`。

</details>

## 能力矩阵

| 能力 | 可运行入口 | 解决的问题 | 实现边界 |
|---|---|---|---|
| 全池覆盖 | `coverage_gate.py` | 漏帧、漏ROI、子集冒充全量、未翻倍 | 核对清册与证据，不替代人工真值 |
| 主动学习 | `optimization.py select` | 审核量大、集中在同一段录像 | 分组均衡 + 不确定性排序；不跳过最终全池 |
| 实验与消融 | `optimization.py ablate` | 多因素同时改变，无法归因 | 单因素配置检查、同条件指标比较 |
| 真实—合成差异 | `optimization.py domain-gap` | 长尾状态缺失、实机效果落差 | 分桶分布与错误率分析；不自动渲染图像 |
| 校准与拒识 | `optimization.py calibrate` | 高分误识别、靠拒识掩盖错误 | ECE/Brier诊断、风险—覆盖率阈值选择；非概率重校准拟合 |
| 多目标验收 | `optimization.py gate` | 精度提升却延迟/显存超标 | 所有约束同时通过，缺失指标失败 |
| 新数据回归 | `optimization.py regression` | 新录像/版本上的局部退化 | 相同ID与GT配对、逐组检查、新失败清单；非无标签漂移检测 |
| 状态与恢复 | `harness_state.py` | 阶段断档、缺证据仍标记完成 | 状态记录 + 覆盖前置检查 |

通用工具的输入、输出、单位和限制见[优化合同](contracts/optimization.md)，执行时机见[优化循环](workflows/optimization.md)。

### 21 种任务路线，按问题选择方法

| 方向 | 任务类型 |
|---|---|
| 视觉理解 | 检测、分类/多标签、分割、跟踪、关键点/姿态、OCR |
| 数值与信号 | 血条定位回归、通用回归、时序预测、时序事件 |
| 检索与决策 | 图像/特征检索、异常检测、推荐与排序 |
| 语言与音频 | NLP分类/信息抽取、RAG问答、音频事件、语音转写 |
| 跨模态与工程 | 多模态融合、模型压缩加速、数据合成、部署 |

每条路线都有输入输出、候选指标、划分约束和最小基线；查看[完整目录](workflows/task-catalog.md)。状态CLI已接受全部21种类型。**任务定义和门禁已实现，不等于打包了21套训练器**：新增路线在训练前必须验证实际执行器和评估器，缺失则阻止启动。

```bash
python scripts/task_catalog.py --type forecasting
python scripts/harness_state.py init --task-dir work/forecast --task-id forecast --task-type forecasting --requirement "预测未来信号"
```

原有视频帧覆盖协议保留。文本、音频、查询与时间窗使用[通用样本合同](contracts/task-adapter.md)，仍检查唯一ID、逐轮翻倍、完整覆盖和数据隔离。

## 贡献与复现

贡献范围、证据要求、隐私规则和 Pull Request 检查清单见 [CONTRIBUTING.md](CONTRIBUTING.md)。项目采用 [Apache License 2.0](LICENSE)。

## 系统设计

```mermaid
flowchart LR
    A[需求与真实录像] --> B[任务合同与全池清册]
    B --> C[分组划分与标签审计]
    C --> D[选样 · 差异分析 · 实验设计]
    D --> E[外部训练与合成适配器]
    E --> F[逐帧预测与复核]
    F --> G{质量与覆盖均通过?}
    G -- 否 --> D
    G -- 是 --> H[冻结盲测 · 导出 · 部署验收]
    H --> I[带证据的交付]
    J[新录像与版本回归] --> D
```

```text
algo-engineer-loop/
├── SKILL.md                 Agent入口与编排原则
├── contracts/               输入、指标和交付合同
├── workflows/               P0–P9、全池协议、优化循环
├── adapters/                算力与外部工具边界
├── evidence/                质量门禁与证据规则
├── scripts/                 可执行分析和状态工具
├── tests/                   隔离回归测试
├── assets/                  项目说明图
├── .devcontainer/           云端开发环境配置
└── .github/workflows/       自动测试配置
```

## 全量意味着什么

![逐轮唯一真实帧槽覆盖计划](assets/coverage-schedule.png)

*图示为合同规定的扩量计划，不表示已经执行过这次训练。*

**原始帧槽总池 ≠ 已筛选样本 ≠ 训练集 ≠ 独立测试集。**

1. 从实际解码结果固定所有视频的帧数与ROI清单。
2. 逐轮累计唯一开发ID至少翻倍：`500 → 1,000 → 2,000 → … → 全部`，初始量由任务定义。
3. 增强副本、重复采样和合成图片不计作新增真实帧；未知、未裁和隔离未处理保留在未完成分母。
4. 最终同一权重覆盖所有帧槽并留审核证据；训练、验证、盲测分别统计。

```bash
# 检查已完成扩量轮；不代表全池已完成
python scripts/coverage_gate.py --task-dir work/my-game --partial
# 要求开发池全部完成
python scripts/coverage_gate.py --task-dir work/my-game
# 要求最终同一权重覆盖并复核全部帧槽
python scripts/coverage_gate.py --task-dir work/my-game --final
```

缺少真实合同和证据时拒绝通过是预期行为。全池审核不能替代[独立测试纪律](evidence/gates.md)。

## 优化一次，而不是只改一个数字

以“合成图标验证好、暗场真实录像误识别多”为例：

| 步骤 | 动作 | 产物 |
|---|---|---|
| 定位 | 按暗场/尺寸/遮挡分桶比较真实与合成 | 分布缺口和错误率差异 |
| 补样 | 优先审核未覆盖录像和混淆样本 | 新增唯一ID与审核记录 |
| 实验 | 仅调整暗场合成比例，固定其他条件 | 单因素配对消融报告 |
| 选择 | 分析置信度，约束错误率和保留率 | 阈值与风险—覆盖率曲线 |
| 验收 | 同时检查质量、延迟、显存、拒识率 | 多目标门禁与回归清单 |
| 扩量 | 用保留候选继续扩大真实开发覆盖 | 下一轮合同与全池进度 |

这是工作流示例，不是本项目已经实现的游戏精度提升案例。

## 验证与工程约束

- **可重现**：报告记录输入/工具SHA-256；任务manifest另存checkpoint、标签、数据版本、环境及原始日志。
- **防泄漏**：按录像/背景源隔离；选样、消融、阈值优化不使用冻结test。
- **多维验收**：明确p50/p95、预热、GPU同步、batch与计时范围；拒绝缺失指标。
- **谨慎解释**：单seed不证明显著性，连续帧不等于独立样本，模型银标一致率不等于人工真值准确率。
- **隐私**：凭证、主机配置、视频、标签、权重和任务产物不纳入Git。

测试覆盖漏帧、重复ID、扩量不足、旧权重、test泄漏、多因素混杂、拒识约束、缺失指标及分组退化。CI状态以页首实际工作流徽章为准。

## 继续阅读

| 文档 | 内容 |
|---|---|
| [Agent入口](SKILL.md) | 如何调用与恢复任务 |
| [需求到算法问题](workflows/requirement-to-algorithm.md) | 将业务描述转成输入、输出与评价合同 |
| [项目介绍素材](docs/launch-kit.md) | 可复用的简介与发布草稿 |
| [全池处理协议](workflows/full-pool.md) | 分母、扩量、完成条件 |
| [通用优化循环](workflows/optimization.md) | 六项能力如何组合 |
| [优化数据合同](contracts/optimization.md) | 字段、退出码、统计口径 |
| [阶段执行手册](workflows/phases.md) | 从受理到交付的P0–P9 |
| [质量门禁](evidence/gates.md) | 任务指标与独立验收 |

---

<div align="center">
<sub>Your problem. A structured path to a verified algorithmic solution.</sub>
</div>

### 复现首页图表

首页素材生成需要可选依赖`Pillow`与`matplotlib`，不属于核心运行依赖。

```bash
python -m pip install Pillow matplotlib
python scripts/render_showcase.py --font /path/to/chinese-font.ttf
```

Windows可使用系统已有的中文字体文件。脚本会执行构造样本分析，再更新assets中的图表、动图及原始报告；不会训练模型或读取用户数据。


## 有约束的研究迭代

借鉴 autoresearch、Google Research RRSI 与 AI Scientist：冻结评估合同、固定实验预算、逐步减少独立改动、记录全部候选，检查重复实验噪声、分组退化及成本。新增 `research_gate.py` 输出 keep/discard；外部执行器负责训练、超时和恢复。

[研究依据](docs/research-foundations.md) · [执行流程](workflows/research.md) · [输入合同](contracts/research.md) · [公开推广计划](docs/public-launch-plan.md)

```bash
python scripts/demo_research.py --output-dir work/research-demo
# 执行打印出的命令；这是构造样本，不是真实模型成绩。
```

研究候选被保留不等于项目验收完成；全量覆盖、逐轮扩量翻倍、冻结盲测与部署门禁仍必须满足。
