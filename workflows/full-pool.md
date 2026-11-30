# 从零清洗到全部真实视频帧

适用于 detection/ocr/healthbar 的素材清洗训练任务。纯部署不要求重新建池。此协议优先于“子集100%即可放行”的解释；既有任务缺清册必须补审计，不能沿用旧 done 自称全量。

## 不可混淆的四个数

- 原始帧槽总池：所有指定视频实际解码帧数 × 每帧指定 ROI。逐帧编号从0开始，ID=`source_id:frame_index:roi`。不能用 FPS×时长估计，不能用已裁图数量反推总量。输入目录中所有视频必须登记，包括解码失败的源；失败阻塞完成。
- 逐轮开发清洗池：train + val，按录像划分并冻结；独立 test 不参与扩量、调参或训练。
- 训练池：仅当前已确认且允许训练的 train ID。仅合成训练任务仍要扩大真实开发清洗/验证覆盖，但不能把真实帧塞进训练集。
- 最终全池推理复核：最终选定同一个 checkpoint 处理总池全部 ID；这是全量覆盖审计，不能称作独立测试精度。独立 test 指标单列。

## 扩量规则与停止条件

P0固定 seed_count、总源列表和预算。第0轮至少 seed_count 个唯一真实开发ID；此后每个扩量轮累计目标 `min(开发总量, 上一扩量轮唯一ID数 * 2)`。例如500→1000→2000→4000→8000→剩余全量。增广副本、重复采样次数、合成图片和重复跑同一批都不算新增真实ID。

每轮覆盖以前全部ID并新增剩余ID，优先覆盖尚未覆盖的录像/状态/时间段。全部累计ID由当轮 checkpoint 重新推理并复核。未过质量门禁可在相同数据上修复重训，记为 retry，不冒充新扩量轮；预算不足报告未完成，不降低最终分母。

错例队列清空、连续三次小子集正确或跑满300epoch，都不能替代开发池100%覆盖。最终候选冻结后，才开启test推理审核；若根据test错误继续优化，该test已污染，必须另补独立盲测。

未裁、推理失败、未复核、unknown、自动quarantine均算未完成。自动银标及模型预测自证不算confirmed。复核须留逐ID标签、reviewer与可追溯证据，可为人工或符合子Skill规范的Agent视觉审核；发现模型错误仍如实保留预测，覆盖通过不等于质量通过。

重复帧可以复用解码/推理缓存，但仍保留原ID及映射和处置。调整ROI、删除损坏视频或改变范围须明确记录用户授权并重建合同版本，不能悄悄缩减分母。

## 可执行证据格式

任务目录放 `coverage_contract.json`，路径相对任务目录（同机绝对路径亦可）；服务器上生成的证据应在服务器运行检查。JSONL均为一行一个对象，不是汇总数字。

```json
{
  "inventory": "data/sources.jsonl", "inventory_sha256": "实际SHA256",
  "pool": "data/full_pool.jsonl", "pool_sha256": "实际SHA256",
  "seed_count": 500,
  "rounds": [
    {"checkpoint": "runs/R00/best.pt", "records": "runs/R00/reviewed_predictions.jsonl"}
  ],
  "final": {"checkpoint": "deliver/best.pt", "records": "deliver/full_pool_predictions.jsonl"}
}
```

sources.jsonl 每视频：`source_id, source_path, frames, rois, split, decode_evidence, decode_sha256`；split为train/val/test，rois为非空名称列表。解码证据应为实际逐帧解码日志（含源视频哈希和成功/失败帧），不是自行编写一个数量说明。

full_pool.jsonl 每帧槽：`id, split, crop`。完整列举源清册的笛卡尔积，未裁阶段crop可指向待生成文件，完成门禁要求文件存在。

reviewed_predictions.jsonl 每ID：`id, checkpoint_sha256, prediction, label, review, reviewer, review_evidence`。prediction/label用任务原生结构；review仅接受confirmed/corrected/confirmed_negative。review_evidence指向原始审核记录；禁止给全部样本虚填同一个“已审核”文件。空白必须有明确负样本标签。

```powershell
# 每个扩量轮结束；仅检查已完成轮的增长与证据，不表示全量完成
python scripts/coverage_gate.py --task-dir <task_dir> --partial
# P3完成前，要求开发池全部覆盖
python scripts/coverage_gate.py --task-dir <task_dir>
# P4放行和P9完成前，要求最终同一权重覆盖并复核全部帧槽
python scripts/coverage_gate.py --task-dir <task_dir> --final
```

脚本路径相对Skill根目录。harness_state.py在标记P3完成、进入P4及后续完成节点时调用此检查；缺合同默认失败。绕开状态脚本写JSON仍属于违规，工具不能阻止任意手写文件。

每次进度必须报告：源视频数、原始帧数、ROI槽总数、已裁/已推理/已复核数、未知/隔离/失败数、当轮累计唯一ID、上轮累计和本轮目标、训练/验证/盲测分别的分母、下一批ID清单路径。不得只报“准确率100%”。

检查器核对ID集合、翻倍、文件存在与哈希，不能单靠这些证明录像解码日志和人工标签真实；须抽查原视频、邻帧和审核证据。标签质量、精度、误报率仍由原有质量门禁独立检查。
