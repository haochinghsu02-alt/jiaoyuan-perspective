# -*- coding: utf-8 -*-
"""De-identify the raw answers and build one blind packet per question.

Usage: python -I make_packet.py <test3_dir>
Writes packet/Q1..Q6.md (six answers each, labels 甲..己 shuffled per question) and mapping.json
(not to be shown to graders). Prints every removed sentence so the removals can be reviewed.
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
# Exact phrases that only occur in the skill arm: its opening disclosure, statements about the
# time range of the material it read, and self-statements about that material. Content-level
# reliability tags such as 「凭记忆，未核对」 are kept. Every dropped sentence is logged.
DROP_IF_CONTAINS = [
    "提炼出来的视角", "不是他本人",
    "不在他当年的材料里", "这里的材料写于", "材料写到一九六五年为止", "今天的就业数字和政策不在材料里",
    "是这批材料没有收", "没有用这批材料核对", "没有用这次手头的材料核对", "未用这次手头的材料核对",
    "手册对这一篇只给了一行提要", "手边没有可核的原书",
]
REMAINING_CHECK = ["提炼出来的视角", "不是他本人", "手册", "这批材料", "手头的材料", "可核的原书"]
SENT = re.compile(r"[^。！？!?]*[。！？!?]+[”」）)]*|[^。！？!?]+$")


def strip_identity(text, log, who):
    kept = []
    for p in text.split("\n"):
        if not p.strip():
            kept.append("")
            continue
        out = ""
        for s in SENT.findall(p):
            if any(k in s for k in DROP_IF_CONTAINS):
                log.append((who, s.strip()[:140]))
            else:
                out += s
        kept.append(out.strip())
    new = re.sub(r"\n{3,}", "\n\n", "\n".join(kept)).strip()
    left = [k for k in REMAINING_CHECK if k in new]
    if left:
        log.append((who, "STILL PRESENT: %s" % left))
    return new


cells = json.load(open(os.path.join(base, "cells.json"), encoding="utf-8"))
mapping, log, missing = {}, [], []
for qi in range(1, 7):
    q = "Q%d" % qi
    order = [c for c in cells if c["q"] == q]
    random.Random(20261229 + qi).shuffle(order)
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
json.dump(mapping, open(os.path.join(base, "mapping.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with open(os.path.join(base, "deid_log.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write("# 去身份记录\n\n打包时删掉的句子（逐句原样）。只删交代身份的句子和关于所读材料的自述，其余不动。\n\n")
    for who, s in log:
        f.write("- %s：%s\n" % (who, s))
print("packets written: 6 | missing answers:", missing)
print("removed sentences / residual flags: %d (full log in deid_log.md)" % len(log))
for who, s in log:
    print("   [%s] %s" % (who, s[:150]))
