"""Git一键提交工具。"""
from __future__ import annotations

import subprocess
from typing import Iterable

from .config_loader import ROOT


def run_git(args: Iterable[str]) -> str:
    """执行Git命令；失败时抛出异常，避免静默漏提交。"""
    completed = subprocess.run(["git", *args], cwd=ROOT, text=True, capture_output=True, check=True)
    return (completed.stdout + completed.stderr).strip()


def commit_all(message: str = "chore: update GEO automation reports", push: bool = False) -> str:
    """提交当前仓库全部变更；push=True时同步推送当前分支。"""
    output = [run_git(["add", "."]), run_git(["commit", "-m", message])]
    if push:
        output.append(run_git(["push"]))
    return "\n".join(o for o in output if o)

if __name__ == "__main__":
    print(commit_all())