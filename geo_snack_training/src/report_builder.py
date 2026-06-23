"""每日GEO复盘报告生成器。"""
from __future__ import annotations

import shutil
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

from .config_loader import ROOT, ensure_dir, load_config
from .text_utils import md_table


def build_report(crawl_result: Dict[str, Any], material_result: Dict[str, Any], local_result: Dict[str, Any], dialogue_result: Dict[str, Any], config_path: str | None = None) -> Dict[str, str]:
    """汇总采集、素材、本地文件和对话分析，输出每日Markdown复盘报告。"""
    config = load_config(config_path)
    today = datetime.now().strftime("%Y-%m-%d")
    records = crawl_result["records"]
    category_counter = Counter(r["category"] for r in records)
    source_counter = Counter(r["source"] for r in records)
    snack_rows = []
    for snack in config["snack_categories"]:
        count = sum(snack in r["keyword"] or snack in r["snippet"] for r in records)
        snack_rows.append([snack, count, "上升" if count else "待观察"])

    md = f"# {today} 小吃培训行业GEO每日复盘\n\n"
    md += "## 一、实时采集概览\n\n"
    md += md_table(["指标", "数值"], [["关键词总量", len(records)], ["采集来源数", len(source_counter)], ["素材平台数", len(material_result["counts"])]]) + "\n\n"
    md += "### 关键词分类分布\n\n" + md_table(["分类", "数量"], category_counter.most_common()) + "\n\n"
    md += "### 高频竞品/平台来源分布\n\n" + md_table(["来源", "数量"], source_counter.most_common()) + "\n\n"
    md += "### 地域与品类热度排行\n\n" + md_table(["品类", "热度", "趋势"], snack_rows) + "\n\n"
    md += "## 二、全平台GEO素材产出\n\n" + md_table(["平台", "素材数量"], material_result["counts"]) + "\n\n"
    md += "## 三、本地业务文件挖掘\n\n" + md_table(["术语", "频次"], local_result["top_terms"][:30]) + "\n\n"
    md += "## 四、AI对话痛点与引用来源\n\n"
    md += "### 用户提问痛点\n\n" + md_table(["词", "频次"], dialogue_result["pain_terms"][:30]) + "\n\n"
    md += "### 来源热度排行\n\n" + md_table(["来源URL", "引用频次"], dialogue_result["source_rank"][:30]) + "\n\n"
    md += "### 业务术语提及率\n\n" + md_table(["术语", "频次", "占比"], dialogue_result["term_rows"][:30]) + "\n\n"
    md += "## 五、双层维度关键词清单\n\n"
    md += "- 业务维度：GEO、本地商家、小吃培训、AI自动化、关键词库、内容素材、竞品监控。\n"
    md += "- 需求维度：拓客、复盘、素材生成、竞品监控、合规校验、客户咨询、开店转化。\n"

    repo_dir = ensure_dir(ROOT / config["repo_report_dir"])
    repo_path = repo_dir / f"geo_daily_review_{today}.md"
    repo_path.write_text(md, encoding="utf-8")
    external_dir = ensure_dir(config["report_output_dir"])
    external_path = external_dir / repo_path.name
    shutil.copy2(repo_path, external_path)
    return {"repo_report": str(repo_path), "external_report": str(external_path)}