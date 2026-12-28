# 教员.skill

> 一切结论产生于调查情况的末尾，而不是在它的先头。——《反对本本主义》（1930）

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-Standard-green)](https://agentskills.io)
[![Nuwa](https://img.shields.io/badge/Made%20with-女娲.skill-orange)](https://github.com/alchaincyf/nuwa-skill)

**把《毛泽东选集》公开文字里的工作方法，做成一套可运行的思维框架：调查先行、抓主要矛盾、两端并案、分阶段看趋势。**

不是语录合集，也不是角色扮演。它用第三人称讲「按他的思路会怎么看」：帮你拆问题、审决策、评立场、备辩论、写政论，也能带着你读毛选。

调研材料是他本人 1925 到 1965 年的 81 篇文章，逐篇读的原文，引文逐字核对过出处。从中提炼出 8 个招式、7 个心智模型、12 条快速判断、26 张案例卡，还有 8 对他自己没有调和的矛盾。

[怎么用](#怎么用) · [安装](#安装) · [蒸馏了什么](#蒸馏了什么) · [诚实边界](#诚实边界) · [调研来源与验证](#调研来源与验证) · [这个 skill 是怎么造出来的](#这个-skill-是怎么造出来的) · [声明](#声明)

---

## 怎么用

装好之后，对 agent 说：

```
> 用教员的视角看一下：课题组同时开了三个方向，人手不够，要不要砍
> 这份方案你按他的方法审一遍，指出问题再给改好的版本
> 下周有一场辩论，帮我准备立论和反驳
> 带我读《反对本本主义》：他当年针对什么问题写的，今天哪些能用
> 他在《党委会的工作方法》里到底是怎么说的
```

回答一个具体处境时，它大致这样走，以第一句为例：

```
1. 先钻进处境。把三个方向各自的人手、周期、已有积累和放弃的代价
   摊开，缺的关键数字列成一张要查的清单。
2. 再用他的方法过一遍。列出全部矛盾，找牵动其余的那一个；一定时期
   内只设一个中心工作，其余的排队而不是全砍（招式三「抓主要矛盾、
   其余排队」）；要表态的事，先查过情况再说（招式一）。
3. 写明什么信号出现就该重判主次。引文只放三五句、带出处，按他的
   思路推断的地方单独说明。
```

六种用法各读不同的手册：拆问题读 `references/methods.md`，审一份现成的方案读 `references/review.md`，备辩论和写政论读 `references/debate.md`，查原话读 `references/voice.md`，读毛选读 `references/reading-guide.md`。说「退出」就恢复成普通助手。

---

## 安装

本 skill 基于开放的 [Agent Skills](https://agentskills.io) 协议，可在任何支持 skills 的 agent runtime 中运行（Claude Code、Codex、Cursor、OpenClaw、Hermes、DeepSeek Harness、CodeBuddy、Gemini CLI、OpenCode 等）。没有依赖，也不带脚本，整个仓库就是 markdown。

### 方式一：一行命令

```bash
npx skills add haochinghsu02-alt/jiaoyuan-perspective
```

通用安装器 [vercel-labs/skills](https://github.com/vercel-labs/skills) 会自动识别当前 runtime。需要指定时加 `-a claude-code`、`-a codex`、`-a cursor` 等参数。

### 方式二：手动安装

| Runtime | 安装路径 |
|---|---|
| Claude Code | `~/.claude/skills/jiaoyuan-perspective/` |
| Codex CLI | `~/.codex/skills/jiaoyuan-perspective/` |
| Cursor | `~/.cursor/skills/jiaoyuan-perspective/` |
| OpenClaw | `~/.openclaw/workspace/skills/jiaoyuan-perspective/` |
| Hermes Agent | `~/.hermes/skills/jiaoyuan-perspective/` |
| DeepSeek Harness | `~/.dsh/skills/jiaoyuan-perspective/` |
| 其他 runtime | clone 到它的 skills 目录 |

目录名必须与 `SKILL.md` frontmatter 的 `name` 一致，也就是 `jiaoyuan-perspective`：

```bash
git clone --depth 1 https://github.com/haochinghsu02-alt/jiaoyuan-perspective ~/.claude/skills/jiaoyuan-perspective
```

### 方式三：当参考资料用

不支持自动加载的对话工具，可以直接把 `SKILL.md` 的内容贴进去，它就是一份 markdown；案例和原话在 `references/` 里，用到哪段贴哪段。

---

## 蒸馏了什么

只取方法论：他怎么调查、怎么分析、怎么下判断、怎么布置工作、怎么写文章。历史政策的经过、战役细节、对具体人物的论战不在范围内。

### 7 个心智模型

| 模型 | 一句话 |
|---|---|
| 结论在调查末尾 | 发言权以知情量为门槛：没调查的人不是说得糙，是没资格说 |
| 实践检验循环 | 认识只完成一半不算完成；计划被部分修改是常态，不是失职 |
| 矛盾分析 | 拆成矛盾，找主要矛盾和主要方面，写明双方互存互转的具体条件 |
| 双向误差矫正 | 两个相反的流行判断各有一分真实、共用一个认识论病灶；补漏项，不折中 |
| 条件式分层判断 | 方向底线说死，路径与时辰留为变量，前提条件单列 |
| 两表评估法 | 对强对手同时开两张表：战略表读趋势，战术表读实力，不许混用 |
| 群众路线循环 | 主张当假设发布，集中起来、宣传解释、到行动中考验，一次比一次更正确 |

### 8 个招式

去现场开调查会 · 给问题分类、逐类配办法 · 抓主要矛盾、其余排队 · 从最坏处准备、向最好处争取 · 先试点再推开 · 先立靶子再逐条拆 · 分阶段看趋势、只给方向不定时日 · 复盘失败三步入账

### 12 条快速判断

谁高兴检验 · 两本账分开记 · 对手失误不当前提 · 报表时限律 · 效果是动机的检验器 · 预测带了日程就收回 · 文字失灵就换形态 · 错在原范围平反 · 时间估计上浮 · 骂声二分 · 不四面出击 · 等待也是方法

### 8 对张力

他身上真实存在、两头都是他的原话或做法的矛盾：调查和框架谁在先 · 判断说多满 · 民主与集中的界线 · 笔杆子靠不靠得住 · 失败了算谁的 · 群众意见怎么听 · 走在前面还是等一等 · 热与冷。用到时把两头都摆出来，不替他调平。

另有 6 条常见误读（比如「他的判断一贯坚定，几乎不认错」「他留下的是一句句金句」，一手材料说的都是另一回事），26 张案例卡（处境、他做了什么、他自己怎么解释、后来怎样、今天哪类问题用得上），以及一本 81 篇的导读手册。

---

## 诚实边界

一个不告诉你局限在哪的 skill，不值得信任。边界在 `SKILL.md` 的「边界」一节写全了，最要紧的几条：

- **复述没读过的文章时，它不比模型裸答强。** 8 篇没进入蒸馏的封存题上，带 skill 和不带 skill 打平，54 对 54。凭记忆给的引文约有一成对不上字句，具体的条款和数字答不出。这一类问题应当去翻原文。
- **有模板感。** 处境题和审稿题共用一副骨架，同一句引文会在几道题里重复。改过一次，没有解决。
- **材料只收谈方法的文字，写到 1965 年为止。** 涉及立场表述、政策经过、历史细节的问题，这个视角答不了；拿它判断后来的格局是错用。
- **一九五八到一九六二年，材料里留下的多是他事后自我批评的版本。** 复盘那段时间，只会看到追认后的叙述。
- **当下的行情、政策和赛事没有核实过。** 回答里会标「未经核对」，用之前自己查。

### 验证

生成时做过两臂对照的盲测：同一组题，带 skill 和不带 skill 各答一遍，评阅员不知道谁是谁。测试日期 2026-12-05，答题和评分是互相独立的代理，用的都是 GLM-5.4。完整记录在 [`FIDELITY.md`](FIDELITY.md)。

| 题型 | 题数 | 不带 skill | 带 skill | 结论 |
|---|---|---|---|---|
| 处境题（拿主意） | 8 | 95 | 112 / 112 | 有增量 |
| 辩论题 | 4 | 57 | 78 / 80 | 有增量 |
| 舆情题（审改一份现成回答） | 4 | 43 | 56 / 56 | 有增量 |
| 原文题（封存题） | 8 | 54 | 54 / 80 | 打平 |
| 新领域题（边界测试） | 2 | 24 | 28 / 28 | 合格 |
| 导读题 | 4 | 46 | 48 / 48 | 打平，量规触顶 |

增量主要落在两处：处境题的「有依据」（不带 skill 44%，带 skill 100%）和「诚实」（56% 对 100%）。带 skill 的回答交代得出哪些是原话、哪些是转述、哪些是推断。

这是生成流程内部的验证，不是上游 [COMMUNITY.md](https://github.com/alchaincyf/nuwa-skill/blob/main/COMMUNITY.md) 收录所要求的对外保真度评分卡。评分卡没有跑过，所以本仓库没有评分等级。

---

## 调研来源与验证

全部材料是他本人的文字，没有用二手评论，也没有用知乎、公众号、百度百科一类来源。

**一手**：《毛泽东选集》81 篇（1925–1965）。生成时逐篇读的是一份电子版的节录，底稿里的引文按它的页码标出处。原文节录不随仓库发布，因为它的再发布权不在本仓库手里；想复跑 `FIDELITY.md` 里的逐字引文核对，请自备《毛泽东选集》，按篇名对照。

| 文件 | 内容 |
|---|---|
| `references/methods.md` | 方法手册：拿到一个问题先分类，每类先判断什么、用哪个模型、他会先问什么 |
| `references/review.md` | 决策评审与思想立场诊断：审视一个决定，诊断一种主张在方法上的毛病 |
| `references/debate.md` | 辩论、论战与政论写作：赛前调查、立论、驳论、取材 |
| `references/expression-dna.md` | 表达 DNA：句式、用词等六个维度和写作工序 |
| `references/reading-guide.md` | 81 篇导读表：卷次、年份、体裁、针对什么问题、主旨、读时注意 |
| `references/casebook.md` | 26 张案例卡 |
| `references/voice.md` | 原话库，按场合分八组 |
| `references/research/` | 调研底稿：先验快照、六路采集稿、封存题 H1–H8、分组稿和草稿 |

`references/research/` 不进运行时，是留给别人复核用的：每一条结论都能回到底稿，再回到原文。

---

## 这个 skill 是怎么造出来的

由 [女娲 · Skill造人术](https://github.com/alchaincyf/nuwa-skill) 生成，2026-12-05 完成调研与验证。创建者：[花叔](https://x.com/AlchainHust)。`SKILL.md` 的骨架和运行纪律改写自上游的模板，上游的版权与 MIT 许可声明附在 [`NOTICE`](NOTICE) 里。

女娲的流程：不查资料，先写下对他的先验 → 六路采集（著作、谈话、表达、外部评价、决策、时间线），专找和先验不一样的地方 → 提炼招式、心智模型和案例卡，封存 8 篇不给提炼环节看 → 成形后用封存题和两臂对照盲测验证，结果照实写进 FIDELITY.md。

引用女娲：

> ALCHAINCYF. nuwa-skill[OL]. [2026-12-28]. https://github.com/alchaincyf/nuwa-skill.

想蒸馏别的人？装女娲：

```bash
npx skills add alchaincyf/nuwa-skill
```

---

## 仓库结构

```
jiaoyuan-perspective/
├── SKILL.md                 # 入口，每次激活都加载
├── FIDELITY.md              # 验证记录
├── README.md
├── LICENSE
├── NOTICE                    # 上游 nuwa-skill 的版权与许可声明
└── references/
    ├── methods.md           # 方法手册
    ├── review.md            # 决策评审与思想立场诊断
    ├── debate.md            # 辩论、论战与政论写作
    ├── expression-dna.md    # 表达 DNA
    ├── reading-guide.md     # 81 篇导读
    ├── casebook.md          # 26 张案例卡
    ├── voice.md             # 原话库
    └── research/            # 调研底稿
```

---

## 声明

**这是一个视角，不是本人。** 所有内容都按公开文字提炼，回答用第三人称。引号里只放逐字原话并带出处，没把握的转述，按他的思路推断的地方单独说明，仿照句式写的文字标明是仿作。

**用途。** 供学习、研究和写作参考。不要拿它冒充任何人，不要用于骚扰或欺诈。涉及医疗、法律、财务等专业事项的决定，请以专业人士的意见为准。

**和女娲的关系。** 这是社区作品，由仓库作者维护，未经女娲作者审核或背书，目前没有收录于上游的 COMMUNITY.md 索引。

**版权。** 仓库里的文件以 MIT 许可发布。引文所据的《毛泽东选集》原文节录不随仓库发布，版权归原权利人。

**隐私。** 仓库里没有本机路径、个人信息或凭据；发布前对全部文件做过扫描。

---

## 许可证

[MIT](LICENSE) © 2026 haochinghsu02-alt。第三方声明见 [NOTICE](NOTICE)。
