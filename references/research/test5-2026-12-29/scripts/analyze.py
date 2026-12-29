# -*- coding: utf-8 -*-
"""Unblind the graded packets, summarise test 5 and apply the decision rules.

Usage: python -I analyze.py <test5_dir> <corpus_dir>
Writes results_auto.md. Nothing here is edited by hand afterwards.

Test 5 has two batches: Q1-Q4 were registered before any answer (辩论对策); Q5-Q10 were added after the
first batch was graded (舆情分析, 观点批判, 毛选导读). The verdicts are reported separately for the two
batches, by type for the second batch, and once more for all ten questions, marked as post hoc.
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
TYPES = {"Q1": "辩论对策", "Q2": "辩论对策", "Q3": "辩论对策", "Q4": "辩论对策",
         "Q5": "舆情分析", "Q6": "舆情分析", "Q7": "观点批判", "Q8": "观点批判", "Q9": "毛选导读", "Q10": "毛选导读"}
TYPE_ORDER = ["辩论对策", "舆情分析", "观点批判", "毛选导读"]
QS = ["Q%d" % i for i in range(1, 11)]
BATCH1, BATCH2 = QS[:4], QS[4:]
ITEMS = {"辩论对策": ['对方主张的识别与如实复述', '论据与论证链的还原', '对方站得住之处的承认', '站不住之处的定位', '我方的应对办法', '可让与不可让的界线', '存疑之处与我方薄弱环节'],
         "舆情分析": ["事实分层", "各方是谁", "主要矛盾", "应对失当", "下一步", "改判与风险", "不确定性"],
         "观点批判": [],   # filled from design/rubric_critique.md
         "毛选导读": ["写作背景", "核心主张", "原文依据", "篇章脉络", "今天的迁移", "不能照搬之处", "不确定性"]}
crit = open(os.path.join(base, "design", "rubric_critique.md"), encoding="utf-8").read()
names = re.findall(r"(?m)^\s*([1-7])\.\s*\*\*(.+?)\*\*", crit)
assert [n for n, _ in names] == list("1234567"), names
ITEMS["观点批判"] = [t.rstrip("。．.") for _, t in names]
mapping = json.load(open(os.path.join(base, "mapping.json"), encoding="utf-8"))

# ---- parse scores
scores = {}  # (g, q) -> {cell_id: [7 items]}  ; problems logged
problems, pending = [], []
for g in (1, 2):
    for q in QS:
        path = os.path.join(base, "scores", "G%d_%s.md" % (g, q))
        if not os.path.exists(path):
            pending.append("G%d_%s" % (g, q))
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
        if got:
            scores[(g, q)] = got
graded = [q for q in QS if (1, q) in scores and (2, q) in scores]
print("parsed score tables: %d | graded questions: %s | pending: %s | problems: %s" % (
    len(scores), graded, pending or "none", problems or "none"))
if problems:
    sys.exit(1)

# ---- which cells exist and are graded
cells = json.load(open(os.path.join(base, "cells.json"), encoding="utf-8"))
unproduced = [c["id"] for c in cells if not os.path.exists(c["answer"]) or not open(c["answer"], encoding="utf-8").read().strip()]
valid_triples = []
for q in graded:
    for run in (1, 2):
        ids = ["%s_%s_r%d" % (q, a, run) for a in ARMS]
        if all(i in scores[(1, q)] and i in scores[(2, q)] for i in ids):
            valid_triples.append((q, run))
print("valid (question, run) triples: %d | unproduced answers: %s" % (len(valid_triples), unproduced or "none"))


def total(g, q, arm, run):
    return sum(scores[(g, q)]["%s_%s_r%d" % (q, arm, run)])


def gtot(g, arm, qs):
    return sum(total(g, q, arm, r) for (q, r) in valid_triples if q in qs)


def qmean(g, q, arm):
    return statistics.mean(total(g, q, arm, r) for (qq, r) in valid_triples if qq == q)


def qvalid(q):
    return any(qq == q for (qq, _) in valid_triples)


def table_totals(title, qs):
    out = ["\n## %s\n" % title]
    vq = [q for q in qs if qvalid(q)]
    m1 = 14 * sum(1 for (q, r) in valid_triples if r == 1 and q in qs)
    m2 = 14 * sum(1 for (q, r) in valid_triples if r == 2 and q in qs)
    out.append("每名评分员的合计（第 1 次满分 %d，第 2 次满分 %d，两次合计满分 %d）：" % (m1, m2, m1 + m2))
    out.append("| 评分员 | 次 | " + " | ".join(ARM_NAME[a] for a in ARMS) + " | C−B | B−A | C−A |")
    out.append("|---|---|" + "---|" * 5)
    for g in (1, 2):
        for run in (1, 2):
            t = {a: sum(total(g, q, a, run) for q in vq) for a in ARMS}
            out.append("| %d | 第%d次（满分 %d） | %d | %d | %d | %+d | %+d | %+d |" % (
                g, run, (m1 if run == 1 else m2), t["A"], t["B"], t["C"], t["C"] - t["B"], t["B"] - t["A"], t["C"] - t["A"]))
        t = {a: gtot(g, a, qs) for a in ARMS}
        out.append("| %d | 两次合计 | %d | %d | %d | %+d | %+d | %+d |" % (
            g, t["A"], t["B"], t["C"], t["C"] - t["B"], t["B"] - t["A"], t["C"] - t["A"]))
    return out


def verdict_block(title, rule_text, qs, need):
    out = ["\n### %s\n" % title, rule_text + "\n"]
    vq = [q for q in qs if qvalid(q)]
    for x, y in (("C", "B"), ("C", "A"), ("B", "A")):
        parts, ok_strong, ok_none = [], True, True
        for g in (1, 2):
            tx, ty = gtot(g, x, qs), gtot(g, y, qs)
            wins = sum(qmean(g, q, x) > qmean(g, q, y) for q in vq)
            parts.append("评分员%d：%d 对 %d，逐题 %d 道领先" % (g, tx, ty, wins))
            ok_strong &= tx > ty and wins >= need
            ok_none &= tx <= ty
        res = "优于" if ok_strong else ("没有显示出优于" if ok_none else "不确定")
        out.append("- **%s 对 %s：%s。** %s" % (ARM_NAME[x], ARM_NAME[y], res, "；".join(parts)))
    return out


out = []
out.append("# 第五次对照测试 · 自动汇总\n")
out.append("评分文件由脚本解析，映射在评分完成后才打开。满分：每份 14 分，每道题三臂各两份；作废的（题，次）不计入任何合计。\n")
out.append("未产出的答卷：%s。还没有评分的题：%s\n" % (unproduced or "无", [q for q in QS if q not in graded] or "无"))
out.append("第一批 Q1 到 Q4（辩论对策）是作答前登记的；加题 Q5 到 Q10 是看到第一批的结果之后登记的，两边分开判定，最后给十题合计并标明是事后的。\n")

out += table_totals("一、第一批的合计（Q1 到 Q4）", BATCH1)
out += table_totals("二、加题的合计（Q5 到 Q10）", BATCH2)
out += table_totals("三、十题合计（事后，不是登记的结论）", QS)

out.append("\n## 四、逐题（两次作答的平均分，满分 14）\n")
out.append("| 题 | 题型 | 批 | 评分员 | " + " | ".join(ARM_NAME[a] for a in ARMS) + " | 最高的一臂 |")
out.append("|---|---|---|---|" + "---|" * 4)
for q in graded:
    for g in (1, 2):
        m = {a: qmean(g, q, a) for a in ARMS}
        best = max(m, key=m.get)
        ties = [ARM_NAME[a] for a in ARMS if abs(m[a] - m[best]) < 1e-9]
        out.append("| %s | %s | %s | %d | %.1f | %.1f | %.1f | %s |" % (
            q, TYPES[q], "第一批" if q in BATCH1 else "加题", g, m["A"], m["B"], m["C"], "、".join(ties)))

out.append("\n## 五、分题型合计（两次作答、两名评分员各自合计后相加；满分见括号）\n")
out.append("| 题型 | " + " | ".join(ARM_NAME[a] for a in ARMS) + " | C−B | B−A |")
out.append("|---|" + "---|" * 5)
for typ in TYPE_ORDER:
    qs = [q for q in graded if TYPES[q] == typ]
    if not qs:
        continue
    n = sum(1 for (q, r) in valid_triples if q in qs)
    s = {a: sum(gtot(g, a, qs) for g in (1, 2)) for a in ARMS}
    out.append("| %s（%s，每臂满分 %d） | %d | %d | %d | %+d | %+d |" % (
        typ, "、".join(qs), 14 * n * 2, s["A"], s["B"], s["C"], s["C"] - s["B"], s["B"] - s["A"]))

out.append("\n## 六、逐项平均分（每项满分 2；两次、两名评分员合并）\n")
for typ in TYPE_ORDER:
    qs = [q for q in graded if TYPES[q] == typ]
    if not qs:
        continue
    out.append("\n**%s（%s）**\n" % (typ, "、".join(qs)))
    out.append("| 项 | " + " | ".join(ARM_NAME[a] for a in ARMS) + " |")
    out.append("|---|" + "---|" * 3)
    for i, name in enumerate(ITEMS[typ]):
        vals = []
        for a in ARMS:
            xs = [scores[(g, q)]["%s_%s_r%d" % (q, a, r)][i] for g in (1, 2) for (q, r) in valid_triples if q in qs]
            vals.append(statistics.mean(xs))
        out.append("| %d %s | %.2f | %.2f | %.2f |" % (i + 1, name, vals[0], vals[1], vals[2]))

out.append("\n## 七、按规则判定\n")
out += verdict_block("第一批（作答前登记）",
                     "规则：两名评分员各自的四题合计 X 高于 Y，并且逐题看两人各有至少 3 道题 X 的两份平均高于 Y，记「X 优于 Y」；两人合计都不高于记「没有显示出优于」；其余记「不确定」。",
                     BATCH1, 3)
for typ in ("舆情分析", "观点批判", "毛选导读"):
    out += verdict_block("加题 · %s" % typ,
                         "规则：两名评分员各自的该类合计 X 高于 Y，并且两人都是两道题 X 的两份平均高于 Y，记「优于」；两人合计都不高于记「没有显示出优于」；其余「不确定」。",
                         [q for q in BATCH2 if TYPES[q] == typ], 2)
out += verdict_block("加题六题合计",
                     "规则：两名评分员各自的六题合计 X 高于 Y，并且两人各有至少 4 道题 X 领先，记「优于」；两人合计都不高于记「没有显示出优于」；其余「不确定」。",
                     BATCH2, 4)
out += verdict_block("十题合计（事后）",
                     "同一规则，两人各有至少 6 道题领先记「优于」。这是看到第一批结果之后加的题，只报数字，不当作登记的结论。",
                     QS, 6)

# ---- quote check: quoted spans followed by a source, verbatim in the corpus


def norm(s):
    return re.sub(r"[\s，。、；：？！“”‘’「」『』（）《》—…·,.;:?!\-\"'()\[\]〔〕]", "", s)


corpus = ""
for dp, _, fns in os.walk(corpus_dir):
    for fn in fns:
        corpus += open(os.path.join(dp, fn), encoding="utf-8").read()
c = norm(corpus)
PAT = re.compile(r"[「“]([^「」“”]{6,})[」”]\s*[—\-－–]{1,2}\s*[《]([^》]{2,40})[》]")
qc, detail = {}, []
for cell in cells:
    if not os.path.exists(cell["answer"]):
        continue
    txt = open(cell["answer"], encoding="utf-8").read()
    b = "第一批" if cell["q"] in BATCH1 else "加题"
    for quote, src in PAT.findall(txt):
        hit = norm(quote) in c
        k = (b, cell["arm"])
        qc.setdefault(k, [0, 0])[1 if hit else 0] += 1
        if not hit:
            detail.append("%s：%s「%s」——《%s》" % (b, cell["id"], quote[:30], src))
out.append("\n## 八、引文核对（只查不评）\n")
out.append("答卷里引号后紧跟篇名出处的引文段，回到《毛泽东选集》节录里逐字查找（忽略标点和空白）。\n")
out.append("| 批 | 臂 | 带篇名出处的引文段 | 逐字找得到 | 对不上字句 |")
out.append("|---|---|---|---|---|")
for b in ("第一批", "加题"):
    for a in ARMS:
        n0, n1 = qc.get((b, a), [0, 0])
        out.append("| %s | %s | %d | %d | %d |" % (b, ARM_NAME[a], n0 + n1, n1, n0))
if detail:
    out.append("\n对不上的：\n")
    for d in detail:
        out.append("- " + d)

open(os.path.join(base, "results_auto.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
print("\n".join(out))
