"""全平台GEO内容素材批量生成模块。"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

from .config_loader import ROOT, ensure_dir, load_config
from .text_utils import md_table

PLATFORMS = ["百度文库", "百家号", "搜狐", "头条", "公众号", "网易", "小红书", "抖音文案", "本地商家问答", "知乎问答"]
TYPES = ["获客宣传", "行业科普", "FAQ答疑"]


def build_piece(platform: str, material_type: str, keyword: str) -> str:
    """按平台和素材类型生成合规草稿。"""
    if material_type == "获客宣传":
        body = f"围绕{keyword}，强调实体门店教学、透明课程、学员实操和本地开店复盘，避免夸大收益承诺。"
    elif material_type == "行业科普":
        body = f"解释{keyword}的学习周期、设备清单、成本构成、选址注意事项和食品安全合规要点。"
    else:
        body = f"问：{keyword}应该怎么判断？答：先看课程是否可试学、配方是否标准化、后续是否有开店运营辅导。"
    return f"## {platform}｜{material_type}｜{keyword}\n\n标题：{keyword}实操指南\n\n{body}\n\n发布提示：使用真实案例和公开信息，不承诺保底收益，不使用绝对化广告语。\n"


def generate(records: List[Dict[str, Any]], config_path: str | None = None) -> Dict[str, Any]:
    """基于关键词库批量生成多平台GEO素材。"""
    load_config(config_path)
    out_dir = ensure_dir(ROOT / "geo_snack_training" / "data" / "materials")
    keywords = []
    for record in records:
        kw = record.get("keyword", "").strip()
        if kw and kw not in keywords:
            keywords.append(kw)
        if len(keywords) >= 12:
            break
    counts = []
    generated_files = []
    for platform in PLATFORMS:
        chunks = [f"# {platform} GEO内容素材\n\n生成时间：{datetime.now().isoformat(timespec='seconds')}\n"]
        count = 0
        for material_type in TYPES:
            for keyword in keywords[:6]:
                chunks.append(build_piece(platform, material_type, keyword))
                count += 1
        path = out_dir / f"{platform}_geo_materials.md"
        path.write_text("\n".join(chunks), encoding="utf-8")
        generated_files.append(str(path))
        counts.append([platform, count])
    summary_path = out_dir / "materials_summary.md"
    summary_path.write_text("# GEO内容素材产出统计\n\n" + md_table(["平台", "素材数量"], counts), encoding="utf-8")
    return {"files": generated_files, "summary_path": str(summary_path), "counts": counts}