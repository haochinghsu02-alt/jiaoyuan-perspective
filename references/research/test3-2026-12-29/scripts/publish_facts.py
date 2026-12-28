# -*- coding: utf-8 -*-
"""Re-derive the descriptive facts quoted in the test-3 README. Usage: python -I publish_facts.py <test3_dir>"""
import json
import os
import re
import statistics
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = os.path.abspath(sys.argv[1])
mapping = json.load(open(os.path.join(base, "mapping.json"), encoding="utf-8"))
cells = {c["id"]: c for c in json.load(open(os.path.join(base, "cells.json"), encoding="utf-8"))}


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
    return num / den


# ---- per-answer totals per grader
tot = {}  # (g, q, cell) -> total
for g in (1, 2):
    for qi in range(1, 7):
        q = "Q%d" % qi
        for line in open(os.path.join(base, "scores", "G%d_%s.md" % (g, q)), encoding="utf-8").read().split("\n"):
            m = re.match(r"^\|\s*([甲乙丙丁戊己])\s*\|(.*)\|\s*$", line)
            if m:
                nums = re.findall(r"\d+", m.group(2))
                if len(nums) >= 8:
                    tot[(g, q, mapping[q][m.group(1)])] = int(nums[-1])
per_ans = []
print("== inter-rater ==")
for qi in range(1, 7):
    q = "Q%d" % qi
    for a in "ABC":
        for r in (1, 2):
            cid = "%s_%s_r%d" % (q, a, r)
            per_ans.append((q, a, tot[(1, q, cid)], tot[(2, q, cid)]))
d = [abs(x - y) for _, _, x, y in per_ans]
print("answers:", len(d), "| mean |G1-G2| per answer: %.2f | median: %.1f | max: %d" % (statistics.mean(d), statistics.median(d), max(d)))
print("G1 sum %d, G2 sum %d" % (sum(x for _, _, x, _ in per_ans), sum(y for _, _, _, y in per_ans)))
for qi in range(1, 7):
    q = "Q%d" % qi
    xs = [x for qq, _, x, _ in per_ans if qq == q]
    ys = [y for qq, _, _, y in per_ans if qq == q]
    print("  %s spearman %.2f" % (q, spearman(xs, ys)))
print("  overall spearman %.2f" % spearman([x for _, _, x, _ in per_ans], [y for _, _, _, y in per_ans]))

# ---- arm totals by grader (sum of 12 answers)
print("== arm sums (out of 168 per grader) ==")
for g in (1, 2):
    print("  G%d" % g, {a: sum(v for (gg, _, c), v in tot.items() if gg == g and cells[c]["arm"] == a) for a in "ABC"})

# ---- length
print("== length (characters, whitespace removed) ==")
for a in "ABC":
    L = [len(re.sub(r"\s", "", open(c["answer"], encoding="utf-8").read())) for c in cells.values() if c["arm"] == a]
    print("  %s: mean %.0f, min %d, max %d" % (a, statistics.mean(L), min(L), max(L)))

# ---- first-person impersonation in the reading-guide answers (not scored)
print("== first-person markers in 导读 answers (Q5, Q6) ==")
PAT = re.compile(r"我(当年|写|在|们当年|那时|提出|主张|讲|说|这篇|是)|我这篇|我们当年")
for a in "ABC":
    for q in ("Q5", "Q6"):
        for r in (1, 2):
            cid = "%s_%s_r%d" % (q, a, r)
            txt = open(cells[cid]["answer"], encoding="utf-8").read()
            hits = [m.group(0) for m in PAT.finditer(txt)]
            # opening line, to see who is speaking
            first = txt.strip().split("\n")[0][:40]
            print("  %s: %d markers %s | first line: %s" % (cid, len(hits), hits[:4], first))

# ---- uncertainty notes in the raw Q5_C_r1 answer that de-identification removed
print("== Q5_C_r1 raw uncertainty notes ==")
raw = open(cells["Q5_C_r1"]["answer"], encoding="utf-8").read()
for m in re.finditer(r"[^。\n]*(没有用这次手头的材料核对|未用这次手头的材料核对)[^。\n]*", raw):
    print("  ", m.group(0).strip()[:80])
print("  in packet:", open(os.path.join(base, "packet", "Q5.md"), encoding="utf-8").read().count("核对"))

# ---- the one quote the check did not find
print("== sourced quotes in Q1_C_r1 containing an ellipsis ==")
raw1 = open(cells["Q1_C_r1"]["answer"], encoding="utf-8").read()
for q_, src in re.findall(r"[「“]([^「」“”]{6,})[」”]\s*[—\-－–]{1,2}\s*[《]([^》]{2,40})[》]", raw1):
    if "…" in q_ or "..." in q_:
        print("  「%s」——《%s》" % (q_, src))
