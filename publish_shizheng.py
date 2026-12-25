# -*- coding: utf-8 -*-
"""
把当天时政日报发布到 GitHub Pages（独立仓库 whua0323/shizheng）。

流程：
  1. 把 时政日报_YYYY-MM-DD.html 复制到仓库目录为 YYYY-MM-DD.html
  2. 更新 index.html 中的日期列表 DATES（倒序、去重）
  3. git add + commit + push（走 HTTPS + 凭据 store）

用法：
    python publish_shizheng.py [--date 2026-12-25] [--no-push]

默认发布今天；--no-push 只生成本地文件不推送（调试用）。
"""
import os
import re
import json
import sys
import argparse
import subprocess
from datetime import datetime

# 固定路径
SRC_DIR = r"E:\workbuddy-zone\spaces\2026_12_24_10-34-24\时政日报"
REPO_DIR = r"E:\workbuddy-zone\spaces\2026_12_24_10-34-24\shizheng"
REMOTE = "https://github.com/whua0323/shizheng.git"


def run(cmd, cwd=None, check=True):
    r = subprocess.run(cmd, shell=True, cwd=cwd,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        print(f"[err] 命令失败: {cmd}\n{r.stderr}")
        sys.exit(1)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None, help="日期 YYYY-MM-DD（默认今天）")
    ap.add_argument("--no-push", action="store_true", help="只生成不推送")
    args = ap.parse_args()

    date_str = args.date or datetime.now().strftime("%Y-%m-%d")

    src_html = os.path.join(SRC_DIR, f"时政日报_{date_str}.html")
    dst_html = os.path.join(REPO_DIR, f"{date_str}.html")

    # 1. 复制当日日报（若源存在）
    if not os.path.exists(src_html):
        print(f"[warn] 未找到源文件 {src_html}，跳过复制（可能当日日报尚未生成）")
        if not os.path.exists(dst_html):
            print(f"[err] 仓库中也无 {dst_html}，无法发布")
            sys.exit(2)
    else:
        with open(src_html, "r", encoding="utf-8") as f:
            content = f.read()
        with open(dst_html, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"[ok] 已复制日报 → {dst_html}")

    # 2. 收集仓库中所有 YYYY-MM-DD.html 日期，倒序
    dates = []
    for fn in os.listdir(REPO_DIR):
        m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})\.html", fn)
        if m:
            dates.append(m.group(1))
    dates = sorted(set(dates), reverse=True)
    print(f"[ok] 仓库现有日期：{dates}")

    # 3. 更新 index.html 的 DATES 列表
    idx_path = os.path.join(REPO_DIR, "index.html")
    if not os.path.exists(idx_path):
        print("[err] index.html 不存在")
        sys.exit(1)
    with open(idx_path, "r", encoding="utf-8") as f:
        idx = f.read()
    dates_js = "var DATES = " + json.dumps(dates) + ";"
    idx_new, n = re.subn(r"var DATES = \[[^\]]*\];", dates_js, idx, count=1)
    if n == 0:
        print("[warn] 未匹配到 DATES 定义，跳过更新（请检查 index.html）")
    with open(idx_path, "w", encoding="utf-8") as f:
        f.write(idx_new)
    print("[ok] 已更新 index.html 日期列表")

    # 4. git 提交 + 推送
    if args.no_push:
        print("[skip] --no-push，不执行 git 操作")
        return

    # 确保凭据存在（用 token 方式已在首次配置，此处不硬编码 token）
    run("git init", cwd=REPO_DIR)
    run("git remote remove origin", cwd=REPO_DIR, check=False)
    run(f"git remote add origin {REMOTE}", cwd=REPO_DIR)
    run("git add -A", cwd=REPO_DIR)
    run(f'git commit -m "发布 {date_str} 时政日报" --allow-empty', cwd=REPO_DIR, check=False)
    run("git branch -M main", cwd=REPO_DIR, check=False)
    # 拉取远端（若已有内容则合并）
    r = run("git pull origin main --rebase", cwd=REPO_DIR, check=False)
    if r.returncode != 0:
        print("[warn] pull 失败（可能空仓首次推送），继续 push")
    run("git push -u origin main", cwd=REPO_DIR)
    print(f"[ok] 已推送到 {REMOTE} → https://whua0323.github.io/shizheng/")


if __name__ == "__main__":
    main()
