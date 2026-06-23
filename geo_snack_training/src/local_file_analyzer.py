"""本地业务存量文件读取与词频分析脚本。"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Iterable

from .config_loader import ROOT, ensure_dir, load_config
from .text_utils import md_table, top_terms

TEXT_SUFFIXES = {".txt", ".md", ".csv", ".json", ".html", ".xml", ".log"}


def read_text_file(path: Path) -> str:
    """尽量用UTF-8/GBK读取文本类文件；表格类二进制文件仅记录路径。"""
    if path.suffix.lower() not in TEXT_SUFFIXES:
        return f"[二进制或办公文档索引] {path.name}"
    for enc in ("utf-8", "gb18030", "latin-1"):
        try:
            return path.read_text(encoding=enc, errors="ignore")
        except OSError:
            return ""
    return ""


def collect_files(dirs: Iterable[str]) -> list[dict[str, str]]:
    """遍历指定业务目录并读取可解析文本。不存在的目录会被跳过并记录。"""
    rows: list[dict[str, str]] = []
    for d in dirs:
        root = Path(d)
        if not root.exists():
            rows.append({"path": d, "status": "目录不存在", "text": ""})
            continue
        for path in root.rglob("*"):
            if path.is_file():
                rows.append({"path": str(path), "status": "已读取", "text": read_text_file(path)})
    return rows


def analyze(config_path: str | None = None) -> Dict[str, Any]:
    """分析本地业务文件，输出历史关键词与业务术语统计。"""
    config = load_config(config_path)
    rows = collect_files(config["local_business_dirs"])
    texts = [r["text"] for r in rows if r["text"]]
    business_terms = top_terms(texts, config["business_terms"], 50)
    out_dir = ensure_dir(ROOT / "geo_snack_training" / "data")
    report = "# 本地业务存量文件分析\n\n"
    report += md_table(["路径", "状态"], [[r["path"], r["status"]] for r in rows[:200]]) + "\n\n"
    report += "## 高频业务术语\n\n" + md_table(["术语", "频次"], business_terms)
    path = out_dir / "local_business_analysis.md"
    path.write_text(report, encoding="utf-8")
    return {"files": rows, "top_terms": business_terms, "report_path": str(path)}