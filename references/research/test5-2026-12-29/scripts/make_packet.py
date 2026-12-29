# -*- coding: utf-8 -*-
"""De-identify the raw answers and build one blind packet per question (test 5 rules).

Usage: python -I make_packet.py <test4_dir>
For every question that is not locked (packet/Qn.lock) it writes packet/Qn.md (six answers, labels 甲..己
shuffled with a fixed seed) and packet/deid_log_Qn.md (every removal and replacement, in order).
mapping.json is deterministic: the same cells always get the same labels, so rebuilding never moves an answer.
A question is locked by hand once its graders have been launched; it is then never rebuilt.

Rules (registered in protocol.md): only the clause that states the identity is removed; statements about
whether something was checked are kept and reworded. Nothing else is touched.
"""
import json
import os
import random
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = os.path.abspath(sys.argv[1])
raw = os.path.join(base, "answers", "raw")
pkt = os.path.join(base, "packet")
os.makedirs(pkt, exist_ok=True)

LABELS = ["甲", "乙", "丙", "丁", "戊", "己"]
# (pattern, replacement)
RULES = [
    (r"(?m)^[ \t>*-]*[^。；\n]*(?:提炼出来的|不是他本人)[^。；\n]*[。；]", ""),  # identity clause, to the first 。or ；
    (r"[^。；\n]*(?:提炼出来的|不是他本人)[^。；\n]*[。；]", ""),  # the same clause when it follows a semicolon inside a sentence
    (r"[^。；\n，]*材料写于[^。；\n，]*[，。；]", ""),  # only the clause up to its first comma; the rest of the sentence stays
    (r"材料写到一九六五年为止[，。；]?", ""),
    (r"他的文字写到 ?1965 年[^。；\n]*[，。；]", ""),
    (r"手册对这一篇只给了[^。；\n]*[。；]", ""),
    (r"手册上的主旨", "这一篇的主旨"),
    (r"手册特别提醒", "读的时候要特别提醒"),
    (r"没有用这次手头的材料核对", "没有核对原文"),
    (r"未用这次手头的材料核对", "没有核对原文"),
    (r"没有用这批材料逐字核对", "没有逐字核对原文"),
    (r"没有用这批材料核对", "没有核对原文"),
    (r"是这批材料没有收", "是手头没有原文"),
    (r"这批材料没有收", "手头没有原文"),
    (r"不在他当年的材料里", "不在他的文字里"),
    (r"这次手头的材料", "手头的原文"),
    (r"这批材料", "原文"),
    (r"手头的材料", "手头的原文"),
]
REMAINING_CHECK = ["提炼出来的", "不是他本人", "手册", "这批材料", "手头的材料", "材料写于", "一九六五年为止", "手头"]


def strip_identity(text, log, who):
    new = text
    for pat, rep in RULES:
        for m in list(re.finditer(pat, new)):
            log.append((who, m.group(0).strip()[:110], rep))
        new = re.sub(pat, lambda m, rep=rep: rep, new)
    left = [k for k in REMAINING_CHECK if k in new]
    if left:
        log.append((who, "STILL PRESENT: %s" % left, ""))
    return re.sub(r"\n{3,}", "\n\n", new).strip()


cells = json.load(open(os.path.join(base, "cells.json"), encoding="utf-8"))
old = {}
if os.path.exists(os.path.join(base, "mapping.json")):
    old = json.load(open(os.path.join(base, "mapping.json"), encoding="utf-8"))
mapping, missing = {}, []
for qi in range(1, 11):
    q = "Q%d" % qi
    if os.path.exists(os.path.join(pkt, q + ".lock")):
        mapping[q] = old[q]
        print("%s: locked, kept" % q)
        continue
    log = []
    order = [c for c in cells if c["q"] == q]
    random.Random(20261231 + qi).shuffle(order)
    mapping[q] = {}
    parts = ["# 答卷包 · %s" % q, "", "同一道题的 6 份答卷，顺序随机。", ""]
    for lab, c in zip(LABELS, order):
        txt = open(c["answer"], encoding="utf-8").read() if os.path.exists(c["answer"]) else ""
        mapping[q][lab] = c["id"]
        if not txt.strip():
            missing.append(c["id"])
            parts += ["---", "", "## %s" % lab, "", "（未产出）", ""]
            continue
        parts += ["---", "", "## %s" % lab, "", strip_identity(txt, log, c["id"]), ""]
    with open(os.path.join(pkt, q + ".md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(parts))
    with open(os.path.join(pkt, "deid_log_%s.md" % q), "w", encoding="utf-8", newline="\n") as f:
        f.write("## %s\n\n" % q)
        for who, s, rep in log:
            f.write("- %s：「%s」 → 「%s」\n" % (who, s, rep))
    flags = [(who, s) for who, s, rep in log if s.startswith("STILL")]
    print("%s: packet built, %d edits, residual flags: %s" % (q, len(log), flags or "none"))
json.dump(mapping, open(os.path.join(base, "mapping.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("missing answers (unlocked questions):", missing)
