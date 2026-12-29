# -*- coding: utf-8 -*-
"""Fold the added-question rubrics into design/rubric.md and design/rubric_detail.md (the first-batch text stays on top).
Usage: python -I combine_rubric.py"""
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
D = r"<workdir>\design"


def rd(n):
    return open(os.path.join(D, n), encoding="utf-8").read()


def section(text, title):
    m = re.search(r"(?ms)^## %s.*?(?=^## |\Z)" % re.escape(title), text)
    assert m, title
    return m.group(0).strip("\n")


rub = rd("rubric.md")
assert "加题" not in rub, "already combined"
ref = rd("rubric_ext_ref.md")
crit = rd("rubric_critique.md")
crit_body = crit.split("\n", 1)[1].strip("\n")          # drop the file's top title
assert "## 观点批判一栏的 0、1、2 分" in crit_body, "critique rubric lacks the 0/1/2 section"
parts = [rub.rstrip("\n"), "",
         "## 加题部分的量规（2026-12-29，看到第一批结果之后登记）", "",
         "加题三类各用一份通用量规，每份七项、每项 0 / 1 / 2 分，满分 14。舆情分析和毛选导读两份和第三、四次相同，一字未改；观点批判一份新写，和六道题的逐题要点一起，由没有见过这个 skill 的代理只据题面写。", ""]
parts.append(section(ref, "舆情分析（Q1、Q2）").replace("## 舆情分析（Q1、Q2）", "## 舆情分析（Q5、Q6）"))
parts.append("")
parts.append(crit_body)
parts.append("")
parts.append(section(ref, "毛选导读（Q5、Q6）").replace("## 毛选导读（Q5、Q6）", "## 毛选导读（Q9、Q10）"))
open(os.path.join(D, "rubric.md"), "w", encoding="utf-8", newline="\n").write("\n".join(parts) + "\n")

det = rd("rubric_detail.md")
assert "## Q5" not in det, "already combined"
ext = rd("rubric_detail_ext.md")
ext_body = ext.split("\n", 1)[1].strip("\n")
heads = re.findall(r"(?m)^## (Q\d+ .*)$", ext_body)
assert [h.split()[0] for h in heads] == ["Q5", "Q6", "Q7", "Q8", "Q9", "Q10"], heads
open(os.path.join(D, "rubric_detail.md"), "w", encoding="utf-8", newline="\n").write(
    det.rstrip("\n") + "\n\n# 加题部分的逐题要点（2026-12-29，看到第一批结果之后登记）\n\n" + ext_body + "\n")
print("rubric.md and rubric_detail.md combined; critique items:")
for n, t in re.findall(r"(?m)^\s*([1-7])\.\s*\*\*(.+?)\*\*", crit_body):
    print(" ", n, t)
