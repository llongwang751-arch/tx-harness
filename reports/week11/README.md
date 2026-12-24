# Week 11｜两笔钱都算错了，合计为什么还对？

李明远 · 2026-12-24 · [五款主报告](../final-evaluation.md) · [导师反馈 #14](https://github.com/llongwang751-arch/tx-harness/issues/14) · [周报](../weekly/2026-12-26.md)

本周新增 **4 场独立结算**，有效 4，运行失败 0，终态未知 0。Codex 和 DSH 各做两批，四次均为 100/100。另有 **4 次云端算题**，都收到了回答，2 份全对、2 份有错。两组任务的交付方式和评分标准不同，分开统计。没有新增独立复核或本人现场答辩。

## 一张答卷，两个错误，合计仍然正确

[第 II 题](../../supplements/week11-cloud/ii.txt)要求逐笔算出整数分。[豆包原答](../../public/week11/cloud/ii-db.json)和[元宝原答](../../public/week11/cloud/ii-yb.json)最后一行都是 `TOTAL,229,12051`。两份合计都正确，但豆包把一分钱从一笔订单挪到了另一笔。下表金额均为分。

| 订单 | 按输入重算手续费 | 应收手续费 / 应付 | 豆包实交 | 手续费差额 |
|---|---|---:|---:|---:|
| A | (2380 − 400) × 250 ÷ 10000 = 49.5 | 50 / 1930 | 49 / 1931 | −1 |
| F | 1590 × 285 ÷ 10000 = 45.315 | 45 / 1545 | 46 / 1544 | +1 |

两行的手续费和应付金额分别相抵。只查合计，甚至同时查合计与内部对账，都会放过这份错答。F 没有刚好落在半分，单靠“半分向下取整”解释不了两处差异。没有计算过程，无法断言系统先算总额再分配尾差。

**把这个现象拿去测判卷器。** 结果出来后，另取四场结算的临时副本，在第一行手续费减 1、第二行加 1，应付反向改动，保留原汇总。四份都只失去明细的 25 分，得 75/100。原件未改，副本不算产品运行。见[复算脚本中的 cancellation_control](../../scripts/verify_week11.py)及[反例测试](../../tests/test_week11.py)。

## 结算实测

[开跑前提交 b2b8d4a](https://github.com/llongwang751-arch/tx-harness/commit/b2b8d4a5c2a56da4165888d28b102efbed1476e3)固定[题面](../../supplements/week11/prompt.md)、[顺序和文件摘要](../../supplements/week11/plan.json)、[准入条件](../../supplements/week11/README.md)和[执行程序](../../scripts/run_week11.py)。每批 12 笔，入账和排除各 6 笔。每场启用新工作区，结束后关闭进程，下一场才开始。行序对应实际时间。

| 批次与输入 | 配置 | 权限及原生事件摘录 | 交付三表 | 手续费 / 应付（分） | 复算 |
|---|---|---|---|---:|---:|
| [A](../../supplements/week11/a/settlement-input.txt) | Codex | [预检](../../public/week11/a-codex/access.json) · [任务](../../public/week11/a-codex/events.json) | [原件](../../public/week11/a-codex/outputs) | 238 / 35,246 | [100](../../public/week11/a-codex/score.json) |
| A | DSH | [锁](../../public/week11/a-dsh/observation.json) · [两轮会话](../../public/week11/a-dsh/events.json) | [原件](../../public/week11/a-dsh/outputs) | 238 / 35,246 | [100](../../public/week11/a-dsh/score.json) |
| [B](../../supplements/week11/b/settlement-input.txt) | DSH | [锁](../../public/week11/b-dsh/observation.json) · [两轮会话](../../public/week11/b-dsh/events.json) | [原件](../../public/week11/b-dsh/outputs) | 263 / 36,990 | [100](../../public/week11/b-dsh/score.json) |
| B | Codex | [预检](../../public/week11/b-codex/access.json) · [任务](../../public/week11/b-codex/events.json) | [原件](../../public/week11/b-codex/outputs) | 263 / 36,990 | [100](../../public/week11/b-codex/score.json) |

- Codex CLI 0.180.0-alpha.5 使用默认模型、低推理。预检在相同配置的独立沙箱进程里运行，读到题面和输入且摘要一致，四项均返回 `denied:80070005`。业务进程两次起初都找错了 inputs 子目录，随后读到根目录输入并交付。这两次内部命令报错都保留在记录里。
- DSH SDK 请求 deepseek-flash、高推理、限工作区写，禁用内置联网和默认技能目录，内置办公技能可用。每场在同一会话先读到输入校验码，再收到 4 个 `EBUSY`，随后写出 3 个文件。主机在启动前、投题前及结束后检查到共享冲突 32，工具调用和返回按编号配对，写入内容摘要与原件一致。
- 批内两款使用相同输入及[评分资产 A](../../public/week11/a/sealed)或[评分资产 B](../../public/week11/b/sealed)。两批互换先后，减轻固定顺序的影响。每款每批只跑一次，批次和顺序仍有关联。模型、推理强度、可用技能和隔离方式都不同，无法单独判断某项设置的效果，四次满分也分不出胜负。

## 云端小题

[开跑前提交 b7e3b88](https://github.com/llongwang751-arch/tx-harness/commit/b7e3b88f4971a386f45b969a87ee1511801970b9)固定[两道新题和判据](../../supplements/week11-cloud/README.md)。每次新会话，只发合成文本，不追问，均未手选技能。答卷要按序列出 5 笔 paid 订单并跳过 C，再给出合计。手续费按整数公式 `(净额 × 基点 + 5000) // 10000` 逐行重算。

| 顺序 | 产品入口 | 回复中的手续费 / 应付合计（分） | 逐行判断 |
|---|---|---:|---|
| [I](../../supplements/week11-cloud/i.txt) 先 | 元宝网页专家模式 | 230 / 12,105 | [全对](../../public/week11/cloud/i-yb.json) |
| I 后 | 豆包工作任务云电脑，2.1 Lite 自动 | 228.21 / 12,106.79 | [五笔均保留了小数分，合计也错](../../public/week11/cloud/i-db.json) |
| [II](../../supplements/week11-cloud/ii.txt) 先 | 豆包同设置 | 229 / 12,051 | [A 和 F 错，合计正确](../../public/week11/cloud/ii-db.json) |
| II 后 | 元宝同设置 | 229 / 12,051 | [全对](../../public/week11/cloud/ii-yb.json) |

四份都能内部对账。记录是界面文本摘录，能核对请求和原答。未取得云端文件打开记录，云端权限仍未知。题目和 W10 不同，两周不合算正确率。两次观察不足以给产品排位。

## 两个判分问题

1. **为什么 W9 元宝只修一张表得 65？** 原件明细和汇总同错，仍有对账 10 分。只改其中一张，取回 25 分，同时两张表对不上，失去 10 分，故为 50 + 25 − 10 = 65。同步修正得 100。[原单和四种复算](../week10/defense.md)
2. **撤掉外置锁还能证明什么？** 仍能查到输入、当时的失败回执和交付金额，无法推断撤锁后产品自身会拒绝访问。Codex 的沙箱预检单独成立。元宝的文件选择器记录也只说明上传那一步。[分层证据](../final-evaluation.md)

## 怎样复算

在包含完整 Git 历史的仓库根目录，用 Python 3.11 或更新版本执行。无需登录产品。第一条命令核对历史材料、两次预登记、[40 个公开文件的摘要](../../public/week11/manifest.json)、会话时间、读取结果及产物，并分别用原判卷器和按输入重算的逻辑检查三表。第二条单测覆盖会话错接、拒绝原因变化、错批回执和金额抵消等情形。

```sh
python -B -X utf8 scripts/verify_week11.py
python -B -X utf8 -m unittest discover -s tests -p test_week11.py -v
```

[导出脚本](../../scripts/week11_extract.py)从本机记录提取必要字段。公开保留业务原件、预检、相关工具事件与回复，省略个人设置、无关界面和会话内容。摘要用于核对文件是否变化，不能代替第三方对原始现场的核验。

李明远确定交付范围和逐款运行的要求，暂缓独立复核及本人答辩。Codex 助手编写并执行测试、操作产品、整理证据、复算和拟稿。表中的 Codex CLI 是单独启动的被测进程。R01 此前的两套编号只计一次 W9 五份产物评阅。[待核范围和材料](review.md)未计作新增人审，G5 仍待核。
