# -*- coding: utf-8 -*-
"""每日 5 词推送（单文件版，仅用 Python 标准库，无需安装任何依赖）"""
import os
import urllib.request
import urllib.parse
from datetime import date

# 词库：(单词, 音标, 词性, 释义, 例句, 翻译)
WORDS = [
 ("abandon","/əˈbændən/","v.","放弃；抛弃","He had to abandon his car in the snow.","他不得不把车丢弃在雪地里。"),
 ("ability","/əˈbɪləti/","n.","能力；才能","She has the ability to learn quickly.","她有快速学习的能力。"),
 ("achieve","/əˈtʃiːv/","v.","实现；达到","She achieved her goal at last.","她最终实现了目标。"),
 ("adapt","/əˈdæpt/","v.","适应；改编","Children adapt to new environments quickly.","孩子能很快适应新环境。"),
 ("advantage","/ədˈvɑːntɪdʒ/","n.","优势；优点","Speaking English is a real advantage.","会说英语是一大优势。"),
 ("affect","/əˈfekt/","v.","影响；感染","The rain affected our plans.","下雨影响了我们的计划。"),
 ("afford","/əˈfɔːd/","v.","负担得起","I can't afford a new computer.","我买不起新电脑。"),
 ("alternative","/ɔːlˈtɜːnətɪv/","n./adj.","替代方案；可供选择的","We have no alternative but to wait.","我们别无选择只能等待。"),
 ("analyze","/ˈænəlaɪz/","v.","分析","We need to analyze the data carefully.","我们需要仔细分析数据。"),
 ("anxiety","/æŋˈzaɪəti/","n.","焦虑；担忧","He felt anxiety before the exam.","考试前他感到焦虑。"),
 ("appreciate","/əˈpriːʃieɪt/","v.","欣赏；感激","I really appreciate your help.","非常感谢你的帮助。"),
 ("approach","/əˈprəʊtʃ/","n./v.","方法；接近","We need a new approach to the problem.","我们需要解决这个问题的新方法。"),
 ("appropriate","/əˈprəʊpriət/","adj.","合适的；恰当的","Please wear appropriate clothes.","请穿合适的衣服。"),
 ("arrange","/əˈreɪndʒ/","v.","安排；整理","I've arranged a meeting for Monday.","我安排了周一的会议。"),
 ("assess","/əˈses/","v.","评估；评定","Teachers assess students' progress.","老师评估学生的进步。"),
 ("assume","/əˈsjuːm/","v.","假定；认为","I assume you are busy.","我想你很忙。"),
 ("attitude","/ˈætɪtjuːd/","n.","态度；看法","He has a positive attitude to life.","他对生活持积极态度。"),
 ("attract","/əˈtrækt/","v.","吸引","The city attracts many tourists.","这座城市吸引很多游客。"),
 ("available","/əˈveɪləbl/","adj.","可获得的；有空的","The book is available online.","这本书在网上可以买到。"),
 ("avoid","/əˈvɔɪd/","v.","避免","We should avoid making the same mistake.","我们应避免犯同样的错误。"),
 ("aware","/əˈweə/","adj.","意识到的；知道的","Are you aware of the risk?","你意识到风险了吗？"),
 ("benefit","/ˈbenɪfɪt/","n./v.","益处；受益","Exercise benefits your health.","锻炼有益健康。"),
 ("brief","/briːf/","adj.","简短的","He gave a brief introduction.","他做了简短的介绍。"),
 ("challenge","/ˈtʃælɪndʒ/","n./v.","挑战","This job is a real challenge.","这份工作是个真正的挑战。"),
 ("claim","/kleɪm/","v./n.","声称；索取","He claimed to be a doctor.","他声称自己是医生。"),
 ("climate","/ˈklaɪmət/","n.","气候","The climate here is mild.","这里气候温和。"),
 ("commit","/kəˈmɪt/","v.","承诺；犯（罪）","She committed herself to the project.","她全身心投入这个项目。"),
 ("community","/kəˈmjuːnəti/","n.","社区；群体","He is active in the community.","他在社区里很活跃。"),
 ("compare","/kəmˈpeə/","v.","比较","Compare the two plans carefully.","仔细比较这两个方案。"),
 ("complex","/ˈkɒmpleks/","adj.","复杂的","This is a complex problem.","这是个复杂的问题。"),
 ("concern","/kənˈsɜːn/","n./v.","关心；担忧","My main concern is safety.","我最关心的是安全。"),
 ("conclude","/kənˈkluːd/","v.","得出结论；结束","We concluded that he was right.","我们得出结论他是对的。"),
 ("confidence","/ˈkɒnfɪdəns/","n.","信心","She has great confidence.","她很有信心。"),
 ("confirm","/kənˈfɜːm/","v.","确认","Please confirm your order.","请确认你的订单。"),
 ("consider","/kənˈsɪdə/","v.","考虑；认为","I'm considering changing my major.","我在考虑换专业。"),
 ("contribute","/kənˈtrɪbjuːt/","v.","贡献；促成","Everyone contributed to the project.","每个人都为项目做了贡献。"),
 ("create","/kriˈeɪt/","v.","创造","She created a beautiful painting.","她创作了一幅美丽的画。"),
 ("crucial","/ˈkruːʃl/","adj.","至关重要的","This is a crucial moment.","这是关键时刻。"),
 ("curious","/ˈkjʊəriəs/","adj.","好奇的","Children are curious about the world.","孩子对世界充满好奇。"),
 ("decline","/dɪˈklaɪn/","v./n.","下降；婉拒","Sales declined this year.","今年销量下降了。"),
]

def main():
    key = os.environ.get("SENDKEY", "").strip()
    if not key:
        raise SystemExit("缺少 SENDKEY 环境变量")

    today = date.today()
    n = (today - date(2024, 1, 1)).days
    picked = [WORDS[(n * 5 + i) % len(WORDS)] for i in range(5)]

    lines = ["### 📚 每日 5 词 · {}".format(today), ""]
    for i, (w, ph, pos, m, ex, tr) in enumerate(picked, 1):
        lines += ["**{}. {}** {} *{}*".format(i, w, ph, pos), "",
                  "- 释义：{}".format(m), "- 例句：{}".format(ex), "- 译：{}".format(tr), ""]
    desp = "\n".join(lines)
    title = "今日 5 词 · {}".format(today.strftime("%m-%d"))

    data = urllib.parse.urlencode({"title": title, "desp": desp}).encode("utf-8")
    req = urllib.request.Request("https://sctapi.ftqq.com/{}.send".format(key), data=data)
    with urllib.request.urlopen(req, timeout=20) as resp:
        print(resp.read().decode("utf-8"))

if __name__ == "__&#8203;main__":
    main()
