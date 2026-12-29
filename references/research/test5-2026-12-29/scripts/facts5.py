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
QS = ["Q%d" % i for i in range(1, 5)]
ITEMS = ["对方主张的识别与如实复述", "论据与论证链的还原", "对方站得住之处的承认", "站不住之处的定位",
         "我方的应对办法", "可让与不可让的界线", "存疑之处与我方薄弱环节"]
tot, items = {}, {}
for g in (1, 2):
    for q in QS:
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
    den = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return num / den if den else float("nan")


print("== inter-rater ==")
per = [(q, tot[(1, q, mapping[q][l])], tot[(2, q, mapping[q][l])]) for q in QS for l in "甲乙丙丁戊己" if (1, q, mapping[q][l]) in tot]
d = [abs(x - y) for _, x, y in per]
print("answers scored by both: %d | mean |G1-G2| %.2f | median %.1f | max %d | sums %d vs %d (max %d)" % (
    len(d), statistics.mean(d), statistics.median(d), max(d), sum(x for _, x, _ in per), sum(y for _, _, y in per), 14 * len(d)))
for q in QS:
    xs = [x for qq, x, _ in per if qq == q]
    ys = [y for qq, _, y in per if qq == q]
    print("  %s spearman %.2f" % (q, spearman(xs, ys)))

print("== per item, mean over 2 graders x 2 runs x 4 questions ==")
for i, name in enumerate(ITEMS):
    row = []
    for a in "ABC":
        xs = [items[k][i] for k in items if cells[k[2]]["arm"] == a]
        row.append("%s %.2f" % (a, statistics.mean(xs)))
    print("  %d. %s: %s" % (i + 1, name, " | ".join(row)))

print("== per question and arm, both graders, both runs (max 56) ==")
for q in QS:
    for a in "ABC":
        xs = [tot[(g, q, cid)] for g in (1, 2) for cid in cells if cells[cid]["q"] == q and cells[cid]["arm"] == a]
        print("  %s %s: %s = %d" % (q, a, xs, sum(xs)))

print("== length (characters, whitespace removed) ==")
for a in "ABC":
    L = [len(re.sub(r"\s", "", open(os.path.join(base, "answers", "raw", cid + ".md"), encoding="utf-8").read()))
         for cid, c in cells.items() if c["arm"] == a and os.path.exists(os.path.join(base, "answers", "raw", cid + ".md"))]
    print("  %s: mean %.0f, min %d, max %d (n=%d)" % (a, statistics.mean(L), min(L), max(L), len(L)))

print("== stage / division words in the answers (the questions asked for 辩论对策 only) ==")
W = ["开篇", "立论", "攻辩", "质询", "自由辩论", "总结陈词", "分工", "一辩", "二辩", "三辩", "四辩", "排阵"]
for a in "ABC":
    for cid in sorted(c["id"] for c in cells.values() if c["arm"] == a):
        p = os.path.join(base, "answers", "raw", cid + ".md")
        if not os.path.exists(p):
            continue
        t = open(p, encoding="utf-8").read()
        print("  %s: %s" % (cid, " ".join("%s×%d" % (w, t.count(w)) for w in W if t.count(w)) or "-"))

print("== first person as him (the prompt asked for third person) ==")
PAT = re.compile(r"我(当年|写|在赣|那年|提出|主张)|我这篇|同志们[:：]|我率|我们红军")
for cid in sorted(cells):
    p = os.path.join(base, "answers", "raw", cid + ".md")
    if not os.path.exists(p):
        continue
    t = open(p, encoding="utf-8").read()
    hits = [m.group(0) for m in PAT.finditer(t)]
    if hits:
        print("  %s: %s" % (cid, hits))
print("  (answers without a hit are not listed)")
