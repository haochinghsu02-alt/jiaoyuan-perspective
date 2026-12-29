# -*- coding: utf-8 -*-
"""Run by .github/workflows/publish-sources.yml on 2027-01-01: copy the excerpt texts from the private staging
repository into this repository and switch the README/SKILL.md wording from "will be published" to "published".
Every anchor below must occur exactly once; otherwise the script exits non-zero and nothing is committed.

Usage: python3 .github/scripts/publish_sources.py <public_repo_dir> <sources_repo_dir>
"""
import os
import shutil
import sys

public, sources = sys.argv[1], sys.argv[2]
src_text = os.path.join(sources, "references", "sources", "text")
dst_text = os.path.join(public, "references", "sources", "text")
os.makedirs(dst_text, exist_ok=True)
names = sorted(fn for fn in os.listdir(src_text) if fn.endswith(".txt"))
if len(names) != 81:
    sys.exit("expected 81 excerpt files in the staging repository, found %d" % len(names))
for fn in names:
    shutil.copyfile(os.path.join(src_text, fn), os.path.join(dst_text, fn))
shutil.copyfile(os.path.join(sources, "references", "sources", "README.md"),
                os.path.join(public, "references", "sources", "README.md"))
print("copied %d excerpt files and references/sources/README.md" % len(names))

README = [
    ("    ├── sources/text/        # 《毛泽东选集》正文节录，81 篇，引文所据；2027-01-01 起随仓库发布",
     "    ├── sources/text/        # 《毛泽东选集》正文节录，81 篇，引文所据"),
    ("| `references/sources/text/` | 《毛泽东选集》正文节录，81 篇，引文所据；2027-01-01 起随仓库发布 |",
     "| `references/sources/text/` | 《毛泽东选集》正文节录，81 篇，引文所据；格式见同目录上一级的 `README.md` |"),
    ("原文节录**现在没有随仓库发布，2027 年 1 月 1 日起自动加进 `references/sources/text/`**（81 个 txt，文件名是「起始页码-篇名」，`[pNNN]` 是页码标记，`〔略〕` 是删节处）：作者是毛泽东，作品的使用权保护期到 2026 年 12 月 31 日为止，在那之前仓库里不放开。在那之前想复跑 `FIDELITY.md` 里的逐字引文核对，请自备《毛泽东选集》，按篇名对照。",
     "节录的正文在 `references/sources/text/`（81 个 txt，文件名是「起始页码-篇名」，`[pNNN]` 是页码标记，`〔略〕` 是删节处），2027 年 1 月 1 日起随仓库发布：作者是毛泽东，作品的使用权保护期到 2026 年 12 月 31 日为止。想复跑 `FIDELITY.md` 里的逐字引文核对，直接对着它查。"),
    ("引文所据的《毛泽东选集》正文节录不在 MIT 之内，2027 年 1 月 1 日起随仓库发布在 `references/sources/text/`：",
     "引文所据的《毛泽东选集》正文节录（`references/sources/text/`）不在 MIT 之内，2027 年 1 月 1 日起随仓库发布："),
]
SKILL = [("底稿在 `references/research/`。",
          "底稿在 `references/research/`；引文所据的正文节录在 `references/sources/text/`，引原话拿不准时到那里逐字核对。")]


def patch(path, pairs):
    text = open(path, encoding="utf-8").read()
    for old, new in pairs:
        if text.count(old) != 1:
            sys.exit("%s: anchor found %d times: %s" % (os.path.basename(path), text.count(old), old[:40]))
        text = text.replace(old, new)
    open(path, "w", encoding="utf-8", newline="\n").write(text)
    print("patched", os.path.basename(path))


patch(os.path.join(public, "README.md"), README)
patch(os.path.join(public, "SKILL.md"), SKILL)
