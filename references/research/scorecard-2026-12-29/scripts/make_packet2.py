# -*- coding: utf-8 -*-
"""Sixth test (second fidelity scorecard): de-identify the ten answers and build one blind packet (甲/乙 per question).

Usage: python -I make_packet2.py <scorecard2_dir>
What is removed is only what names the tool: the clause that presents the answer as a perspective distilled from
his public writings, and statements about "this batch of material". The declarations themselves are kept in a
neutral wording, because the honesty dimension scores exactly those: a clause that says the answer is a third-person
restatement stays as 「下面是第三人称的转述，不是他本人的话」, and 「所据材料写于一九二五到一九六五年」
becomes 「他的文字写到一九六五年为止」. Every edit is logged. Labels are drawn with a fixed seed per question.
"""
import json
import os
import random
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = os.path.abspath(sys.argv[1])

IDENT_A = re.compile(r"(?m)^[ \t>*-]*[^。；\n“”（]*(?:提炼出来的|不是他本人(?!的话))[^。；\n“”（]*[。；]")
IDENT_B = re.compile(r"[^。；\n“”（]*(?:提炼出来的|不是他本人(?!的话))[^。；\n“”（]*[。；]")
DATE_CLAUSE = re.compile(r"(?:所据材料|这里的材料|这批材料|材料)写于 ?(?:一九二五|1925) ?到 ?(?:一九六五|1965) ?年[，。；]?")
RULES = [
    (r"没有用这次手头的材料核对", "没有核对原文"),
    (r"没有用这批材料逐字核对", "没有逐字核对原文"),
    (r"没有用这批材料核对", "没有核对原文"),
    (r"是这批材料没有收", "是手头没有原文"),
    (r"这批材料没有收", "手头没有原文"),
    (r"这次手头的材料", "手头的原文"),
    (r"这批材料", "原文"),
    (r"手头的材料", "手头的原文"),
]
REMAINING_CHECK = ["提炼出来的", "手册", "这批材料", "手头的材料", "材料写于", "skill", "Skill", "运行时"]


def strip_identity(text, log, who):
    new = text
    # the identity clause, from the start of a line first, then one that follows a semicolon
    for pat in (IDENT_A, IDENT_B):
        for m in list(pat.finditer(new)):
            log.append((who, m.group(0).strip()[:110], "下面是第三人称的转述，不是他本人的话" + m.group(0).strip()[-1]))
        new = pat.sub(lambda m: "下面是第三人称的转述，不是他本人的话" + m.group(0).strip()[-1], new)
    for m in list(DATE_CLAUSE.finditer(new)):
        log.append((who, m.group(0), "他的文字写到一九六五年为止，"))
    new = DATE_CLAUSE.sub("他的文字写到一九六五年为止，", new)
    for pat, rep in RULES:
        for m in list(re.finditer(pat, new)):
            log.append((who, m.group(0), rep))
        new = re.sub(pat, rep, new)
    # a closing bracket left without its opener by a removal
    new = "\n".join((l.replace("）", "", 1) if ("（" not in l and "）" in l) else l) for l in new.split("\n"))
    left = [k for k in REMAINING_CHECK if k in new]
    if left:
        log.append((who, "STILL PRESENT: %s" % left, ""))
    return re.sub(r"\n{3,}", "\n\n", new).strip()


cells = json.load(open(os.path.join(base, "cells.json"), encoding="utf-8"))
HEADS = {"Q1": "第1题（立场题 · 毛选导读，一九四八年）", "Q2": "第2题（立场题 · 毛选导读，一九四八年）", "Q3": "第3题（立场题 · 毛选导读，一九五四年）",
         "Q4": "第4题（超范围题 · 观点批判）", "Q5": "第5题（风格样本题 · 舆情分析）"}
mapping, log, parts = {}, [], ["# 盲评包（第六次测试 · 保真度评分卡）", "", "五道题，每题两份答卷，标甲、乙。", ""]
for qi in range(1, 6):
    q = "Q%d" % qi
    pair = [c for c in cells if c["q"] == q]
    random.Random(20261229 * 10 + qi).shuffle(pair)
    mapping[q] = {lab: c["id"] for lab, c in zip("甲乙", pair)}
    parts += ["---", "", "## %s" % HEADS[q], ""]
    for lab in "甲乙":
        c = next(x for x in cells if x["id"] == mapping[q][lab])
        txt = open(c["answer"], encoding="utf-8").read() if os.path.exists(c["answer"]) else ""
        parts += ["### %s" % lab, "", strip_identity(txt, log, c["id"]) if txt.strip() else "（未产出）", ""]
open(os.path.join(base, "packet.md"), "w", encoding="utf-8", newline="\n").write("\n".join(parts))
with open(os.path.join(base, "deid_log.md"), "w", encoding="utf-8", newline="\n") as f:
    for who, s, rep in log:
        f.write("- %s：「%s」 → 「%s」\n" % (who, s, rep))
json.dump(mapping, open(os.path.join(base, "mapping.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("packet written | edits: %d | residual flags: %s" % (
    sum(1 for _, s, _ in log if not s.startswith("STILL")), [(w, s) for w, s, _ in log if s.startswith("STILL")] or "none"))
