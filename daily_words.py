# -*- coding: utf-8 -*-
"""
每日英语单词推送脚本

逻辑：
1. 按北京时间当天算出索引，从词库里取 5 个词（循环取，不会重复到同一批）
2. 拼成 Markdown 消息
3. 通过 Server酱 Turbo 推送到微信

用法：
- 本地测试：先 pip install requests，再 set SENDKEY=你的key（Windows）
  Mac/Linux: export SENDKEY=你的key
  然后 python daily_words.py
- 云端：交给 GitHub Actions，SENDKEY 从 Secrets 注入
"""

import os
import sys
from datetime import date

from words import WORDS

DAILY_COUNT = 5
BASE_DATE = date(2024, 1, 1)  # 起算基准日，改它不影响正确性，只影响从哪个词开始


def get_daily_words(today=None):
    """按日期确定性地取当天的 5 个词。"""
    if today is None:
        today = date.today()
    day_offset = (today - BASE_DATE).days
    start = (day_offset * DAILY_COUNT) % len(WORDS)
    selected = []
    for i in range(DAILY_COUNT):
        selected.append(WORDS[(start + i) % len(WORDS)])
    return today, selected


def build_message(today, selected):
    """把单词拼成 Server酱 可推送的 Markdown。"""
    lines = [
        "### 📚 每日 5 词 · {}".format(today.strftime("%Y-%m-%d")),
        "",
    ]
    for i, (word, phonetic, pos, meaning, example, translation) in enumerate(selected, 1):
        lines.append("**{}. {}** {} *{}*".format(i, word, phonetic, pos))
        lines.append("")
        lines.append("- 释义：{}".format(meaning))
        lines.append("- 例句：{}".format(example))
        lines.append("- 译：{}".format(translation))
        lines.append("")
    lines.append("---")
    lines.append("每天进步一点点 💪")
    return "\n".join(lines)


def push_to_wechat(sendkey, title, desp):
    """调用 Server酱 Turbo 的推送接口。"""
    import requests  # 仅推送时才需要，预览时无需安装

    url = "https://sctapi.ftqq.com/{}.send".format(sendkey)
    payload = {"title": title, "desp": desp}
    resp = requests.post(url, data=payload, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    if data.get("code") != 0:
        raise RuntimeError("Server酱返回错误：{}".format(data))
    return data


def main():
    sendkey = os.environ.get("SENDKEY", "").strip()
    if not sendkey:
        print("错误：未设置 SENDKEY 环境变量。")
        print("本地测试请先执行：set SENDKEY=你的key（Windows）或 export SENDKEY=你的key（Mac/Linux）")
        sys.exit(1)

    today, selected = get_daily_words()
    desp = build_message(today, selected)
    title = "今日 5 词 · {}".format(today.strftime("%m-%d"))

    print("=== 本次推送内容预览 ===")
    print(desp)
    print("======================")

    result = push_to_wechat(sendkey, title, desp)
    print("推送成功：{}".format(result))


if __name__ == "__main__":
    main()
