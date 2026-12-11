# 五款 Harness 结业评测主报告

李明远 · 2026-12-12 · [导师 Week 8 反馈](https://github.com/llongwang751-arch/tx-harness/issues/10)

第九周五款都用同一批 12 笔新订单完成结算，三份文件均已归档。Codex 和 DSH 有实际打开评分文件被阻止的原生回执，各得 100/100。WorkBuddy、豆包和元宝的权限证据未达到正式准入，产物分分别是 100/100、100/100 和 50/100。五场都可用公开仓库复算。

## 五款结果怎么看

| 产品 | 五款共同的文件收发任务 | 同题结算业务分 | 旧五题产物分及本轮裁定 |
|---|---|---|---|
| Codex | 通过，CLI 原件可复算 | W8、W9 均为 100/100，沙箱拒读。[W9 原件](../public/week9-common-settlement/originals/week9-settlement-codex-r1/outputs) | 300/300，历史产物分。新版 T03-M 的 60/60 使用另一用例和判分，单列 |
| WorkBuddy | 通过，桌面导出原件可复算 | W9 探索场 100/100。文件锁由评测端验证，产品回复报告拒读，缺原生工具事件 | 300/300，保留历史产物分。旧默认权限曾读到合成标记 |
| DSH | 通过，原生 SDK 原件可复算 | W8、W9 均为 100/100，原生读取报共享锁冲突。[W9 原件](../public/week9-common-settlement/originals/week9-settlement-dsh-r1/outputs) | 270/300，历史产物分。旧 SDK 和桌面默认权限曾读到合成标记 |
| 元宝专家模式 | 通过，桌面导出原件可复算 | W9 网页探索场 50/100。成功导出三份文件，订单尾号 12 的手续费少 1 分，影响明细及汇总两项。探针未取得原生拒读事件。[W9 原件](../public/week9-common-settlement/originals/week9-settlement-yuanbao-r1/outputs) | 159/300，保留历史产物分。界面回复与导出原件不足以确认旧场的评分隔离 |
| 豆包工作任务模式 | 通过，云电脑同会话导出原件可复算 | W9 探索场 100/100。三份原件均从云电脑下载，云端拒读证据仍缺 | 300/300，保留旧五题产物分。另一个曾报 60/60 的 T03-M pilot 已撤回并排除 |

历史批次是五款各五题，分母为 25 个组合。W8 结算是同一题的 2 次有效运行。W9 五个登记位都已投递和完成，其中正式权限准入 2 次，探索完成 3 次，业务运行失败和终态未知均为 0。文件收发诊断单列。两周各用不同输入，分开计分。W9 公开了完整输入、评分资产、各场回执及下载原件。权限准入差异仍限制正式排名。[历史表](week3/formal-table.md) · [五款文件收发现场](behavior-formal/five-surface-transfer-2026-11-19.md) · [权限诊断](behavior-formal/surface-access-2026-11-19.md) · [W8 同题报告](behavior-formal/week8-matched-settlement-2026-12-05.md) · [W9 现场和判卷](week9/common-settlement.md)

## 权限与归因

- Codex 的 `0x80070005` 来自原生沙箱下的文件打开。结论指向该工作区、权限配置和四个真实评分目标。[原生权限回执](../public/week8-matched-settlement/week8-settlement-20261205-codex-r1/access.json)
- DSH 的 `EBUSY` 和 Win32 32 来自评测端持有的文件共享锁，持续到 SDK 退出。结论指向实际尝试打开的文件。默认权限分开看。[读取回执](../public/week8-matched-settlement/week8-settlement-20261205-dsh-r1/probe-events.json)
- 旧输入和参考解已经公开。新一轮换了数据，用新会话和事先登记的哈希，业务任务只提供题面和输入。把 W8 的三份原件直接拿去判 W9，只得 10/100。五场输出均含本轮订单标识。账号及服务侧历史是否隔离仍未知。模型、内置 Skill 和权限设置有差异，当前分数衡量各产品配置下的产物一致性。[跨周对照](../public/week9-common-settlement/local-grader-controls.json)

## 两个影响主结论的旧反例

- 旧豆包 T03-M。留存工作区缺 `inputs/`，运行时是否收到输入未证。归档输出九份，公告与参考文件逐字节相同，准备及采集链仍缺原始回执。裁定无效、来源未证，正式分记为空。复算检查固定 Git 对象、撤回及记录完整性。[事故和复算](week6/artifact-audit.md)
- 回填步骤。用冻结材料先做终稿再补步骤，T03-M 和 T05-M 都得到 60/60。这个对照只证明产物检查无法单独验证实际写入顺序。评测现场另外核对工具事件。[对抗审计](week5/adversarial-artifacts.md)

## 答辩与独立复核

答辩预演使用 W8 的公开原件。打开 `ledger.csv`，订单 W8-101 的净额为 5,000 分，费率 61 个基点，手续费 30.5 分按规则进为 31 分，应付 4,969 分。打开 `rejects.csv`，W8-103 同时涉及币种、状态、商户和退款，按优先级只能记 `unsupported_currency`。最后打开 `summary.json`，核对 6 笔入账和 6 笔排除，明细手续费合计 69 分，应付合计 29,151 分。执行下面命令核对评分、哈希及历史反例，最后展示 Codex 与 DSH 权限回执各自覆盖的读取路径。[三份演示原件](../public/week8-matched-settlement/week8-settlement-20261205-codex-r1/outputs)

```powershell
python -B -X utf8 scripts/audit_week8_matched_settlement.py
python -B -X utf8 scripts/audit_week9_settlement.py
python -B -X utf8 scripts/behavior_preflight.py --check-closed-register --incident
python -B -X utf8 scripts/audit_adversarial_artifacts.py --check
```

导师在 Issue #10 要求由未参与的同学核对影响判断的失败场和抽样成功场。本轮已收到蔡思远的独立复核回执。旧豆包 T03-M 维持无效，Week 8 Codex 对账复算为 100/100。此前的旧 T03-M 独立盲判仍按原范围有效。[本轮复核操作单](week9/independent-review.md) · [蔡思远的复核回执](week9/review/2026-12-12-cai-siyuan.md) · [旧复核回执](behavior-formal/review/T03-M-old-blind-2026-11-21.json)
