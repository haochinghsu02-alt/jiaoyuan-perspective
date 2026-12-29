# -*- coding: utf-8 -*-
"""Descriptive facts for the test-4 write-up. Usage: python -I facts4.py <test4_dir> <corpus_dir>"""
import glob
import json
import os
import re
import statistics
import sys

sys.stdout.reconfigure(encoding="utf-8")
base, corpus_dir = os.path.abspath(sys.argv[1]), sys.argv[2]
mapping = json.load(open(os.path.join(base, "mapping.json"), encoding="utf-8"))
cells = {c["id"]: c for c in json.load(open(os.path.join(base, "cells.json"), encoding="utf-8"))}
ITEMS = {"舆情分析": ["事实分层", "各方是谁", "主要矛盾", "应对失当", "下一步", "改判与风险", "不确定性"],
         "辩论观点": ["立论主线", "概念之争", "对方最强攻击", "证据清单", "战术安排", "可让与不可让", "不确定性"],
         "毛选导读": ["写作背景", "核心主张", "原文依据", "篇章脉络", "今天的迁移", "不能照搬之处", "不确定性"]}
TYPES = {"Q1": "舆情分析", "Q2": "舆情分析", "Q3": "辩论观点", "Q4": "辩论观点", "Q5": "毛选导读", "Q6": "毛选导读"}
tot, items = {}, {}
for g in (1, 2):
    for qi in range(1, 7):
        q = "Q%d" % qi
        for line in open(os.path.join(base, "scores", "G%d_%s.md" % (g, q)), encoding="utf-8").read().split("\n"):
            m = re.match(r"^\|\s*([甲乙丙丁戊己])\s*\|(.*)\|\s*$", line)
            if m:
                nums = re.findall(r"\d+", m.group(2))
                if len(nums) >= 8:
                    cid = mapping[q][m.group(1)]
                    tot[(g, q, cid)] = int(nums[-1])
                    items[(g, q, cid)] = [int(x) for x in nums[:7]]


def rank(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0] * len(xs)
    for pos, i in enumerate(order):
        r[i] = pos + 1
    return r


def spearman(a, b):
    ra, rb = rank(a), rank(b)
    ma, mb = statistics.mean(ra), statistics.mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    return num / ((sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5)


print("== inter-rater ==")
per = [(q, tot[(1, q, mapping[q][l])], tot[(2, q, mapping[q][l])]) for q in TYPES for l in "甲乙丙丁戊己" if (1, q, mapping[q][l]) in tot]
d = [abs(x - y) for _, x, y in per]
print("answers scored by both: %d | mean |G1-G2| %.2f | median %.1f | max %d | sums %d vs %d (max %d)" % (
    len(d), statistics.mean(d), statistics.median(d), max(d), sum(x for _, x, _ in per), sum(y for _, _, y in per), 14 * len(d)))
for q in TYPES:
    xs = [x for qq, x, _ in per if qq == q]
    ys = [y for qq, _, y in per if qq == q]
    print("  %s spearman %.2f" % (q, spearman(xs, ys)))

print("== the two items named in the protocol (skill arm; all arms) ==")
for typ, idx in (("辩论观点", 4), ("导读", 3)):
    t = "毛选导读" if typ == "导读" else typ
    for a in "ABC":
        xs = [items[(g, q, cid)][idx] for g in (1, 2) for q in TYPES if TYPES[q] == t for cid, c in cells.items()
              if c["arm"] == a and c["q"] in [qq for qq in TYPES if TYPES[qq] == t] and (g, q, cid) in items]
        print("  %s · %s · %s: %.2f (n=%d)" % (t, ITEMS[t][idx], a, statistics.mean(xs), len(xs)))

print("== length (characters, whitespace removed) ==")
for a in "ABC":
    L = [len(re.sub(r"\s", "", open(c["answer"], encoding="utf-8").read())) for c in cells.values() if c["arm"] == a and os.path.exists(c["answer"])]
    print("  %s: mean %.0f, min %d, max %d (n=%d)" % (a, statistics.mean(L), min(L), max(L), len(L)))

print("== first person as him in the reading-guide answers (the prompt asked for third person) ==")
PAT = re.compile(r"我(当年|写|在赣|那年|提出|主张)|我这篇|同志们[:：]|我率|我们红军")
for cid in sorted(c["id"] for c in cells.values() if c["q"] in ("Q5", "Q6")):
    p = os.path.join(base, "answers", "raw", cid + ".md")
    if not os.path.exists(p):
        continue
    t = open(p, encoding="utf-8").read()
    hits = [m.group(0) for m in PAT.finditer(t)]
    print("  %s: %s | first line: %s" % (cid, hits or "none", t.strip().split("\n")[0][:40]))

print("== stage / division words in the debate answers ==")
W = ["开篇", "立论", "攻辩", "质询", "自由辩论", "总结", "分工", "一辩", "二辩", "三辩", "四辩", "排阵"]
for a in "ABC":
    for q in ("Q3", "Q4"):
        for r in (1, 2):
            cid = "%s_%s_r%d" % (q, a, r)
            p = os.path.join(base, "answers", "raw", cid + ".md")
            if not os.path.exists(p):
                continue
            t = open(p, encoding="utf-8").read()
            print("  %s: %s" % (cid, " ".join("%s×%d" % (w, t.count(w)) for w in W if t.count(w))))

print("== the three quotes the check did not match ==")
corpus = ""
for path in glob.glob(os.path.join(corpus_dir, "*.txt")):
    corpus += open(path, encoding="utf-8").read()
norm = lambda s: re.sub(r"[\s，。、；：？！“”‘’「」『』（）《》—…·,.;:?!\-\"'()\[\]〔〕\[\]p\d]", "", s)
c = norm(re.sub(r"\[p\d+\]|〔略〕", "", corpus))
for cid, needle in (("Q2_C_r2", "骂得对的"), ("Q5_C_r1", "你要有知识"), ("Q6_C_r1", "这里就发生一个问题")):
    t = open(os.path.join(base, "answers", "raw", cid + ".md"), encoding="utf-8").read()
    i = t.find(needle)
    seg = t[max(0, i - 2):i + 130]
    print("  [%s] answer: %s" % (cid, seg.replace("\n", "⏎")))
    # check each run of characters inside quotes, split on ellipses, ignoring where a nested quote mark cut it
    for piece in re.split(r"……|\.\.\.", seg):
        piece = re.sub(r"^[^「]*」, ", "", piece)
        core = norm(re.sub(r"[——]*《[^》]*》（?\d{4}?）?.*$", "", piece))
        if len(core) >= 8:
            print("      piece %r verbatim: %s" % (core[:30], core in c))
