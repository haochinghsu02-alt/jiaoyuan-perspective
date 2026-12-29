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

for cid, needle in (("Q3_C_r2", "只根据问题的一侧面"), ("Q4_C_r2", "你们说的是有理由的")):
    t = open(os.path.join(base, "answers", "raw", cid + ".md"), encoding="utf-8").read()
    i = t.find(needle)
    seg = t[max(0, i - 3):i + 160]
    print("[%s] answer: %s" % (cid, seg.replace("\n", "⏎")))
    quoted = re.search(r"「([^」]+)」", seg)
    if quoted:
        for piece in re.split(r"……|\.\.\.", quoted.group(1)):
            core = norm(piece)
            if len(core) >= 4:
                print("    piece %r verbatim in excerpts: %s" % (piece, core in c))
    # raw context in the excerpts for the key words
    for kw in (needle,):
        for m in re.finditer(kw, re.sub(r"\[p\d+\]", "", corpus)):
            s = re.sub(r"\s+", "", corpus[max(0, m.start() - 40):m.start() + 90])
            print("    excerpts: ...%s..." % s)
            break
    else:
        pass

# second quote: search the excerpt text for parts of it
print("== parts of the second quote in the excerpts ==")
for part in ("说的是有理由的", "有理由的，有根据的", "有根据的，但这是事情的一个方面", "事情的一个方面", "你们说的是有理由的"):
    print("  %r: %s" % (part, norm(part) in c))
print("== sentences in the excerpts containing 「有理由」 ==")
flat = re.sub(r"\s+", "", corpus)
for m in re.finditer("有理由", flat):
    print("  ...%s..." % flat[max(0, m.start() - 45):m.start() + 60])
