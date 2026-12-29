# -*- coding: utf-8 -*-
"""Extend the test-5 scripts from four questions to ten. Usage: python -I setup5ext.py"""
import hashlib
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
T5 = r"<workdir>\scripts"


def sub(fn, pairs):
    p = os.path.join(T5, fn)
    s = open(p, encoding="utf-8").read()
    for old, new, count in pairs:
        assert s.count(old) == count, (fn, "expected %d, found %d" % (count, s.count(old)), old[:60])
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("patched", fn)


sub("make_prompts.py", [
    ('r"(?m)^### (Q\\d) "', 'r"(?m)^### (Q\\d+) "', 1),
    ('assert sorted(questions) == ["Q%d" % i for i in range(1, 5)], sorted(questions)',
     'assert sorted(questions) == ["Q%d" % i for i in range(1, 11)], sorted(questions)', 1),
    ("(4 questions x 3 arms x 2 runs)", "(10 questions x 3 arms x 2 runs: four registered first, six added later)", 1),
])
sub("make_packet.py", [("for qi in range(1, 5):", "for qi in range(1, 11):", 1)])
sub("gen_grading.py", [("(2 graders x 4 questions)", "(2 graders x 10 questions)", 1),
                       ("for q in range(1, 5):", "for q in range(1, 11):", 1)])

# the first-batch prompts must stay byte-identical when they are regenerated
base = os.path.dirname(T5)
h = {}
for qi in range(1, 5):
    for a in "ABC":
        for r in (1, 2):
            n = "Q%d_%s_r%d.md" % (qi, a, r)
            h[n] = hashlib.sha256(open(os.path.join(base, "prompts", n), "rb").read()).hexdigest()
import json
json.dump(h, open(os.path.join(base, "batch1_prompt_hashes.json"), "w"), indent=1)
print("recorded hashes of the", len(h), "first-batch prompts")
