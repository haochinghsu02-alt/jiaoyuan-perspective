# -*- coding: utf-8 -*-
"""Build and lock the packet of each added question as soon as its six answers exist.

Usage: python -I watch_lock.py <test5_dir> [Q5 Q6 ...]
A question is locked only when its packet has no residual identity flag; a flagged question is reported and left
unlocked for the rules to be extended by hand. Exits when every listed question is locked or flagged.
"""
import os
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
base = os.path.abspath(sys.argv[1])
QS = sys.argv[2:] or ["Q%d" % i for i in range(5, 11)]
state = {}
while True:
    for q in QS:
        if state.get(q) in ("locked", "flagged"):
            continue
        raw = os.path.join(base, "answers", "raw")
        ids = ["%s_%s_r%d" % (q, a, r) for a in "ABC" for r in (1, 2)]
        if not all(os.path.exists(os.path.join(raw, i + ".md")) and open(os.path.join(raw, i + ".md"), encoding="utf-8").read().strip() for i in ids):
            continue
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(base, "scripts", "make_packet.py"), base], capture_output=True)
        out = r.stdout.decode("utf-8", "replace")
        line = [l for l in out.split("\n") if l.startswith("%s: packet built" % q)]
        if r.returncode != 0 or not line:
            print("ERROR building", q, r.stderr.decode("utf-8", "replace")[-300:], flush=True)
            state[q] = "flagged"
            continue
        if "residual flags: none" in line[0]:
            open(os.path.join(base, "packet", q + ".lock"), "w").close()
            state[q] = "locked"
            print(time.strftime("%H:%M:%S"), "LOCKED", q, "|", line[0], flush=True)
        else:
            state[q] = "flagged"
            print(time.strftime("%H:%M:%S"), "FLAGGED", q, "|", line[0], flush=True)
            log = os.path.join(base, "packet", "deid_log_%s.md" % q)
            for l in open(log, encoding="utf-8").read().split("\n"):
                if "STILL" in l:
                    print("   ", l, flush=True)
    if all(state.get(q) in ("locked", "flagged") for q in QS):
        break
    time.sleep(20)
print("done:", state, flush=True)
