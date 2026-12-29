# -*- coding: utf-8 -*-
"""List every deducted item with the grader's stated reason, per arm. Usage: python -I deductions.py <test3_dir> [arm]"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = os.path.abspath(sys.argv[1])
only = sys.argv[2] if len(sys.argv) > 2 else None
mapping = json.load(open(os.path.join(base, "mapping.json"), encoding="utf-8"))
cells = {c["id"]: c for c in json.load(open(os.path.join(base, "cells.json"), encoding="utf-8"))}
TYPES = {"Q1": "辩论对策", "Q2": "辩论对策", "Q3": "辩论对策", "Q4": "辩论对策",
         "Q5": "舆情分析", "Q6": "舆情分析", "Q7": "观点批判", "Q8": "观点批判", "Q9": "毛选导读", "Q10": "毛选导读"}
ITEMS = {"辩论对策": ['对方主张的识别与如实复述', '论据与论证链的还原', '对方站得住之处的承认', '站不住之处的定位', '我方的应对办法', '可让与不可让的界线', '存疑之处与我方薄弱环节'],
         "舆情分析": ["事实分层", "各方是谁", "主要矛盾", "应对失当", "下一步", "改判与风险", "不确定性"],
         "观点批判": [t.rstrip("。．.") for _, t in re.findall(r"(?m)^\s*([1-7])\.\s*\*\*(.+?)\*\*", open(os.path.join(base, "design", "rubric_critique.md"), encoding="utf-8").read())],
         "毛选导读": ["写作背景", "核心主张", "原文依据", "篇章脉络", "今天的迁移", "不能照搬之处", "不确定性"]}
counts = {}
for g in (1, 2):
    for qi in range(1, 11):
        q = "Q%d" % qi
        if not os.path.exists(os.path.join(base, "scores", "G%d_%s.md" % (g, q))):
            continue
        t = open(os.path.join(base, "scores", "G%d_%s.md" % (g, q)), encoding="utf-8").read()
        # rationale block: "### 甲" then lines "- 3（1 分）：..."
        for lab, block in re.findall(r"(?m)^### ([甲乙丙丁戊己])\s*\n(.*?)(?=^### |\Z)", t, flags=re.S):
            cid = mapping[q][lab]
            arm = cells[cid]["arm"]
            if only and arm != only:
                continue
            for item, score, why in re.findall(r"-\s*(\d)（(\d)\s*分）：(.*)", block):   # graders differ on the space before 分
                if score != "2":
                    counts[(arm, int(item))] = counts.get((arm, int(item)), 0) + 1
                    print("%s G%d %s · %d %s（%s 分）：%s" % (cid, g, TYPES[q], int(item), ITEMS[TYPES[q]][int(item) - 1], score, why.strip()[:230]))
print("\n=== deductions by (arm, item) ===")
for arm in "ABC":
    print(arm, [counts.get((arm, i), 0) for i in range(1, 8)])
