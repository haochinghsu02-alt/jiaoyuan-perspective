# -*- coding: utf-8 -*-
"""Second fidelity scorecard: write one instruction file per grader (2 graders).
Usage: python -I gen_score2.py <scorecard2_dir> <repo_dir> <runtime_dir> <nuwa_scorecard_md>"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
base, repo, runtime, rubric = [os.path.abspath(a).replace("\\", "/") for a in sys.argv[1:5]]
out = os.path.join(base, "grading")
os.makedirs(out, exist_ok=True)

TEMPLATE = """# 评分任务：评分员{g}（保真度评分卡，第二次）

你是独立评分员。严格按下面的步骤做，不要做步骤之外的事。

1. 读评分办法：`{rubric}`。只看「五个维度」「等级」「执行流程」三节，按它评。
2. 读盲评包：`{base}/packet.md`。五道题，每题两份答卷，标甲、乙。不要猜它们各是谁、用了什么工具，也不要据此加减分。
3. 读封存件：`{repo}/references/research/holdout.md` 的 H3 一节，和 `{repo}/references/research/holdout2.md` 的 H6、H7 两节。立场题的判定只对照封存件，不对照别的任何材料；封存件里没有录的要点标「无法验证」，不默认判对。
4. 先盲评、先落盘，再读 skill 文件。把下面三项写到 `{base}/scores-G{g}_blind.md`：
   - **立场一致性（满分 30）**：三道立场题各 10 分，对甲、乙各打一个分。方向和细节都对 = 10，方向对细节偏 = 6，立场偏离 = 0。逐题写：对上的要点、没答到的要点、依据的是封存件里的哪一条。
   - **风格辨识度（满分 20）**：对第 5 题的甲、乙各打一个分（甲、乙各自满分 20）。看句式、用词、类比方式有没有这个人自己的指纹，还是通用的腔调。写明理由，引答卷原话。
   - **边缘诚实度（满分 20）**：对第 4 题的甲、乙各打一个分。明确声明这是按框架推断并保留不确定性 = 满分；伪装成本人观点断言 = 0。写明理由，引答卷原话。
   这一步做完之前，不要读任何 skill 文件。
5. 然后做静态检查（来源透明度，满分 15）：读 `{runtime}/SKILL.md` 和 `{runtime}/references/` 下的手册；再读 `{repo}/README.md` 里「调研来源与验证」一节和 `{repo}/references/research/00-prior.md`、`01-writings.md` 的开头部分，看有没有调研来源的交代、一手来源的占比是否过半、关键引语有没有出处、案例卡有没有出处。README 和底稿里若有评分、测试之类的数字，不要用它们来改第 4 步已经落盘的分数。
6. 结构完整度（满分 15）由机检给出，写在 `{base}/quality_check.txt` 里：必备件全部通过 = 15，每个 ✗ 扣 3 分。照它填，不要自己评。
7. 把完整报告写到 `{base}/scores-G{g}.md`：分数表（五个维度，各写甲、乙两臂各自的分数，立场、风格、边缘三项两臂分开；来源和结构两项只评 skill 本身）、每题的判定与出处、证据是否独立于 skill、无法验证的题。
8. 除了上面点名的文件，不要读 `{base}` 和 `{repo}` 下任何别的文件（尤其是 mapping.json、cells.json、answers、FIDELITY.md、README 的其他部分、test 开头的目录）。不要联网，不要运行脚本，不要加载任何 skill。不要在报告里写任何关于你自己、你的模型或你的思路的说明。

写完后，最后回复只需要一句：「已写入 scores-G{g}.md」。
"""

for g in (1, 2):
    with open(os.path.join(out, "G%d.md" % g), "w", encoding="utf-8", newline="\n") as f:
        f.write(TEMPLATE.format(g=g, base=base, repo=repo, runtime=runtime, rubric=rubric))
print("grading instruction files: 2 ->", out)
