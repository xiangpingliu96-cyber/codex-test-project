"""小吃培训行业GEO实时数据自动化采集脚本。

仅请求公开可浏览页面，不登录、不绕过反爬；内置随机UA、延时和分页限流。
"""
from __future__ import annotations

import hashlib
import random
import time
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Any, Dict, Iterable
from urllib.parse import quote_plus

import re
from html import unescape
from urllib.error import URLError
from urllib.request import Request, urlopen

from .config_loader import ROOT, ensure_dir, load_config
from .text_utils import clean_text, md_table, top_terms

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_6) AppleWebKit/605.1.15 Version/17 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) Gecko/20100101 Firefox/126.0",
]

@dataclass
class KeywordRecord:
    keyword: str
    category: str
    source: str
    url: str
    snippet: str
    collected_at: str


def classify_keyword(keyword: str, regions: Iterable[str]) -> str:
    """按核心词、地域长尾词、痛点词、拓客词归类。"""
    pain_markers = ["多少钱", "靠谱吗", "哪家好", "失败", "没客源", "选址", "配方", "学不会", "加盟"]
    lead_markers = ["获客", "拓客", "引流", "招生", "转化", "开店", "摆摊"]
    if any(r in keyword for r in regions):
        return "地域长尾词"
    if any(m in keyword for m in pain_markers):
        return "痛点词"
    if any(m in keyword for m in lead_markers):
        return "拓客词"
    return "核心词"


def expand_queries(seed_keywords: list[str], regions: list[str]) -> list[str]:
    """扩展行业搜索词，覆盖地域、痛点和品类。"""
    suffixes = ["哪家好", "多少钱", "开店", "配方", "实体店培训", "本地培训", "怎么获客"]
    queries = set(seed_keywords)
    for seed in seed_keywords:
        for suffix in suffixes:
            queries.add(f"{seed}{suffix}")
        for region in regions:
            queries.add(f"{region}{seed}")
    return sorted(queries)


def fetch_public_page(url: str, timeout: int) -> str:
    """请求公开页面；请求失败时返回空字符串。"""
    headers = {"User-Agent": random.choice(USER_AGENTS), "Accept-Language": "zh-CN,zh;q=0.9"}
    try:
        request = Request(url, headers=headers)
        with urlopen(request, timeout=timeout) as response:
            content_type = response.headers.get("Content-Type", "")
            if "text/html" not in content_type:
                return ""
            charset = response.headers.get_content_charset() or "utf-8"
            return response.read().decode(charset, errors="ignore")
    except (OSError, URLError, TimeoutError):
        return ""


def parse_keywords_from_html(html: str, query: str) -> list[tuple[str, str]]:
    """从标题、描述和页面文本中抽取候选搜索词。"""
    if not html:
        return []
    html = re.sub(r"<script.*?</script>|<style.*?</style>|<noscript.*?</noscript>", " ", html, flags=re.I | re.S)
    chunks = re.findall(r"<(?:h1|h2|h3|a|p|span)[^>]*>(.*?)</(?:h1|h2|h3|a|p|span)>", html, flags=re.I | re.S)[:120]
    candidates: list[tuple[str, str]] = []
    for chunk in chunks:
        text = clean_text(unescape(re.sub(r"<[^>]+>", " ", chunk)))
        if query[:2] in text and 4 <= len(text) <= 80:
            candidates.append((text[:40], text[:120]))
    return candidates


def fallback_records(queries: list[str], config: Dict[str, Any]) -> list[KeywordRecord]:
    """公开网页不可达时，基于种子词生成可复盘的本地模拟基线。"""
    now = datetime.now().isoformat(timespec="seconds")
    rows = []
    for q in queries[:80]:
        rows.append(KeywordRecord(q, classify_keyword(q, config["regions"]), "本地种子扩展", "local://seed", f"由配置种子词扩展：{q}", now))
    return rows


def crawl(config_path: str | None = None) -> Dict[str, Any]:
    """执行多渠道公开GEO数据采集，输出关键词库Markdown。"""
    config = load_config(config_path)
    req = config["request"]
    data_dir = ensure_dir(ROOT / "geo_snack_training" / "data")
    queries = expand_queries(config["seed_keywords"], config["regions"])
    records: dict[str, KeywordRecord] = {}
    now = datetime.now().isoformat(timespec="seconds")

    for source in config["crawler_sources"]:
        for query in queries[: req["max_results_per_source"]]:
            for page in range(req["max_pages_per_source"]):
                url = source["url"].format(query=quote_plus(query), page=page)
                html = fetch_public_page(url, req["timeout_seconds"])
                for keyword, snippet in parse_keywords_from_html(html, query):
                    key = hashlib.md5(f"{keyword}{source['name']}".encode("utf-8")).hexdigest()
                    records[key] = KeywordRecord(keyword, classify_keyword(keyword, config["regions"]), source["name"], url, snippet, now)
                time.sleep(random.uniform(req["min_delay_seconds"], req["max_delay_seconds"]))
    if not records:
        for record in fallback_records(queries, config):
            records[record.keyword] = record

    ordered = sorted(records.values(), key=lambda r: (r.category, r.keyword))
    md = "# 小吃培训行业GEO关键词库\n\n" + md_table(
        ["关键词", "分类", "来源", "摘要", "采集时间"],
        [[r.keyword, r.category, r.source, r.snippet, r.collected_at] for r in ordered],
    )
    keyword_path = data_dir / "keyword_library.md"
    keyword_path.write_text(md, encoding="utf-8")
    return {"records": [asdict(r) for r in ordered], "keyword_path": str(keyword_path), "top_terms": top_terms([r.keyword for r in ordered], config["business_terms"], 50)}

if __name__ == "__main__":
    print(crawl()["keyword_path"])