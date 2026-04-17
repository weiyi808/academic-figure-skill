#!/usr/bin/env python3
"""实验入口：校验配置、输出与 experiment_plan 一致的协议摘要。

支持 Idea 2（异方差场景图匹配）字段；真实 KITTI / nuScenes 数据管线与 SLAM
后端需在此仓库外或后续迭代中接入。"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("需要: pip install PyYAML", file=sys.stderr)
    sys.exit(1)


def load_config(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main() -> None:
    parser = argparse.ArgumentParser(description="SLAM 实验协议校验与摘要")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path(__file__).resolve().parent / "config.yaml",
        help="配置文件路径（默认同目录 config.yaml）",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="不访问数据集，仅打印摘要",
    )
    args = parser.parse_args()

    if not args.config.is_file():
        print(
            f"缺少配置文件: {args.config}\n请复制 config.example.yaml 为 config.yaml 并填写路径。",
            file=sys.stderr,
        )
        sys.exit(1)

    cfg = load_config(args.config)
    summary = {
        "experiment_name": cfg.get("experiment_name"),
        "method": cfg.get("method"),
        "sensors": cfg.get("sensors"),
        "datasets_configured": list((cfg.get("datasets") or {}).keys()),
        "baselines": cfg.get("baselines") or cfg.get("baseline"),
        "training": {
            k: v
            for k, v in (cfg.get("training") or {}).items()
            if k in ("seed", "hidden_dim", "gnn_layers", "sigma_floor")
        },
        "evaluation": cfg.get("evaluation"),
        "dry_run": args.dry_run,
        "note": "Idea2 异方差边匹配协议；主实验集为 LiDAR+相机（KITTI / nuScenes）；不含 TUM RGB-D 作为主集。",
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if args.dry_run:
        print("OK: dry-run 完成，未加载数据。")


if __name__ == "__main__":
    main()
