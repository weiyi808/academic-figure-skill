# SLAM 实验（LiDAR + 相机）

本目录与 `.pipeline/docs/experiment_plan.md` 对齐：**当前主线为 Idea 2（异方差场景图匹配）**；传感器为 **LiDAR 与图像联合**，主数据集为 KITTI / nuScenes（见方案），不包含 TUM RGB-D 作为主实验集。`config.example.yaml` 含 `method`、`baselines`（B1–B4）与 G2 相关评估字段。

## 前置

- Python 3.12+
- 按 `config.example.yaml` 准备数据根路径与序列列表
- 实际 ATE / 闭环指标需在接入真实前端与真值轨迹后写入 `experiment_ledger.md`

## 运行

```bash
cd experiments
pip install -r requirements.txt   # 若存在
python run_experiment.py --config config.yaml --dry-run
```

`--dry-run` 仅校验配置并输出协议摘要，不读取大型数据集。

## 目录约定

| 路径 | 说明 |
|------|------|
| `config.yaml` | 本地配置（勿提交密钥；从 `config.example.yaml` 复制） |
| `run_experiment.py` | 统一入口，后续可接入真实数据管线与评估 |

将每次正式运行结果追加到 `.pipeline/memory/experiment_ledger.md`。
