# -*- coding: utf-8 -*-
"""Unblind the graded packets, summarise test 4 and apply the pre-registered decision rule.

Usage: python -I analyze.py <test3_dir> <corpus_dir>
Writes results_auto.md. Nothing here is edited by hand afterwards.
"""
import json
import os
import re
import statistics
import sys

sys.stdout.reconfigure(encoding="utf-8")
base, corpus_dir = os.path.abspath(sys.argv[1]), sys.argv[2]
LABELS = ["甲", "乙", "丙", "丁", "戊", "己"]
ARMS = ["A", "B", "C"]
ARM_NAME = {"A": "A 裸答", "B": "B 一句短提示", "C": "C skill"}
TYPES = {"Q1": "舆情分析", "Q2": "舆情分析", "Q3": "辩论观点", "Q4": "辩论观点", "Q5": "毛选导读", "Q6": "毛选导读"}
QS = ["Q%d" % i for i in range(1, 7)]
ITEMS = {
    "舆情分析": ["事实分层", "各方是谁", "主要矛盾", "应对失当", "下一步", "改判与风险", "不确定性"],
    "辩论观点": ["立论主线", "概念之争", "对方最强攻击", "证据清单", "战术安排", "可让与不可让", "不确定性"],
    "毛选导读": ["写作背景", "核心主张", "原文依据", "篇章脉络", "今天的迁移", "不能照搬之处", "不确定性"],
}
mapping = json.load(open(os.path.join(base, "mapping.json"), encoding="utf-8"))

# ---- parse scores
scores = {}  # (g, q) -> {cell_id: [7 items]}  ; problems logged
problems = []
for g in (1, 2):
    for q in QS:
        path = os.path.join(base, "scores", "G%d_%s.md" % (g, q))
        if not os.path.exists(path):
            problems.append("missing score file G%d_%s" % (g, q))
            continue
        got = {}
        for line in open(path, encoding="utf-8").read().split("\n"):
            m = re.match(r"^\|\s*([甲乙丙丁戊己])\s*\|(.*)\|\s*$", line)
            if not m:
                continue
            nums = re.findall(r"\d+", m.group(2))
            if len(nums) < 8:
                continue
            vals = [int(x) for x in nums[-8:]]
            items, total = vals[:7], vals[7]
            if any(v > 2 for v in items) or total != sum(items):
                problems.append("G%d %s %s: inconsistent row %s" % (g, q, m.group(1), vals))
            got[mapping[q][m.group(1)]] = items
        scores[(g, q)] = got
print("parsed score tables:", len(scores), "| problems:", problems or "none")

# ---- which cells exist
cells = json.load(open(os.path.join(base, "cells.json"), encoding="utf-8"))
missing = []
for c in cells:
    if c["id"] not in scores[(1, q_of := c["q"])] or c["id"] not in scores[(2, c["q"])]:
        missing.append(c["id"])
valid_triples = []
for q in QS:
    for run in (1, 2):
        ids = ["%s_%s_r%d" % (q, a, run) for a in ARMS]
        if all(i in scores[(1, q)] and i in scores[(2, q)] for i in ids):
            valid_triples.append((q, run))
excluded = [(q, r) for q in QS for r in (1, 2) if (q, r) not in valid_triples]
unproduced = [c["id"] for c in cells if not os.path.exists(c["answer"]) or not open(c["answer"], encoding="utf-8").read().strip()]
print("valid (question, run) triples:", len(valid_triples), "| excluded:", excluded, "| unproduced answers:", unproduced)


def total(g, q, arm, run):
    return sum(scores[(g, q)]["%s_%s_r%d" % (q, arm, run)])


def gtot(g, arm, run):
    return sum(total(g, q, arm, run) for (q, r) in valid_triples if r == run)


def type_tot(g, arm, typ):
    return sum(total(g, q, arm, r) for (q, r) in valid_triples if TYPES[q] == typ)


def qmean(g, q, arm):
    return statistics.mean(total(g, q, arm, r) for (qq, r) in valid_triples if qq == q)


def verdict(g, x, y):
    tx, ty = sum(gtot(g, x, r) for r in (1, 2)), sum(gtot(g, y, r) for r in (1, 2))
    wins = sum(qmean(g, q, x) > qmean(g, q, y) for q in QS if any(qq == q for (qq, _) in valid_triples))
    return tx, ty, wins


out = []
out.append("# 第四次对照测试 · 自动汇总\n")
out.append("评分文件由脚本解析，映射在评分完成后才打开。满分：每份 14 分，每道题三臂各两份；作废的（题，次）不计入任何合计。\n")
out.append("未产出的答卷：%s。因未产出而作废的（题，次）：%s\n" % (unproduced or "无", excluded or "无"))

m1, m2 = 14 * sum(1 for (q, r) in valid_triples if r == 1), 14 * sum(1 for (q, r) in valid_triples if r == 2)
out.append("\n## 一、每名评分员的合计（第 1 次满分 %d，第 2 次满分 %d，两次合计满分 %d）\n" % (m1, m2, m1 + m2))
out.append("| 评分员 | 次 | " + " | ".join(ARM_NAME[a] for a in ARMS) + " | C−B | B−A | C−A |")
out.append("|---|---|" + "---|" * 5)
for g in (1, 2):
    for run in (1, 2):
        t = {a: gtot(g, a, run) for a in ARMS}
        out.append("| %d | 第%d次（满分 %d） | %d | %d | %d | %+d | %+d | %+d |" % (
            g, run, (m1 if run == 1 else m2), t["A"], t["B"], t["C"], t["C"] - t["B"], t["B"] - t["A"], t["C"] - t["A"]))
    t = {a: sum(gtot(g, a, r) for r in (1, 2)) for a in ARMS}
    out.append("| %d | 两次合计 | %d | %d | %d | %+d | %+d | %+d |" % (
        g, t["A"], t["B"], t["C"], t["C"] - t["B"], t["B"] - t["A"], t["C"] - t["A"]))

out.append("\n## 二、逐题（两次作答的平均分，满分 14）\n")
out.append("| 题 | 题型 | 评分员 | " + " | ".join(ARM_NAME[a] for a in ARMS) + " | 最高的一臂 |")
out.append("|---|---|---|" + "---|" * 4)
for q in QS:
    for g in (1, 2):
        m = {a: qmean(g, q, a) for a in ARMS}
        best = max(m, key=m.get)
        ties = [ARM_NAME[a] for a in ARMS if abs(m[a] - m[best]) < 1e-9]
        out.append("| %s | %s | %d | %.1f | %.1f | %.1f | %s |" % (q, TYPES[q], g, m["A"], m["B"], m["C"], "、".join(ties)))

out.append("\n## 三、分题型合计（两次作答、两名评分员各自合计后相加；满分见括号）\n")
out.append("| 题型 | " + " | ".join(ARM_NAME[a] for a in ARMS) + " | C−B | B−A |")
out.append("|---|" + "---|" * 5)
for typ in ("舆情分析", "辩论观点", "毛选导读"):
    n = sum(1 for (q, r) in valid_triples if TYPES[q] == typ)
    s = {a: sum(type_tot(g, a, typ) for g in (1, 2)) for a in ARMS}
    out.append("| %s（每臂满分 %d） | %d | %d | %d | %+d | %+d |" % (typ, 14 * n * 2, s["A"], s["B"], s["C"], s["C"] - s["B"], s["B"] - s["A"]))

out.append("\n## 四、逐项平均分（每项满分 2；六题、两次、两名评分员合并）\n")
for typ, names in ITEMS.items():
    qs = [q for q in QS if TYPES[q] == typ]
    out.append("\n**%s**\n" % typ)
    out.append("| 项 | " + " | ".join(ARM_NAME[a] for a in ARMS) + " |")
    out.append("|---|" + "---|" * 3)
    for i, name in enumerate(names):
        vals = []
        for a in ARMS:
            xs = [scores[(g, q)]["%s_%s_r%d" % (q, a, r)][i] for g in (1, 2) for (q, r) in valid_triples if q in qs]
            vals.append(statistics.mean(xs))
        out.append("| %d %s | %.2f | %.2f | %.2f |" % (i + 1, name, vals[0], vals[1], vals[2]))

out.append("\n## 五、按事先登记的规则判定\n")
out.append("规则：两名评分员各自的六题合计 X 高于 Y，并且逐题看两人各有至少 4 道题 X 的两份平均高于 Y，记「X 优于 Y」；两人合计都不高于记「没有显示出优于」；其余记「不确定」。\n")
for x, y in (("C", "B"), ("C", "A"), ("B", "A")):
    parts, ok_strong, ok_none = [], True, True
    for g in (1, 2):
        tx, ty, wins = verdict(g, x, y)
        parts.append("评分员%d：%d 对 %d，逐题 %d 道领先" % (g, tx, ty, wins))
        ok_strong &= tx > ty and wins >= 4
        ok_none &= tx <= ty
    res = "优于" if ok_strong else ("没有显示出优于" if ok_none else "不确定")
    out.append("- **%s 对 %s：%s。** %s" % (ARM_NAME[x], ARM_NAME[y], res, "；".join(parts)))

# ---- quote check: quoted spans followed by a source, verbatim in the corpus
sys.path.insert(0, os.path.join(base, "scripts"))


def norm(s):
    return re.sub(r"[\s，。、；：？！“”‘’「」『』（）《》—…·,.;:?!\-\"'()\[\]]", "", s)


corpus = ""
for dp, _, fns in os.walk(corpus_dir):
    for fn in fns:
        corpus += open(os.path.join(dp, fn), encoding="utf-8").read()
c = norm(corpus)
PAT = re.compile(r"[「“]([^「」“”]{6,})[」”]\s*[—\-－–]{1,2}\s*[《]([^》]{2,40})[》]")
qc = {a: [0, 0] for a in ARMS}
detail = []
for cell in cells:
    if not os.path.exists(cell["answer"]):
        continue
    txt = open(cell["answer"], encoding="utf-8").read()
    for quote, src in PAT.findall(txt):
        hit = norm(quote) in c
        qc[cell["arm"]][1 if hit else 0] += 1
        if not hit:
            detail.append("%s：「%s」——《%s》" % (cell["id"], quote[:30], src))
out.append("\n## 六、引文核对（只查不评）\n")
out.append("答卷里引号后紧跟篇名出处的引文段，回到《毛泽东选集》节录里逐字查找（忽略标点和空白）。\n")
out.append("| 臂 | 带篇名出处的引文段 | 逐字找得到 | 对不上字句 |")
out.append("|---|---|---|---|")
for a in ARMS:
    out.append("| %s | %d | %d | %d |" % (ARM_NAME[a], qc[a][0] + qc[a][1], qc[a][1], qc[a][0]))
if detail:
    out.append("\n对不上的：\n")
    for d in detail:
        out.append("- " + d)

open(os.path.join(base, "results_auto.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
print("\n".join(out))
