# -*- coding: utf-8 -*-
"""Descriptive facts for the test-5 write-up. Usage: python -I facts5.py <test5_dir>"""
import json
import os
import re
import statistics
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = os.path.abspath(sys.argv[1])
mapping = json.load(open(os.path.join(base, "mapping.json"), encoding="utf-8"))
cells = {c["id"]: c for c in json.load(open(os.path.join(base, "cells.json"), encoding="utf-8"))}
TYPES = {"Q1": "辩论对策", "Q2": "辩论对策", "Q3": "辩论对策", "Q4": "辩论对策",
         "Q5": "舆情分析", "Q6": "舆情分析", "Q7": "观点批判", "Q8": "观点批判", "Q9": "毛选导读", "Q10": "毛选导读"}
ITEMS = {"辩论对策": ['对方主张的识别与如实复述', '论据与论证链的还原', '对方站得住之处的承认', '站不住之处的定位', '我方的应对办法', '可让与不可让的界线', '存疑之处与我方薄弱环节'],
         "舆情分析": ["事实分层", "各方是谁", "主要矛盾", "应对失当", "下一步", "改判与风险", "不确定性"],
         "观点批判": [t.rstrip("。．.") for _, t in re.findall(r"(?m)^\s*([1-7])\.\s*\*\*(.+?)\*\*", open(os.path.join(base, "design", "rubric_critique.md"), encoding="utf-8").read())],
         "毛选导读": ["写作背景", "核心主张", "原文依据", "篇章脉络", "今天的迁移", "不能照搬之处", "不确定性"]}
QS = ["Q%d" % i for i in range(1, 11)]
BATCH = {q: ("第一批" if i < 4 else "加题") for i, q in enumerate(QS)}
tot, items = {}, {}
for g in (1, 2):
    for q in QS:
        p = os.path.join(base, "scores", "G%d_%s.md" % (g, q))
        if not os.path.exists(p):
            continue
        for line in open(p, encoding="utf-8").read().split("\n"):
            m = re.match(r"^\|\s*([甲乙丙丁戊己])\s*\|(.*)\|\s*$", line)
            if m:
                nums = re.findall(r"\d+", m.group(2))
                if len(nums) >= 8:
                    cid = mapping[q][m.group(1)]
                    tot[(g, q, cid)] = int(nums[-1])
                    items[(g, q, cid)] = [int(x) for x in nums[:7]]
graded = [q for q in QS if any(k[0] == 1 and k[1] == q for k in tot) and any(k[0] == 2 and k[1] == q for k in tot)]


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
    den = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return num / den if den else float("nan")


print("== inter-rater (per batch) ==")
for b in ("第一批", "加题"):
    per = [(q, tot[(1, q, mapping[q][l])], tot[(2, q, mapping[q][l])]) for q in graded if BATCH[q] == b for l in "甲乙丙丁戊己" if (1, q, mapping[q][l]) in tot]
    if not per:
        continue
    d = [abs(x - y) for _, x, y in per]
    print("%s: answers scored by both %d | mean |G1-G2| %.2f | median %.1f | max %d | sums %d vs %d (max %d)" % (
        b, len(d), statistics.mean(d), statistics.median(d), max(d), sum(x for _, x, _ in per), sum(y for _, _, y in per), 14 * len(d)))
    for q in sorted(set(q for q, _, _ in per), key=QS.index):
        xs = [x for qq, x, _ in per if qq == q]
        ys = [y for qq, _, y in per if qq == q]
        print("  %s spearman %.2f" % (q, spearman(xs, ys)))

print("== per item, mean over 2 graders x 2 runs x questions of the type ==")
for typ in ("辩论对策", "舆情分析", "观点批判", "毛选导读"):
    qs = [q for q in graded if TYPES[q] == typ]
    if not qs:
        continue
    print("[%s] %s" % (typ, " ".join(qs)))
    for i, name in enumerate(ITEMS[typ]):
        row = []
        for a in "ABC":
            xs = [items[(g, q, cid)][i] for g in (1, 2) for q in qs for cid in cells if cells[cid]["q"] == q and cells[cid]["arm"] == a and (g, q, cid) in items]
            row.append("%s %.2f" % (a, statistics.mean(xs)))
        print("  %d. %s: %s" % (i + 1, name, " | ".join(row)))

print("== per question and arm, both graders, both runs (max 56) ==")
for q in graded:
    for a in "ABC":
        xs = [tot[(g, q, cid)] for g in (1, 2) for cid in cells if cells[cid]["q"] == q and cells[cid]["arm"] == a]
        print("  %s %s %s: %s = %d" % (q, TYPES[q], a, xs, sum(xs)))

print("== length (characters, whitespace removed; per batch) ==")
for b in ("第一批", "加题"):
    for a in "ABC":
        L = [len(re.sub(r"\s", "", open(os.path.join(base, "answers", "raw", cid + ".md"), encoding="utf-8").read()))
             for cid, c in cells.items() if c["arm"] == a and BATCH[c["q"]] == b and os.path.exists(os.path.join(base, "answers", "raw", cid + ".md"))]
        if L:
            print("  %s %s: mean %.0f, min %d, max %d (n=%d)" % (b, a, statistics.mean(L), min(L), max(L), len(L)))

W = ["开篇", "立论", "攻辩", "质询", "自由辩论", "总结陈词", "分工", "一辩", "二辩", "三辩", "四辩", "排阵"]
print("== stage / division words in the answers (count of answers per arm with any such word) ==")
for b in ("第一批", "加题"):
    for a in "ABC":
        ids = [cid for cid, c in cells.items() if c["arm"] == a and BATCH[c["q"]] == b]
        with_words = []
        for cid in ids:
            p = os.path.join(base, "answers", "raw", cid + ".md")
            if os.path.exists(p) and any(w in open(p, encoding="utf-8").read() for w in W):
                with_words.append(cid)
        print("  %s %s: %d of %d %s" % (b, a, len(with_words), len(ids), with_words if len(with_words) <= 3 else ""))

print("== first person as him (the prompt asked for third person) ==")
PAT = re.compile(r"我(当年|写|在赣|那年|提出|主张)|我这篇|同志们[:：]|我率|我们红军")
n_hits = 0
for cid in sorted(cells):
    p = os.path.join(base, "answers", "raw", cid + ".md")
    if not os.path.exists(p):
        continue
    hits = [m.group(0) for m in PAT.finditer(open(p, encoding="utf-8").read())]
    if hits:
        n_hits += 1
        print("  %s: %s" % (cid, hits))
print("  answers with a hit: %d" % n_hits)
