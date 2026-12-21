# -*- coding: utf-8 -*-
"""
每日英语单词推送脚本（大词库版）
数据源：ECDICT 开源英汉词典（MIT 协议，76 万词条）
逻辑：
1. 运行时下载 ECDICT 词库，筛选考试核心词（四级/六级/考研/雅思/托福），按词频取前 2 万个
2. 按北京时间当天确定性地取 5 个词（循环，不重复）
3. 通过 Server酱 Turbo 推送到微信
4. 下载失败自动回退到内置词库，保证每天都能推送
"""
import os
import sys
import csv
import io
import re
from datetime import date

DAILY_COUNT = 5
BASE_DATE = date(2024, 1, 1)
MAX_WORDS = 20000
ECDICT_URLS = [
    "https://raw.githubusercontent.com/skywind3000/ECDICT/master/ecdict.csv",
    "https://raw.githubusercontent.com/skywind3000/ECDICT/master/ecdict.mini.csv",
]
EXAM_TAGS = ("cet4", "cet6", "ky", "toefl", "ielts")
NOISE_MARKERS = ("[网络]", "[医]", "[化]", "[生]", "[计]", "[经]", "[法]", "[人名]", "[地名]")


def _clean_translation(raw):
    if not raw:
        return ""
    text = raw.replace("\\n", "\n")
    parts = []
    for seg in text.split("\n"):
        seg = seg.strip()
        if not seg:
            continue
        if any(marker in seg for marker in NOISE_MARKERS):
            continue
        seg = re.sub(r"^(n|v|a|ad|vt|vi|prep|conj|pron|int|num|aux|art)\.\s*", "", seg)
        if seg:
            parts.append(seg)
        if len(parts) >= 2:
            break
    return "；".join(parts)


def _clean_pos(raw):
    if not raw:
        return ""
    pairs = []
    for item in raw.split("/"):
        if ":" in item:
            pos, _, ratio = item.partition(":")
            try:
                pairs.append((pos, int(ratio)))
            except ValueError:
                pass
    if not pairs:
        return ""
    pairs.sort(key=lambda x: x[1], reverse=True)
    return "/".join(p[0] + "." for p in pairs[:2])


def _download(url, timeout=180):
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def load_words_from_ecdict():
    text = None
    last_error = None
    for url in ECDICT_URLS:
        try:
            text = _download(url)
            break
        except Exception as exc:
            last_error = exc
            print("下载失败，尝试下一个源：{}".format(exc))
    if text is None:
        raise RuntimeError("所有词库源均不可用：{}".format(last_error))
    reader = csv.DictReader(io.StringIO(text))
    selected = []
    for row in reader:
        word = (row.get("word") or "").strip()
        phonetic = (row.get("phonetic") or "").strip()
        tag = row.get("tag") or ""
        if not word or not re.fullmatch(r"[A-Za-z][A-Za-z\-]{1,20}", word):
            continue
        if not phonetic:
            continue
        if not any(t in tag for t in EXAM_TAGS):
            continue
        meaning = _clean_translation(row.get("translation"))
        if not meaning:
            continue
        pos = _clean_pos(row.get("pos"))
        english = (row.get("definition") or "").replace("\\n", " ").split("\n")[0].strip()
        english = re.sub(r"\s+", " ", english)
        frq = row.get("frq") or ""
        try:
            frq_num = int(frq) if frq else 10 ** 9
        except ValueError:
            frq_num = 10 ** 9
        selected.append((word.lower(), phonetic, pos, meaning, english, frq_num))
    seen = {}
    for item in selected:
        w = item[0]
        if w not in seen or item[5] < seen[w][5]:
            seen[w] = item
    selected = list(seen.values())
    selected.sort(key=lambda x: x[5])
    selected = selected[:MAX_WORDS]
    return [(w, ph, pos, mean, eng) for (w, ph, pos, mean, eng, _) in selected]


def load_words_fallback():
    from words import WORDS
    return [(w, ph, pos, mean, ex) for (w, ph, pos, mean, ex, _) in WORDS]


def get_daily_words(today=None):
    if today is None:
        today = date.today()
    try:
        words = load_words_from_ecdict()
        source = "ECDICT 大词库"
    except Exception as exc:
        print("警告：大词库加载失败（{}），回退到内置词库。".format(exc))
        words = load_words_fallback()
        source = "内置词库"
    day_offset = (today - BASE_DATE).days
    start = (day_offset * DAILY_COUNT) % len(words)
    selected = [words[(start + i) % len(words)] for i in range(DAILY_COUNT)]
    return today, selected, len(words), source


def build_message(today, selected, total, source):
    lines = [
        "### 📚 每日 5 词 · {}".format(today.strftime("%Y-%m-%d")),
        "词库：{} · 共 {} 词".format(source, total),
        "",
    ]
    for i, item in enumerate(selected, 1):
        word, phonetic, pos, meaning, english = item
        lines.append("**{}. {}** {} *{}*".format(i, word, phonetic, pos))
        lines.append("")
        lines.append("- 释义：{}".format(meaning))
        if english:
            lines.append("- 英释：{}".format(english))
        lines.append("")
    lines.append("---")
    lines.append("每天进步一点点 💪")
    return "\n".join(lines)


def push_to_wechat(sendkey, title, desp):
    import requests
    url = "https://sctapi.ftqq.com/{}.send".format(sendkey)
    payload = {"title": title, "desp": desp}
    resp = requests.post(url, data=payload, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    if data.get("code") != 0:
        raise RuntimeError("Server酱返回错误：{}".format(data))
    return data


def main():
    sendkey = os.environ.get("SENDKEY", "").strip()
    if not sendkey:
        print("错误：未设置 SENDKEY 环境变量。")
        sys.exit(1)
    today, selected, total, source = get_daily_words()
    desp = build_message(today, selected, total, source)
    title = "今日 5 词 · {}".format(today.strftime("%m-%d"))
    print("=== 本次推送内容预览 ===")
    print(desp)
    print("======================")
    result = push_to_wechat(sendkey, title, desp)
    print("推送成功：{}".format(result))


if __name__ == "__&#8203;main__":
    main()
