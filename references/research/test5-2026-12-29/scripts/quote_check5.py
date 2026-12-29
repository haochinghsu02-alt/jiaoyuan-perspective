# -*- coding: utf-8 -*-
"""Look at the quotes the quick check could not match. Usage: python -I quote_check5.py <test5_dir> <corpus_dir>"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
base, corpus_dir = os.path.abspath(sys.argv[1]), sys.argv[2]
corpus = ""
for path in glob.glob(os.path.join(corpus_dir, "*.txt")):
    corpus += open(path, encoding="utf-8").read()
norm = lambda s: re.sub(r"[\s，。、；：？！“”‘’「」『』（）《》—…·,.;:?!\-\"'()\[\]〔〕]", "", s)
c = norm(re.sub(r"\[p\d+\]|〔略〕", "", corpus))
flat = re.sub(r"\s+", "", corpus)

CASES = [("Q3_C_r2", "只根据问题的一侧面"), ("Q4_C_r2", "你们说的是有理由的"),
         ("Q7_C_r1", "用强制的方法解决思想问题"), ("Q7_C_r1", "骂得对的"), ("Q7_C_r2", "骂得对的")]
for cid, needle in CASES:
    t = open(os.path.join(base, "answers", "raw", cid + ".md"), encoding="utf-8").read()
    i = t.find(needle)
    seg = t[max(0, i - 3):i + 170]
    print("[%s] answer: %s" % (cid, seg.replace("\n", "⏎")))
    quoted = re.search(r"[「“]([^「」“”]*" + re.escape(needle) + r"[^「」“”]*)[」”]", seg)
    if quoted:
        for piece in re.split(r"……|\.\.\.", quoted.group(1)):
            core = norm(piece)
            if len(core) >= 4:
                print("    piece %r verbatim in excerpts: %s" % (piece, core in c))
    m = re.search(kw := re.escape(needle[:8]), flat)
    if m:
        print("    excerpts: ...%s..." % flat[max(0, m.start() - 30):m.start() + 110])
    print()
