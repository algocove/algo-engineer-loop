# algo-engineer-loop

游戏算法工程师的可复用 Skill 与执行门禁：需求 → 全量素材建池 → 数据审计 → 训练清洗迭代 → 独立验收 → 导出与部署。

核心目标是避免“仅测几百帧，便声称处理全部视频”。这是编排与证据校验项目，不是已经集成所有检测/OCR模型的训练框架，也不保证零误识别。

## 结构

- `SKILL.md`：Agent入口和任务编排
- `contracts/`：任务合同与模板
- `workflows/`：P0–P9、路由和全池处理协议
- `adapters/`：算力与工具适配
- `evidence/`：质量门禁与证据规则
- `scripts/`：状态管理、全池覆盖检查、可选GPU查询
- `tests/`：独立临时数据测试，不使用真实数据

## 快速使用

Python 3.12+，核心功能无第三方依赖。命令在仓库根目录运行。

```sh
python -m unittest discover -s tests -v
python scripts/harness_state.py init --task-dir work/demo --task-id demo --requirement "清洗全部真实视频帧" --task-type detection
python scripts/harness_state.py show --task-dir work/demo
```

将整个仓库复制或克隆到你的Agent支持的skills/algo-engineer-loop目录，或直接让Agent读取本仓库SKILL.md。按任务另行配置路由文档引用的专业子Skill；本仓库不自动下载或安装这些依赖。

## 全池覆盖协议

按[full-pool.md](workflows/full-pool.md)生成实际视频解码清册、完整帧×ROI清单和逐ID预测审核记录，再创建任务目录中的coverage_contract.json。不能用测试夹具代替真实证据。

```sh
python scripts/coverage_gate.py --task-dir work/demo --partial
python scripts/coverage_gate.py --task-dir work/demo
python scripts/coverage_gate.py --task-dir work/demo --final
```

第一条检查已完成扩量轮；第二条要求开发池全部覆盖；第三条要求最终同一权重对全池推理与复核。初始化后直接执行这些命令因缺合同失败是预期行为。

累计唯一真实开发ID至少500→1000→2000→…→全量（初始数量可在合同定义）。重复采样、合成数据和增强副本不算新增。train/val/test按录像隔离，test不参与扩量调参；最终全池审计和独立测试指标分别报告。

## 云端环境

本仓库提供 `.devcontainer/` 配置，可在GitHub仓库 **Code → Codespaces → Create codespace on main** 启动。容器启动后自动运行核心测试。Codespaces可能占用账号配额，配置文件存在不代表已启动云机器。

GitHub Actions在push/PR时运行相同测试。若使用Codex Cloud，将该私有仓库授权给GitHub连接并选作环境仓库；启动命令为 `python -m unittest discover -s tests -v`。当前开发容器不带CUDA/GPU训练环境。

## 可选远程GPU查询

安装requirements-optional.txt，创建未纳入Git的hosts.json（数组，每项含ip和可选label），并用外部凭证文件配置JumpServer。仅在需要时运行pick_gpu.py。此仓库没有作者的内网地址、真实主机或登录凭证。

## 能力边界

门禁验证ID集合、增长、文件存在和SHA-256一致性；不能验证每个人工标签的真实性，也不能阻止直接手改JSON。需要真实解码日志和可追溯逐图复核证据。覆盖门禁不代替精度、误报率或部署测试。
