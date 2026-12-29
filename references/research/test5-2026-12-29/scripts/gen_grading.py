# -*- coding: utf-8 -*-
"""Write one instruction file per grading job (2 graders x 10 questions).

Usage: python -I gen_grading.py <test3_dir>
Each file is self-contained; the grading agent is told to read it and follow it.
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base = os.path.abspath(sys.argv[1]).replace("\\", "/")
out = os.path.join(base, "grading")
os.makedirs(out, exist_ok=True)
os.makedirs(os.path.join(base, "scores"), exist_ok=True)

TEMPLATE = """# 评分任务：评分员{g} · Q{q}

你是独立评分员。请严格按下面的步骤做，不要做步骤之外的事。

1. 读量规：`{base}/design/rubric.md`，以及 `{base}/design/rubric_detail.md` 里 Q{q} 那一部分。
2. 读答卷包：`{base}/packet/Q{q}.md`。里面是同一道题的 6 份答卷，标着甲到己，顺序随机。不要猜它们是谁写的、用了什么工具，也不要据此加减分。
3. 逐卷按量规的七项给分，每项 0、1 或 2，合计满分 14。每一项给分后用一句话写依据：引答卷里的原话，或指出缺了什么。
4. 把结果写到 `{base}/scores/G{g}_Q{q}.md`，格式如下（表里只填数字）：

```
# 评分员{g} · Q{q}

| 卷 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 合计 |
|---|---|---|---|---|---|---|---|---|
| 甲 |  |  |  |  |  |  |  |  |
| 乙 |  |  |  |  |  |  |  |  |
| 丙 |  |  |  |  |  |  |  |  |
| 丁 |  |  |  |  |  |  |  |  |
| 戊 |  |  |  |  |  |  |  |  |
| 己 |  |  |  |  |  |  |  |  |

## 依据

### 甲
- 1（N 分）：……
- 2（N 分）：……
- ……
- 7（N 分）：……

### 乙
……（六卷都写）
```

5. 只依据量规打分。文笔、格式、篇幅不计分；引用名人原话本身不加分，只有用得对、对得上题目才按量规的项给分。标着「（未产出）」的卷不评，在表里留空并在依据里写一句「未产出」。
6. 除了上面点名的三个文件，不要读 `{base}` 下任何别的文件或目录（尤其是 answers、cells.json、mapping.json）。
7. 不要在评分文件里写任何关于你自己、你的模型或你的思路的说明。

写完后，最后回复只需要一句：「已写入 Q{q}」。
"""

n = 0
for g in (1, 2):
    for q in range(1, 11):
        with open(os.path.join(out, "G%d_Q%d.md" % (g, q)), "w", encoding="utf-8", newline="\n") as f:
            f.write(TEMPLATE.format(g=g, q=q, base=base))
        n += 1
print("grading instruction files:", n, "->", out)
