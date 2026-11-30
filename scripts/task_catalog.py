"""Task definitions, not bundled model trainers. Print a profile or list all types."""
import argparse
import json

# name, input, output, metric candidates, split constraint, minimum baseline
DEFINITIONS = {
 'detection': ('目标检测', '图像/视频', '框与类别', ['mAP','per_class_recall','fp_per_image'], '按录像/背景源隔离', '复用现有检测器，先确认ROI与类别'),
 'ocr': ('文字识别', '文字图像/视频ROI', '文本、置信度、空白', ['exact_match','CER','blank_fp'], '按录像/字体素材来源隔离', '对照原图确认整串真值和空白'),
 'healthbar': ('血条定位回归', '图像/视频', '框、存在性、百分比', ['MAE','max_error','detection_recall'], '按录像和UI版本隔离', '固定缺失状态与百分比定义'),
 'classification': ('分类与多标签', '图像/表格/特征', '类别集合与概率', ['macro_F1','per_class_recall','rejection_rate'], '按主体/来源隔离，处理多标签共现', '多数类/简单特征分类器与现有模型对比'),
 'segmentation': ('语义与实例分割', '图像/视频', '像素掩码、实例ID', ['mIoU','Dice','boundary_F1'], '按场景/主体隔离', '验证掩码类别、空目标、边缘标注'),
 'tracking': ('多目标跟踪', '连续视频与时间戳', '轨迹ID、框、生命周期', ['HOTA','IDF1','ID_switches'], '完整序列隔离，不打散邻帧', '现有检测器加简单关联，检查遮挡与重入'),
 'pose': ('关键点与姿态', '图像/视频', '关键点、可见性、角度', ['PCK','OKS_AP','angle_error'], '按主体/序列隔离', '先固定骨架、坐标与不可见点规则'),
 'retrieval': ('检索与匹配', '查询与候选库', '排序、相似度、拒识', ['Recall_at_K','mAP','unknown_fp'], '查询/图库按身份及近重复隔离', '固定图库版本，建立简单特征检索基线'),
 'anomaly': ('异常检测', '图像/时序/特征', '异常分数、位置', ['AUPRC','recall_at_fixed_FPR','fp_per_hour'], '按设备/时段隔离，训练是否仅正常需声明', '正常分布统计与简单阈值基线'),
 'forecasting': ('时序预测', '带时间戳历史序列', '未来值/区间', ['MAE','RMSE','interval_coverage'], '时间前向划分；窗口重叠处留预测跨度隔离带', '持久值/季节性朴素基线，禁止未来特征'),
 'temporal_event': ('时序事件识别', '视频/传感器序列', '事件起止与状态', ['event_F1','false_events_per_hour','detection_delay'], '按完整会话隔离；固定事件容差', '逐帧结果加明确状态机，与无平滑结果比较'),
 'audio_event': ('音频事件识别', '音频及采样率', '事件、类别、区间', ['event_F1','false_events_per_hour','latency'], '按录音会话/说话者隔离', '校准时间轴、响度、背景噪声与无事件样本'),
 'asr': ('语音转写', '语音与语言信息', '转写与时间戳', ['WER','CER','real_time_factor'], '按说话者/会话隔离', '复用转写器，冻结文本正规化规则'),
 'nlp': ('文本分类与信息抽取', '文本/文档', '类别、实体、结构化字段', ['macro_F1','entity_F1','exact_match'], '按文档来源/模板/实体隔离', '规则/现有模型基线，明确实体边界'),
 'rag': ('检索增强问答', '查询与版本化知识库', '答案、引用、拒答', ['retrieval_recall','citation_precision','grounded_correctness'], '按文档族和问题族隔离，固定知识版本', '分开评测检索和生成，不以同一个生成器自判真值'),
 'recommendation': ('推荐与排序', '用户、物品与交互', 'Top-K排序', ['NDCG_at_K','Recall_at_K','catalog_coverage'], '按时间划分；固定候选与负采样，排除未来交互', '热门/简单匹配基线，区分离线与在线指标'),
 'regression': ('通用数值回归', '表格/特征/信号', '数值与不确定性', ['MAE','RMSE','worst_group_error'], '按主体/时间隔离，排除目标衍生特征', '常数/线性基线，固定缺失值和量纲'),
 'multimodal': ('多模态融合', '图像、音频、文本、遥测', '联合预测或事件', ['task_quality','missing_modality_quality','latency'], '同源跨模态数据成组；检查时间同步', '先测每种单模态，再融合和模态缺失消融'),
 'compression': ('压缩与推理优化', '已有模型和验证池', '压缩/量化/部署模型', ['quality_delta','latency_p95_ms','model_mb','vram_mb'], '校准集与验收集隔离，硬件和计时口径固定', '原模型实测基线，再单独测试量化/剪枝/蒸馏'),
 'synthesis': ('数据合成', '资源与场景配方', '样本与标签', ['validator_errors','domain_gap'], '按背景源/模板隔离', '固定随机种子和标签生成校验'),
 'deploy': ('模型部署', '权重与运行时合同', '部署产物与报告', ['parity_error','latency_p95_ms'], '使用固定回归输入，核实实际加载路径', '检查源权重、预处理、导出与部署解码一致性'),
}
LEGACY_FRAME_TASKS = {'detection','ocr','healthbar'}
NON_TRAINING_TASKS = {'synthesis','deploy'}


def profile(name):
    title,inputs,outputs,metrics,split,baseline=DEFINITIONS[name]
    return {'task_type':name,'title':title,'input':inputs,'output':outputs,
            'metric_candidates':metrics,'split_rule':split,'baseline':baseline,
            'coverage_mode':'frame_roi' if name in LEGACY_FRAME_TASKS else ('not_applicable' if name in NON_TRAINING_TASKS else 'sample_manifest'),
            'implementation':'external_skill_route' if name in LEGACY_FRAME_TASKS|NON_TRAINING_TASKS else 'contract_and_gate_only',
            'trainer_bundled':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--type', choices=sorted(DEFINITIONS))
    a=p.parse_args()
    print(json.dumps(profile(a.type) if a.type else [profile(k) for k in DEFINITIONS],ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()

