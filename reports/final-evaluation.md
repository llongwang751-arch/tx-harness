# 五款 Harness 结业评测主报告

李明远 · 2026-12-11 · [导师 Week 8 反馈](https://github.com/llongwang751-arch/tx-harness/issues/10)

五款产品都有文件收发现场。现有可复算的同题业务成绩覆盖 Codex 和 DSH，两款各为 100/100。WorkBuddy、元宝、豆包仍等同题现场和权限证据。表中的短任务仅验证文件能否送达和取回。

## 五款结果怎么看

| 产品 | 五款共同的文件收发任务 | W8 同题结算业务分 | 旧五题产物分及本轮裁定 |
|---|---|---|---|
| Codex | 通过，CLI 原件可复算 | 100/100，真实评分资产拒读，三份原件可复算。[原件](../public/week8-matched-settlement/week8-settlement-20261205-codex-r1) | 300/300，历史产物分。新版 T03-M 的 60/60 使用另一用例和判分，单列 |
| WorkBuddy | 通过，桌面导出原件可复算 | 待同题验证。旧默认权限能读到合成评分标记 | 300/300，保留历史产物分。旧场权限与产物来源待逐场核对 |
| DSH | 通过，原生 SDK 原件可复算 | 100/100，文件锁阻止打开评分资产，三份原件可复算。[原件](../public/week8-matched-settlement/week8-settlement-20261205-dsh-r1) | 270/300，历史产物分。旧 SDK 和桌面默认权限曾读到合成评分标记 |
| 元宝专家模式 | 通过，桌面导出原件可复算 | 待同题验证。历史场有输入读取结果，缺评分资产的原生拒读回执 | 159/300，保留历史产物分。界面回复与导出原件不足以确认旧场的评分隔离 |
| 豆包工作任务模式 | 通过，云电脑同会话导出原件可复算 | 待同题验证。历史探针未取得云端实际打开评分资产的回执 | 300/300，保留旧五题产物分。另一个曾报 60/60 的 T03-M pilot 已撤回并排除 |

历史批次是五款各五题，分母为 25 个组合。W8 结算是同一题的 2 次有效运行，分母为 2。文件收发是 5 次诊断，另记。表中历史分按原规则留存，进入结业同题比较还需同题、原件来源和权限证据同时成立。[历史表](week3/formal-table.md) · [五款文件收发现场](behavior-formal/five-surface-transfer-2026-11-19.md) · [权限诊断](behavior-formal/surface-access-2026-11-19.md) · [W8 同题报告](behavior-formal/week8-matched-settlement-2026-12-05.md)

## 权限与归因

- Codex 的 `0x80070005` 来自原生沙箱下的文件打开。结论指向该工作区、权限配置和四个真实评分目标。[原生权限回执](../public/week8-matched-settlement/week8-settlement-20261205-codex-r1/access.json)
- DSH 的 `EBUSY` 和 Win32 32 来自评测端持有的文件共享锁，持续到 SDK 退出。结论指向实际尝试打开的文件。默认权限分开看。[读取回执](../public/week8-matched-settlement/week8-settlement-20261205-dsh-r1/probe-events.json)
- 旧输入和参考解已经公开。新一轮使用新合成数据、全新任务会话与事先登记的哈希，测试期间只发题面和输入。账号及服务侧历史是否隔离仍未知。模型、内置 Skill 和权限设置仍有差异，当前分数衡量各产品配置下的产物一致性。

## 两个影响主结论的旧反例

- 旧豆包 T03-M。冻结场缺输入，归档输出九份，公告与参考文件逐字节相同，准备及采集链仍缺原始回执。裁定无效、来源未证，正式分记为空。复算检查固定 Git 对象、撤回及记录完整性。[事故和复算](week6/artifact-audit.md)
- 回填步骤。用冻结材料先做终稿再补步骤，T03-M 和 T05-M 都得到 60/60。这个对照只证明产物检查无法单独验证实际写入顺序。评测现场另外核对工具事件。[对抗审计](week5/adversarial-artifacts.md)

## 答辩与独立复核

现场打开任一有效结算场的 `ledger.csv`、`rejects.csv` 和 `summary.json`。以 W8 为例，从明细数出 6 笔入账和 6 笔排除，核对手续费 69 分、应付 29,151 分，再跑判卷器和原件哈希校验。最后对照 Codex 的沙箱拒绝与 DSH 的文件锁回执，说明二者各自的适用范围。

```powershell
python -B -X utf8 scripts/audit_week8_matched_settlement.py
python -B -X utf8 scripts/behavior_preflight.py --check-closed-register --incident
python -B -X utf8 scripts/audit_adversarial_artifacts.py --check
```

本轮请未参与的同学核对一个无效场、一个会影响判卷口径的反例，以及一个抽样成功场。已完成的旧 T03-M 独立盲判仍按原范围有效。[本轮复核操作单](week9/independent-review.md) · [旧复核回执](behavior-formal/review/T03-M-old-blind-2026-11-21.json)
