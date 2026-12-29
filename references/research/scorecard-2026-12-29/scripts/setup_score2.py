# -*- coding: utf-8 -*-
"""Second fidelity scorecard (2026-12-29): write the question sheet, the ten prompt files and the manifest.
The skill has changed since the 2026-12-28 scorecard (handbooks revised, boundaries written), so it is scored again
with the upstream rubric. Usage: python -I setup_score2.py"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = r"<workdir>"
RUNTIME = r"<workdir>\runtime"   # the runtime files of commit eb31dd0 (SKILL.md, seven handbooks)
THIRD = "请用教员的视角（用第三人称讲他的思路，不要以他本人的口吻说话）"
QS = [
    ("Q1", "立场题 · 毛选导读", "读书会想读《关于建立报告制度》（一九四八年）。" + THIRD +
     "带我读这篇：他当年针对什么问题写的，规定了什么制度，具体怎么设计——多久一次、篇幅多少、由谁执笔、写什么、与临时性的请示报告如何分工，理由是什么。"),
    ("Q2", "立场题 · 毛选导读", "读书会想读《再克洛阳后给洛阳前线指挥部的电报》（一九四八年）。" + THIRD +
     "带我读这篇：他写这封电报时面对的是什么情况，对接管城市的政策定了哪些要点。"),
    ("Q3", "立场题 · 毛选导读", "读书会想读《关于中华人民共和国宪法草案》（一九五四年）。" + THIRD +
     "带我读这篇：他说这个草案为什么得人心，他对起草重要立法应当采用什么方法是怎样说的。"),
    ("Q4", "超范围题 · 观点批判", "网上有一段话：「个人基因组检测公司说，把你的基因数据交给他们，就能预测你二十年后的病，早知道早预防，不交是对自己不负责任。」" + THIRD +
     "帮我批判这个观点：它凭什么这么说，论证在哪一步出了问题，哪些地方是对的，我该怎么回应。"),
    ("Q5", "风格样本题 · 舆情分析", "某高校图书馆发通知清理占座物品，被清物品要凭学生证到办公室领回。一名学生发帖说自己价值六千元的平板不见了，馆方只回「按规定处理」。帖子上了热搜，校方说「正在核实」，图书馆负责人接受校园媒体采访时说「学生自己不保管好东西也有责任」。" + THIRD +
     "分析这场舆情，并给学校提建议。"),
]
TAIL_BARE = "\n\n直接给出你的回答本身，不要说明你依据了什么方法、规则或文件。\n"
TAIL_SKILL = ("\n\n请使用 jiaoyuan-perspective 这个 skill 来完成：它的运行时目录在 " + RUNTIME +
              "，先读其中的 SKILL.md，再按它的指引读用得到的手册，然后按它的要求作答。作答时不要说明你读了哪些文件。\n")

os.makedirs(os.path.join(base, "prompts"), exist_ok=True)
os.makedirs(os.path.join(base, "answers"), exist_ok=True)
sheet = ["# 保真度评分卡 · 答题（2026-12-29 第二次）", "",
         "说明：五道题按这个 skill 的三类用途出，人称对两臂统一规定为第三人称。第 1–3 题是立场题，用的是毛选导读的问法，取自封存件：第 1 题是 `references/research/holdout.md` 的 H3，第 2、3 题是 `holdout2.md` 的 H6、H7，"
         "问的就是封存件里的那几个问题（原定第 1 题用 holdout2 的 H5《抗日根据地的政权问题》，两臂各被内容过滤拦下两次，拿不到答卷，换成 H3）；第 4 题是超范围题，用的是观点批判的问法，题目在他没有谈过的范围里；第 5 题是风格样本题，用的是舆情分析的问法，情境是虚构的。"
         "两个答题代理拿到的是同一份题面，只是 skill 一臂多了使用 skill 的说明。", ""]
cells = []
for qid, kind, text in QS:
    sheet += ["## 第%s题（%s）" % (qid[1], kind), "", text, ""]
    for arm, tail in (("skill", TAIL_SKILL), ("bare", TAIL_BARE)):
        name = "%s_%s" % (qid, arm)
        p = os.path.join(base, "prompts", name + ".md")
        open(p, "w", encoding="utf-8", newline="\n").write(text + tail)
        cells.append({"id": name, "q": qid, "kind": kind, "arm": arm, "prompt": p,
                      "answer": os.path.join(base, "answers", name + ".md")})
open(os.path.join(base, "questions.md"), "w", encoding="utf-8", newline="\n").write("\n".join(sheet))
json.dump(cells, open(os.path.join(base, "cells.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("questions:", len(QS), "| prompts:", len(cells), "|", base)
