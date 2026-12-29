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
TYPES = {"Q1": "辩论对策", "Q2": "辩论对策", "Q3": "辩论对策", "Q4": "辩论对策"}
ITEMS = {"辩论对策": ['对方主张的识别与如实复述', '论据与论证链的还原', '对方站得住之处的承认', '站不住之处的定位', '我方的应对办法', '可让与不可让的界线', '存疑之处与我方薄弱环节']}
counts = {}
for g in (1, 2):
    for qi in range(1, 5):
        q = "Q%d" % qi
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
