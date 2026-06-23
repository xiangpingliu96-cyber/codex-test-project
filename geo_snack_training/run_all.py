"""一键启动入口：采集、分析、报告导出，可选Git提交。"""
from __future__ import annotations

import argparse

from .src.content_generator import generate
from .src.dialogue_analyzer import analyze as analyze_dialogue
from .src.git_submit import commit_all
from .src.local_file_analyzer import analyze as analyze_local_files
from .src.realtime_crawler import crawl
from .src.report_builder import build_report


def main() -> None:
    parser = argparse.ArgumentParser(description="小吃培训行业GEO优化全自动工作流")
    parser.add_argument("--config", default=None, help="配置文件路径，默认使用config/settings.json")
    parser.add_argument("--commit", action="store_true", help="运行结束后自动git commit")
    parser.add_argument("--push", action="store_true", help="commit后执行git push")
    args = parser.parse_args()

    crawl_result = crawl(args.config)
    material_result = generate(crawl_result["records"], args.config)
    local_result = analyze_local_files(args.config)
    dialogue_result = analyze_dialogue(args.config)
    report_paths = build_report(crawl_result, material_result, local_result, dialogue_result, args.config)
    print(f"日报已生成：{report_paths['repo_report']}")
    print(f"外部备份：{report_paths['external_report']}")
    if args.commit:
        print(commit_all(push=args.push))

if __name__ == "__main__":
    main()