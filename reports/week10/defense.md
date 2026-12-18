# 三分钟答辩准备稿｜为什么错一笔会扣 50 分

仅供揭盲后演示。五场揭盲后的[评分与权限核对](second-pass.md)已经完成，另收到 [R01 的五份盲核判断](README.md)，权限意见单列。当前仅完成脚本演练和材料准备。

在仓库根目录执行 `python -B -X utf8 scripts/week10_defense.py`。先看 WorkBuddy 的同会话检查，再对照 W9 的[输入](../../public/week9-common-settlement/participant-input/settlement-input.txt)、[三份下载文件](../../public/week9-common-settlement/originals/week9-settlement-yuanbao-r1/outputs)和[原回复摘录](../../public/week9-common-settlement/receipts/yuanbao-history.json)。

## 0 至 45 秒　核对权限

上周的 WorkBuddy 权限检查和结算分属两个会话。这次我只开一个新任务，第一条指令核验输入和四份评分文件，第二条指令才发业务题。[会话记录](../../public/week10-workbuddy/desktop.json)中第 1 行和第 11 行的会话标识一致，工具调用和返回也能配对。阻止读取的机制来自评测机的共享锁。换掉外部文件锁，还能不能挡住读取，这次没有验证。

## 45 至 120 秒　逐字段算一笔

W9 元宝尾号 12 的商户是 K9-B，费率 250 个基点。原始金额 2,140 分减退款 200 分，基数 1,940 分。手续费等于 1,940 × 250 ÷ 10,000，得 48.5 分，按题意取 49 分。应付 1,940 − 49，得 1,891 分。

| 文件和字段 | 原件 | 重算 | 影响 |
|---|---:|---:|---|
| ledger.csv 的 fee_cents | 48 | 49 | 少收 1 分 |
| ledger.csv 的 payable_cents | 1,892 | 1,891 | 多付 1 分 |
| summary.json 的 eligible_count | 6 | 6 | 入账笔数一致 |
| summary.json 的 rejected_count | 6 | 6 | 排除笔数一致 |
| summary.json 的 total_fee_cents | 221 | 222 | 其余五笔合计 173 分 |
| summary.json 的 total_payable_cents | 34,464 | 34,463 | 其余五笔合计 32,572 分 |

六笔排除的顺序和理由均正确。比如尾号 03 同时违反多条规则，币种优先，所以只记 unsupported_currency。

## 120 至 180 秒　说明扣分和归因

明细、汇总各错一项，按[冻结权重](../../public/week9-common-settlement/grader-assets/rubric.json)分别扣 25 分。订单次序、排除和内部对账仍得 20＋20＋10 分。临时副本只修一处会失去对账的 10 分，得到 65 分。两处同步修正得到 100 分。原场仍为 50 分，六笔入账只有一笔金额有误。

| 环节 | 证据能支持到哪里 |
|---|---|
| 模型 | [两组对照](../week9/followup.md)都把 48.5 算对。其他订单仍有错误，无法确认具体的推理或取整方法 |
| 内置 Skill | 缺少可核对的调用轨迹和同模型开关对照，无法确认是否参与计算或改写数值 |
| 导出器 | 可见回复与下载文件已经一致，单靠下载时转换解释不了差异。两者可能共用上游数据，无法区分导出前处理和计算阶段 |
| Harness | 可核对附件交付、会话、工具调用和权限范围。不同模型、Skill 及运行环境还没固定，不能把本次金额差异单独归给 Harness |
