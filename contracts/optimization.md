# 通用优化数据合同

六个命令统一使用 `python scripts/optimization.py <command> --input request.json --output report.json`。
核心工具仅依赖Python标准库。退出码：0=分析成功/门禁通过，1=输入或运行错误，2=门禁未通过。select/ablate/domain-gap成功不代表模型通过验收。

所有报告含输入文件SHA-256、工具SHA-256和命令。报告不能代替原始评估日志、checkpoint哈希、数据版本、标签来源、硬件与推理配置；这些由任务manifest记录。运行`python scripts/demo_optimization.py`在work/optimization-demo生成完整请求示例，全是程序构造的示意数据，不是游戏实测指标。

## 公共样本

`records`是对象数组。每行要求唯一字符串`id`、录像/背景源`group`、`split`（train/val/test/monitor）。需要监督结果的命令必须提供布尔`correct`，从独立复核GT按任务口径计算，不能以模型自身输出当真值。

检测必须先固定IoU、类别匹配、置信度和NMS；OCR固定整串/字符口径；回归固定容许误差。一个record的正确性可以是整帧槽正确、整串正确或预定义事件正确，不能在同份报告混用。该工具不计算mAP、检测框匹配或回归误差。

## select：主动选样

输入：`records`每行增加confidence∈[0,1]、可选disagreement∈[0,1]；`budget`为正整数；`already_selected`为已覆盖ID列表。
输出：按group轮询选取的ID及优先分数、预算满足情况和排除的test数。组内排序 `(1-confidence+disagreement)/2`，同分按ID。
这是可复现的分组均衡启发式，不是embedding聚类。数据少于预算不补重复样本；预算未满足必须检查是否已经到达全池末轮。

## ablate：受控实验比较

输入：baseline/candidate各包含dataset_sha256、evaluation_sha256、environment、seed、split=val、嵌套config、metrics数值字典；factor为唯一变化配置的点路径，如`augmentation.blur`。
输出：相同指标的candidate-baseline差值。数据/环境/seed不同或多因素同时变更均拒绝。
environment应包含设备、运行时、精度、batch与测量边界等可比较条件。按多个预注册seed重复配对比较；单次变化不能宣称统计显著或泛化提升。训练执行和搜索调度仍由外部训练适配器负责。

## domain-gap：真实与合成差异

输入：records为val，每行domain=real/synthetic、slice（如dark+small+occluded）、correct；min_slice_count默认20。
输出：分桶占比总变差距离、各桶错误率与差值、数量不足标记和补样建议。缺失域或桶不当成零误差。
slice必须预先固定，实际图像特征提取由数据工具完成。本工具不计算视觉特征分布距离，不自动生成图片或调整合成权重。

## calibrate：置信度诊断与拒识阈值

输入：val记录含confidence/correct；max_error_rate∈[0,1]、min_accepted正整数、min_coverage∈[0,1]，bins默认10。
输出：ECE、正确性Brier分数、可靠性分桶、风险—覆盖率曲线和通过约束的最大覆盖阈值；没有可行阈值时passed=false。
错误率约束使用Wilson 95%上界，因此少数零错样本不能证明零风险。连续视频帧相关，Wilson独立样本假设不成立时必须按录像分组额外确认；此数值不可宣称真实部署风险保证。阈值搜索发生在val，需独立确认集评估选择偏差。当前实现没有温度缩放/保序拟合，命令名称不表示已经把概率校准好。不得靠大量拒识提高表面准确率。

## gate：多目标验收

输入：metrics数值字典；rules为指标到`{direction: min|max, limit: 数值}`的映射。min代表最低要求，max代表最高限制，包含边界。所有规则必须同时满足，缺指标失败；NaN/Infinity拒绝。
例如f1、recall、negative_fp_per_image、latency_p95_ms、vram_mb、model_mb、rejection_rate。单位和边界要在任务合同注明；需要严格小于的业务阈值须单独由任务门禁验证，本通用比较器仅支持包含边界。

把真实gate输入保存到任务目录`optimization_gate.json`。harness_state.py对检测/OCR/回归任务在P4及后续done时同时重算覆盖与多目标门禁，缺此文件失败。既有任务须补真实评估指标，不复制demo数值。脚本只检查数值约束，原始评估证据仍需审查。

## regression：新录像回归

输入：baseline/candidate两份相同ID、group、split、label_sha256的带correct记录；split只能val/monitor；max_accuracy_drop为[0,1]比例，min_group_count默认20。
输出：逐group准确率降幅、新失败ID、改善ID、样本不足状态。任一group退化或样本不足则passed=false、needs_review=true。
用于对同一新录像评估两个模型；不把旧视频整体准确率与新视频整体准确率硬比较。未标注数据漂移只能通过分布/置信度等触发审核，不能在没有GT时宣称精度下降。工具不常驻监控、不自动启动训练。
