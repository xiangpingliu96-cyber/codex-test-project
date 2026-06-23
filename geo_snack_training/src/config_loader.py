"""配置读取工具。"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = ROOT / "geo_snack_training" / "config" / "settings.json"


def load_config(path: str | Path | None = None) -> Dict[str, Any]:
    """读取JSON配置文件，并返回字典。"""
    config_path = Path(path) if path else DEFAULT_CONFIG
    with config_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def ensure_dir(path: str | Path) -> Path:
    """创建目录并返回Path对象。"""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p