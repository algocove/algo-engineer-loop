# 模板：plan.md / harness_state.json / 交付报告

## 1. 任务目录结构

```
<work_root>/<task_id>/
  plan.md                  # 人读计划（本文件模板 1）
  harness_state.json       # 机器状态（模板 2），用 scripts/harness_state.py 维护
  data/
    pool.csv               # 实机总池
    _splits/<tag>/{train,val,test}.txt
    _quarantine/<reason>/
  runs/
    R00/ R01/ ...          # manifest.json / weights / errors_*/ / gate.json
  deliver/
    report.md              # 交付报告（模板 3）
    model.onnx, sha256.txt
  logs/
```

## 2. plan.md 模板

```markdown
# <任务名> 计划

## 目标（可验收）
- 输入：<整帧 / ROI 尺寸>
- 输出：<框 / 读数 / 类别 / 字段>
- 验收口径：<指标与阈值，引用 evidence/gates.md 哪一节>
- 未覆盖范围（初始已知）：<...>

## 素材
| 来源 | 路径 | 时长/张数 | 游戏版本 | 用途 |
|---|---|---|---|---|
| 实机录像 A | <path> | 12min | v1.2.3 | 训练+验证 |
| 隔离片段 B | <path> | 3min | v1.2.3 | 盲测 |

## ROI（参考分辨率 <WxH>）
| ROI | x,y,w,h | 语义 | 正样本定义 | 负样本定义 |
|---|---|---|---|---|

## 数据
- 分组键：<录像 ID / 背景来源>
- 划分：train/val/test = <比例>，test 冻结
- 合成补量：<是否需要，来源隔离方式>
- 标注：<人工 / 模型预标 + 复核>

## 训练
- 路由：<detection | ocr | healthbar>
- 模型档位：<小模型 → 升级条件>
- 输入尺寸：<WxH>（8/32 对齐规则）
- 算力：<服务器 + 卡号 + batch/精度>
- 预算与停止条件：<轮数 / 时间 / 卡时>

## 门禁
- 阈值：<见 evidence/gates.md 对应小节>
- 每轮必产出：manifest.json / errors_* / gate.json

## 交付
- 授权范围：<训练 / 导出 / 部署 / 提交 / 推送；分别记录用户授权>
- 不适用阶段：<阶段与原因；不伪造 done>
- 分支：feature/<game_or_module>-<task>-<yyyymmdd>
- 产物：权重 + ONNX/FP16 + 单测 + 报告

## 待确认项（阻塞）
- [ ] <标注语义 / 不可回退操作 / 验收口径>

## 可逆假设（先做，后面可改）
- <假设内容 + 影响范围 + 验证方式>

## 风险
- <数据不足 / 磁盘空间 / 卡被占用 / 真机不可用>
```

## 3. harness_state.json 结构

```json
{
  "task_id": "game_icons_demo",
  "requirement": "<需求原文摘要>",
  "task_type": "detection",
  "created_at": "2026-11-24T15:00:00+08:00",
  "updated_at": "2026-11-24T18:20:00+08:00",
  "phase": "P3",
  "phase_status": "running",
  "round": "R02",
  "branch": "feature/pbz-boat-icons-20261124",
  "work_root": "<绝对路径>",
  "phases": {
    "P0": {"status": "done", "evidence": ["plan.md"], "finished_at": "..."},
    "P1": {"status": "done", "evidence": ["data/pool.csv:sha256=...", "logs/decode.txt"], "finished_at": "..."},
    "P2": {"status": "done", "evidence": ["runs/R00/audit/summary.json", "data/_splits/R00/test.txt"]},
    "P3": {"status": "running", "evidence": ["runs/R01/gate.json:passed=true"], "rounds": ["R00", "R01", "R02"]},
    "P4": {"status": "pending", "evidence": []},
    "P5": {"status": "pending", "evidence": []},
    "P6": {"status": "pending", "evidence": []},
    "P7": {"status": "pending", "evidence": []},
    "P8": {"status": "pending", "evidence": []},
    "P9": {"status": "pending", "evidence": []}
  },
  "compute": {"server": "training-host", "gpus": [0, 1], "job": "nohup train ...", "log": "logs/R02.log"},
  "blockers": [],
  "next_action": "R02 训练跑满 30 epoch 后跑 mine_errors + round_gate",
  "history": [
    {"at": "...", "phase": "P2", "status": "done", "note": "审计 ERROR=0，test 已冻结"}
  ]
}
```

字段规则：

- `phase` 只能按 P0→P9 前进；回退（例如 P4 不达标回 P3）必须写 `history` 说明原因。
- `P2`、`P4`、`P7`、`P8` 标记 done 时 **`evidence` 不能为空**（脚本会拒绝）。
- `blockers` 非空时 `phase_status` 必须为 `blocked`，并写清"现状证据 / 已排除原因 / 可选方案代价"。
- `next_action` 必须是一句可执行的话，不能写"继续优化"。

## 4. 交付报告模板（deliver/report.md）

```markdown
# <任务名> 交付报告

## 1. 需求与验收口径
<需求原文要点；最终采用的指标与阈值>

## 2. 数据
<素材来源与时长、样本量、划分与冻结方式、合成占比、标注方式与复核量>

## 3. 方法
<路由到的迭代 skill、模型档位与参数、输入尺寸、训练配置、轮次>

## 4. 结果（分来源报告）
| 数据集 | 指标 | 数值 | 阈值 | 是否通过 |
|---|---|---|---|---|
| 冻结 test（实机） | ... | ... | ... | ✅/❌ |
| 合成验证 | ... | ... | ... | ... |
| 纯负样本 | 误报/图 | ... | 0.01 | ... |

## 5. 产物与哈希
| 产物 | 路径 | SHA-256 |
|---|---|---|

## 6. 部署与验证
<models.json 变更、单测、Release 构建、真机验证结果与失败样本>

## 7. 未验收项与限制
<没素材覆盖的游戏/状态/分辨率；没跑的真机场景；已知不一致>

## 8. 复现命令
<从素材到指标的完整命令序列>

## 9. 后续建议
<下一步最值得做的事，按收益排序>
```

分支示例遵循实际项目约定替换。报告中对范围外阶段标注不适用，模板不构成推送授权。
