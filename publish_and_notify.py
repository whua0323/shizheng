# -*- coding: utf-8 -*-
"""
时政日报发布 + 微信推送一体化脚本。

流程：
  1. 调用 publish_shizheng.py 把当天日报推送到 GitHub Pages
  2. 用 PushPlus 推一条固定链接到微信

用法（供每日自动化调用）：
    python publish_and_notify.py [--date 2026-12-25]

依赖：
    - publish_shizheng.py（同目录）
    - pushplus_notify.py（Claw 目录）
"""
import os
import sys
import argparse
import subprocess
from datetime import datetime

# 路径
HERE = os.path.dirname(os.path.abspath(__file__))
CLAW_DIR = r"C:\Users\47764\WorkBuddy\Claw"
SITE_URL = "https://whua0323.github.io/shizheng/"

sys.path.insert(0, CLAW_DIR)
import pushplus_notify  # noqa: E402


def run(cmd, cwd=None):
    r = subprocess.run(cmd, shell=True, cwd=cwd,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None, help="日期 YYYY-MM-DD（默认今天）")
    args = ap.parse_args()

    date_str = args.date or datetime.now().strftime("%Y-%m-%d")

    py = r"C:\Users\47764\.workbuddy\binaries\python\envs\default\Scripts\python.exe"
    if not os.path.exists(py):
        py = sys.executable

    # 1. 发布到 GitHub
    publish_script = os.path.join(HERE, "publish_shizheng.py")
    code, out = run(f'"{py}" "{publish_script}" --date {date_str}')
    print(out)
    if code != 0:
        print(f"[err] 发布失败（退出码 {code}）")
        sys.exit(code)

    # 2. 推送微信
    title = f"时政日报 {date_str}"
    content = (
        f'<p style="font-size:16px;">{date_str} 时政日报已更新</p>'
        f'<p><a href="{SITE_URL}" style="font-size:16px;color:#1a73e8;">'
        f'点击查看（可翻历史日期）</a></p>'
    )
    ok, resp = pushplus_notify.send(title=title, content=content, template="html")
    if ok:
        print(f"[ok] 已推送微信：{title} → {SITE_URL}")
    else:
        print(f"[warn] 微信推送失败：{resp}")

    print("[done] 全流程完成")


if __name__ == "__main__":
    main()
