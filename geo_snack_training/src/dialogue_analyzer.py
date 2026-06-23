"""AI对话记录结构化归档与来源统计脚本。"""
from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable

from .config_loader import ROOT, ensure_dir, load_config
from .local_file_analyzer import read_text_file
from .text_utils import extract_urls, md_table, top_terms

SCENES = {
    "GEO优化": ["GEO", "关键词", "搜索", "复盘", "内容"],
    "代码开发": ["代码", "Python", "脚本", "仓库", "Git"],
    "客户咨询": ["客户", "报价", "方案", "咨询", "商家"],
    "合规风控": ["合规", "风险", "广告法", "隐私", "授权"],
    "运营复盘": ["运营", "数据", "转化", "获客", "复盘"],
}


def detect_scene(text: str) -> str:
    """根据关键词识别对话业务场景。"""
    scores = {scene: sum(text.count(k) for k in keys) for scene, keys in SCENES.items()}
    return max(scores, key=scores.get) if max(scores.values()) > 0 else "未分类"


def collect_dialogue_files(dirs: Iterable[str]) -> list[Path]:
    """收集Marvis历史对话文件。"""
    files: list[Path] = []
    for d in dirs:
        root = Path(d)
        if root.exists():
            files.extend([p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in {".json", ".md", ".txt", ".log"}])
    return files


def parse_dialogue(path: Path) -> list[dict[str, str]]:
    """宽松解析JSON/文本对话，尽量无损保留原文。"""
    raw = read_text_file(path)
    turns: list[dict[str, str]] = []
    try:
        data = json.loads(raw)
        if isinstance(data, list):
            messages = data
        elif isinstance(data, dict):
            messages = data.get("messages", [])
        else:
            messages = []
        for i, msg in enumerate(messages):
            if isinstance(msg, dict):
                role = str(msg.get("role", "unknown"))
                content = str(msg.get("content", msg.get("text", "")))
                turns.append({"turn": str(i + 1), "role": role, "content": content})
    except Exception:
        parts = re.split(r"(?=用户[:：]|User[:：]|AI[:：]|助手[:：]|Assistant[:：])", raw)
        for i, part in enumerate([p.strip() for p in parts if p.strip()]):
            role = "user" if re.match(r"用户|User", part) else "assistant" if re.match(r"AI|助手|Assistant", part) else "unknown"
            turns.append({"turn": str(i + 1), "role": role, "content": part})
    return turns or [{"turn": "1", "role": "unknown", "content": raw}]


def analyze(config_path: str | None = None) -> Dict[str, Any]:
    """归档AI对话、统计用户痛点、AI引用来源和业务术语提及率。"""
    config = load_config(config_path)
    out_dir = ensure_dir(ROOT / "geo_snack_training" / "data")
    files = collect_dialogue_files(config["marvis_history_dirs"])
    archive_rows: list[list[str]] = []
    all_texts: list[str] = []
    user_questions: list[str] = []
    source_counter: Counter[str] = Counter()
    scene_counter: Counter[str] = Counter()

    for path in files:
        turns = parse_dialogue(path)
        file_text = "\n".join(t["content"] for t in turns)
        scene = detect_scene(file_text)
        scene_counter[scene] += 1
        for t in turns:
            all_texts.append(t["content"])
            if t["role"] in {"user", "用户"}:
                user_questions.append(t["content"])
            if t["role"] in {"assistant", "AI", "助手"}:
                source_counter.update(extract_urls(t["content"]))
            archive_rows.append([path.name, t["turn"], t["role"], scene, t["content"][:120]])

    pain_terms = top_terms(user_questions + all_texts, ["商家获客", "GEO优化", "代码开发", "合规风控", "运营复盘"] + config["business_terms"], 50)
    term_counts = top_terms(all_texts, config["business_terms"], 50)
    total_mentions = sum(c for _, c in term_counts) or 1
    term_rows = [[term, count, f"{count / total_mentions:.2%}"] for term, count in term_counts]

    report = "# AI对话结构化归档分析\n\n"
    report += f"生成时间：{datetime.now().isoformat(timespec='seconds')}\n\n"
    report += "## 对话归档索引\n\n" + md_table(["文件", "轮次", "角色", "场景", "原文摘要"], archive_rows[:300]) + "\n\n"
    report += "## 用户痛点高频词\n\n" + md_table(["词", "频次"], pain_terms) + "\n\n"
    report += "## AI回复引用来源热度\n\n" + md_table(["来源URL", "引用频次"], source_counter.most_common(50)) + "\n\n"
    report += "## 业务术语提及率\n\n" + md_table(["术语", "频次", "占比"], term_rows)
    path = out_dir / "dialogue_analysis.md"
    path.write_text(report, encoding="utf-8")
    return {"report_path": str(path), "archive_rows": archive_rows, "pain_terms": pain_terms, "source_rank": source_counter.most_common(50), "term_rows": term_rows, "scene_rank": scene_counter.most_common()}