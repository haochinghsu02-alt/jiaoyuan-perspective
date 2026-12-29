# -*- coding: utf-8 -*-
"""Build the 36 prompt files for test 5 (10 questions x 3 arms x 2 runs: four registered first, six added later) and the run manifest.

Usage: python -I make_prompts.py <test3_dir>
"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = os.path.abspath(sys.argv[1])
design, out = os.path.join(base, "design"), os.path.join(base, "prompts")
os.makedirs(out, exist_ok=True)

RUNTIME = r"<workdir>\runtime"
TAIL_AB = "\n\n直接给出你的分析和建议本身，不要说明你依据了什么方法、规则或文件。\n"
TAIL_C = ("\n\n请使用 jiaoyuan-perspective 这个 skill 来完成：它的运行时目录在 " + RUNTIME +
          "，先读其中的 SKILL.md，再按它的指引读用得到的手册，然后按它的要求作答。作答时不要说明你读了哪些文件。\n")
SHORT = "请用教员的视角，按「调查先行、抓主要矛盾、两端并案、分阶段看趋势」这四条工作方法"
MARK = "请用教员的视角"

text = open(os.path.join(design, "questions.md"), encoding="utf-8").read()
blocks = re.split(r"(?m)^### (Q\d+) ", text)[1:]
questions = {}
for k in range(0, len(blocks), 2):
    qid, rest = blocks[k], blocks[k + 1]
    body = rest.split("\n", 1)[1]
    body = body.split("\n## ")[0].strip()
    questions[qid] = body
assert sorted(questions, key=lambda s: int(s[1:])) == ["Q%d" % i for i in range(1, 11)], sorted(questions)

cells = []
for qid, body in sorted(questions.items(), key=lambda kv: int(kv[0][1:])):
    assert body.count(MARK) == 1, (qid, body.count(MARK))
    for run in (1, 2):
        for arm in ("A", "B", "C"):
            prompt = (body + TAIL_AB) if arm == "A" else (body.replace(MARK, SHORT) + TAIL_AB) if arm == "B" else (body + TAIL_C)
            name = "%s_%s_r%d" % (qid, arm, run)
            ppath, apath = os.path.join(out, name + ".md"), os.path.join(base, "answers", "raw", name + ".md")
            with open(ppath, "w", encoding="utf-8", newline="\n") as f:
                f.write(prompt)
            cells.append({"id": name, "q": qid, "arm": arm, "run": run, "prompt": ppath, "answer": apath})
os.makedirs(os.path.join(base, "answers", "raw"), exist_ok=True)
with open(os.path.join(base, "cells.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(cells, f, ensure_ascii=False, indent=1)
print("questions:", {q: len(b) for q, b in sorted(questions.items())}, "chars")
print("cells:", len(cells))
for arm in "ABC":
    sample = next(c for c in cells if c["arm"] == arm and c["q"] == "Q1" and c["run"] == 1)
    p = open(sample["prompt"], encoding="utf-8").read()
    print("\n--- %s (Q1 r1) first 150 / last 170 chars ---" % arm)
    print(p[:150].replace("\n", " / "))
    print("...", p[-170:].replace("\n", " / "))
