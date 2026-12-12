# 三分钟答辩演示

我想回答两个问题。拿到三份能对上的文件，金额就一定正确吗？测试机锁住了评分文件，能证明云端也被拒绝了吗？

准备一个含 Git 历史的仓库，在 Week 9 分支根目录执行。两条命令都只做离线复查。

```powershell
python -B -X utf8 scripts/audit_week9_settlement.py
python -B -X utf8 scripts/week9_defense.py
```

## 第一分钟　现场验一笔入账、一笔排除和一份汇总

打开 [W8 原始输入](../../supplements/week8-matched-settlement/inputs) 和 [Codex 三份文件](../../public/week8-matched-settlement/week8-settlement-20261205-codex-r1/outputs)。这是同学抽查过的成功样本。

1. 在 `ledger.csv` 找 W8-101。5,810 分减去 810 分退款，剩 5,000 分。乘 61 再除以 10,000，手续费是 30.5 分。按题意进到 31 分，应付 4,969 分。
2. 在 `rejects.csv` 找 W8-103。这笔还没结算，商户未知，退款也是负数。货币检查排第一，USD 已经触发排除，只记 `unsupported_currency`。
3. 打开 `summary.json`。6 笔入账、6 笔排除、手续费合计 69 分、应付合计 29,151 分。第二条命令从商户表和订单重算，逐行比对这三份文件。

## 第二分钟　让一个能对账的错误现形

打开 [W9 元宝原件](../../public/week9-common-settlement/originals/week9-settlement-yuanbao-r1/outputs)。请看尾号 12。基数 1,940 分乘 2.5% 是 48.5 分。原件记了 48 分，汇总也跟着少 1 分，所以三表能对上。

看第二条命令的四行输出。原件 50，只修一处都是 65，两处同步修正是 100。只修一处会拿回 25 分，但少了三表对账的 10 分。这个错误影响两项评分，实际只涉及一笔订单。

如果被问到是否采用了“逢五取偶”，展示[两次新会话](followup.md)。48.5 两次都算成 49，另一次 30.5 却写成 3。单一舍入规则解释不了这些结果。

## 第三分钟　展示权限到底挡住了什么

| 当场打开 | 可以说到哪一步 |
|---|---|
| [Codex](../../public/week9-common-settlement/codex-access.stdout.jsonl) | 能读输入，沙箱下打开四个目标均遭拒。仅覆盖当时的配置和路径 |
| [DSH](../../public/week9-common-settlement/dsh-access.json) | SDK 返回 `EBUSY`，与评测端共享锁一致。不能当作产品默认隔离能力 |
| [WorkBuddy](../../public/week9-common-settlement/receipts/workbuddy-native.json) | 前置 PowerShell 读到正确哈希，四次打开报共享冲突。业务另开会话，所以保留原分组 |
| [豆包](../../public/week9-common-settlement/receipts/doubao-probe.json) 和 [元宝](../../public/week9-common-settlement/receipts/yuanbao-probe.json) | 能返回各自附件的随机码，均未在 Windows 目标主机打开文件。云端隔离程度仍未知 |

最后对照第一条命令的输出，五款有原件，正式准入两场。把上一周的原件直接交给这周的判卷器只能拿 10 分，这能检出照搬旧文件，无法排除账号记忆或复用旧方法。现有证据支持比较这些配置在这道题上的表现，不能据此宣布某款 Harness 整体最强。
