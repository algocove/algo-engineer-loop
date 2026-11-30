# 工具接口与职责

| 工具 | 输入 | 输出 | 副作用 |
|---|---|---|---|
| `../scripts/harness_state.py` | init/set/show/next/check 与任务目录 | harness_state.json、状态查询 | init/set 写本地状态 |
| `../scripts/pick_gpu.py` | --hosts、--credentials、--min-free、--top、--json | 主机/GPU 状态与空闲候选 | 经配置连接服务器查询；不是 GPU 锁或预留 |
| 训练/合成子 Skill | 已确认任务合同、样本清单、预算 | 运行日志、权重、评估文件 | 消耗算力并写任务产物 |
| 部署子 Skill | 验收通过的模型与部署合同 | 代码、资源、构建与实机记录 | 写目标项目；上线和推送依授权 |

保留原CLI、hosts.json和状态格式；harness_state新增全量覆盖前置校验。查看参数先用 --help；远程选卡查询成功不代表已启动训练。训练启动前再次核实卡是否空闲。
状态脚本检查证据字段不等于验证指标真实性；外部工具版本与返回值必须核实。只承诺已经测试的行为。

coverage_gate.py：读取任务coverage_contract.json；--partial验证轮次增长，默认检查开发池全部覆盖，--final检查最终全池覆盖。只读证据，不启动训练或改标签。
