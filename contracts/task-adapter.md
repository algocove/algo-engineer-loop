# 新任务接入合同

新增任务支持需求定义、状态管理、通用分析及样本级全量门禁，不代表内置训练器。注册表由scripts/task_catalog.py维护；用`python scripts/task_catalog.py --type forecasting`查看具体要求。

## 执行器前置检查

除原有detection/ocr/healthbar专业路线及synthesis/deploy外，任务在P3 running以及后续验收时必须提供任务目录下的adapter_contract.json：

```json
{
  "task_type": "forecasting",
  "runner": {"path": "adapters/train.py", "sha256": "实际文件SHA256"},
  "evaluator": {"path": "adapters/evaluate.py", "sha256": "实际文件SHA256"},
  "command": ["python", "adapters/train.py", "--config", "config.json"],
  "metric_definitions": {"MAE": "预测跨度内全部有效目标的绝对误差均值，单位同目标"},
  "split_audit": "audit/temporal_split.json"
}
```

路径相对任务目录，也可以是同机绝对路径。runner可以是训练、规则执行、检索索引或压缩入口，不强制所有问题都训练模型。命令仅记录，不由状态脚本执行。检查实际文件及哈希，审计文件存在；不能仅填占位字符串宣称已实现。检查器不能证明代码或审计结论正确，仍需真实运行与审查。

## 各模态的全量分母

- 图像：图像ID；视频检测/跟踪：帧槽或完整轨迹评估单元，不能用抽帧替代全部指定帧。
- 文本/NLP：文档、句子或实体标注单元；同文档不得跨集合。
- 检索/RAG：版本化查询ID及图库/知识库版本，包含无答案查询。
- 音频：录音ID加片段边界，包含无事件/静音；按完整录音或说话者隔离。
- 时序：实体、时间窗、预测跨度；禁止重叠泄漏、全数据拟合正规化和使用未来特征。
- 推荐：查询/用户时间点与固定候选集；不能把随机未点击样本直接当曝光负样本。
- 多模态：共享事件ID、各模态时间戳和缺失掩码，按同源事件划分。

在P0固定单元定义，不得为了缩减分母把一个长视频随意压成一个“已完成样本”。视频仍优先复用原frame×ROI协议；新任务选择样本协议时须保留可追溯的原始单位映射。

## 通用样本清册

新任务在P3 done要求sample_coverage_contract.json：

```json
{
  "manifest": "data/all_units.jsonl", "manifest_sha256": "实际SHA256",
  "seed_count": 500,
  "rounds": [{"checkpoint": "runs/R00/model_or_artifact.bin", "records": "runs/R00/reviewed.jsonl"}],
  "final": {"checkpoint": "deliver/model_or_artifact.bin", "records": "deliver/reviewed.jsonl"}
}
```

all_units.jsonl每行含id、group、split(train/val/test)、source（真实存在的输入文件）。每轮records沿用全池协议的id、prediction、label、review、reviewer、review_evidence、checkpoint_sha256。
模型无权重时checkpoint指实际版本化规则/索引配置包，不能使用空占位文件；数据与构建依赖在任务manifest另存哈希。

按唯一开发ID累计翻倍至全部，final必须覆盖清册所有ID。group不得跨split；时序任务group可为有隔离带的时间块，必须另附时间泄漏审计，通用检查不自动证明时间因果安全。

P4及后续done仍要求optimization_gate.json，所有已定义约束同时通过。原检测/OCR/血条的coverage_contract.json协议保持不变。synthesis/deploy使用原专门流程，不能借这些类型绕过实际训练任务门禁。

## 指标不是通用correct的一次转换

任务评估器负责mAP、IoU、HOTA、WER、NDCG、序列误差等专门统计；optimization.py的correct只是预定义样本成功判据。不能用样本准确率替代分割、跟踪、排序等真实业务指标。注册表中的指标是候选项，具体阈值由任务定义，禁止凭空设定统一90%。

