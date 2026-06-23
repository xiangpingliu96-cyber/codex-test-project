"""中文文本清洗、分词、统计工具。"""
from __future__ import annotations

import re
from collections import Counter
from typing import Iterable, List, Tuple

STOPWORDS = set("的 了 和 是 在 有 与 及 或 对 为 到 从 中 上 下 一个 我们 你们 他们 进行 可以 如何 什么 以及 通过".split())
TOKEN_RE = re.compile(r"[\u4e00-\u9fffA-Za-z0-9]{2,}")
URL_RE = re.compile(r"https?://[^\s)）>]+")


def clean_text(text: str) -> str:
    """压缩空白字符，保留中文、英文、数字和常见标点。"""
    return re.sub(r"\s+", " ", text or "").strip()


def tokenize(text: str, custom_terms: Iterable[str] | None = None) -> List[str]:
    """轻量分词：优先保留自定义业务术语，再按连续中英数字切分。"""
    text = clean_text(text)
    tokens: List[str] = []
    if custom_terms:
        for term in custom_terms:
            if term and term in text:
                tokens.extend([term] * text.count(term))
                text = text.replace(term, " ")
    for token in TOKEN_RE.findall(text):
        if token not in STOPWORDS and len(token) >= 2:
            tokens.append(token)
    return tokens


def top_terms(texts: Iterable[str], custom_terms: Iterable[str] | None = None, limit: int = 50) -> List[Tuple[str, int]]:
    """统计高频词。"""
    counter: Counter[str] = Counter()
    for text in texts:
        counter.update(tokenize(text, custom_terms))
    return counter.most_common(limit)


def extract_urls(text: str) -> List[str]:
    """提取文本中的网页链接。"""
    return URL_RE.findall(text or "")


def md_table(headers: list[str], rows: list[list[object]]) -> str:
    """生成Markdown表格。"""
    if not rows:
        rows = [["-" for _ in headers]]
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(str(x).replace("\n", " ") for x in row) + " |")
    return "\n".join(lines)