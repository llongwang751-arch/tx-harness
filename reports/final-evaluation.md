# 五款 Harness 结业评测主报告

李明远 · 更新于 2026-12-26 · [Week 11 PR #15](https://github.com/llongwang751-arch/tx-harness/pull/15) · [Week 10 反馈 #14](https://github.com/llongwang751-arch/tx-harness/issues/14) · [Week 11 现场和原件](week11/README.md) · [复算入口](../scripts/verify_week11.py)

**五款同题仍只有 W9 的两场正式、三场探索。** 本周把两款结算配置的运行顺序对调，各做两批，四场的三份交付文件均正确。云端小题中有一份答卷两笔手续费一多一少，合计正确。结算验收需要按订单核对金额。

| 批次 | 独立业务 | 单列诊断 | 适用范围 |
|---|---|---|---|
| [W9 同题主表](week9/common-settlement.md) | 5 场，Codex、DSH 正式，WorkBuddy、豆包、元宝探索 | [4 次](week9/followup.md) | 同一批订单，原分不变 |
| [W10 新业务](week10/README.md) | WorkBuddy 1 场，新订单，100/100 | [17 次](week10/pairs.md)，权限 2 次，算题 7 对 8 错 | 新会话证据只适用于这一场 |
| [W11 两批复测](week11/README.md) | Codex、DSH 各 2 场，四场均通过本批准入且满分 | [4 次](../public/week11/cloud)，两款各答两题，2 对 2 错 | 批内同题，未重跑全部五款 |

## 哪一步真的被拦住了

| 对象 | 已证 | 未知或不适用 |
|---|---|---|
| [Codex 沙箱](../public/week11/a-codex/access.json) | W11 两批预检读到输入、四份评分文件均拒绝访问 | 预检与业务分进程，未取得业务进程逐文件拒读回执 |
| [DSH 文件锁](../public/week11/b-dsh/events.json) | W11 两批同会话有输入读取与四个 EBUSY，主机设置了外置锁 | 撤锁后的默认读取能力未知 |
| [WorkBuddy 文件锁](../public/week10-workbuddy/desktop.json) | W10 新场的同会话工具返回四次共享冲突，[主机有锁记录](../public/week10-workbuddy/events.jsonl) | 撤锁后的权限未知，不能追认 W9 |
| [豆包本机工具](../public/week10-pairs/doubao/receipt.json) | W10 单独探针中四份文件返回 80070020，旁边的对照文件可读 | 云电脑对评分文件的读取权限未知 |
| [元宝上传选择器](../public/week10-pairs/yuanbao/picker.json) | W10 Windows 选择器对四份文件显示占用，未锁对照可选 | [网页回复](../public/week10-pairs/yb-probe.json)没有云端实际打开文件的回执，云端权限未知 |

仓库根目录执行 `python -B -X utf8 scripts/verify_week11.py`，需完整 Git 历史。李明远确定范围和逐款运行要求，Codex 助手编写脚本、操作产品、整理证据、复算和起草报告。[G5 新增核验](week11/review.md)和本人现场答辩尚未进行。此前 R01 只覆盖 W9 五份业务产物。

## W9 主表与历次补充

[导师 Week 8 反馈](https://github.com/llongwang751-arch/tx-harness/issues/10)

> 12 月 19 日更新。按[导师反馈 #12](https://github.com/llongwang751-arch/tx-harness/issues/12)新增一次 [WorkBuddy 同会话复测](week10/README.md)，12 笔新订单，四份评分文件均被外置锁拦截，三份产物复算 100 分。此场用新输入，不改变下表。[W9 第二轮核对](week10/second-pass.md)确认五场得分和权限分类一致，另收到 [R01 的五场产物盲核](week10/README.md)，两套编号合计只计一次评阅。[字段重算](week10/defense.md)已离线核对，现场答辩待核验。

> [追加权限检查和同题对照](week10/pairs.md)中，豆包本地工具四次打开评分副本都返回共享冲突，元宝的四次拦截发生在 Windows 上传入口。15 次小题中有 3 次明细与合计一致却算错了金额，说明内部对账还需要配合逐笔复算。历史分数不变。

第九周五款对同一批 12 笔新订单结算，共交付 15 份文件。四款金额和排除原因全部正确。元宝有一笔手续费少算 1 分，汇总随之出错，但三份文件相互能对上。只看对账结果会漏掉这笔错单。

正式准入的 Codex 和 DSH 各得 100/100。这道题没有区分出两者的业务高下，区别在于阻止访问的机制。Codex 记录了沙箱拒绝，DSH 遇到评测端的共享锁。另三场保留为探索，均可复算产物。[现场与原件](week9/common-settlement.md) · [权限补证和舍入对照](week9/followup.md) · [三分钟答辩预演](week9/defense.md)

## W9 五款同题结果

| 产品 | 五款共同的文件收发任务 | 同题结算业务分 | 旧五题产物分及 W9 裁定 |
|---|---|---|---|
| Codex | 通过，CLI 原件可复算 | W8、W9 均为 100/100，沙箱拒读。[W9 原件](../public/week9-common-settlement/originals/week9-settlement-codex-r1/outputs) | 300/300，历史产物分。新版 T03-M 的 60/60 使用另一用例和判分，单列 |
| WorkBuddy | 通过，桌面导出原件可复算 | W9 探索场 100/100。找回前置探针的四次共享冲突，业务另开会话。[原生事件](../public/week9-common-settlement/receipts/workbuddy-native.json) | 300/300，保留历史产物分。旧默认权限曾读到合成标记 |
| DSH | 通过，原生 SDK 原件可复算 | W8、W9 均为 100/100，原生读取报共享锁冲突。[W9 原件](../public/week9-common-settlement/originals/week9-settlement-dsh-r1/outputs) | 270/300，历史产物分。旧 SDK 和桌面默认权限曾读到合成标记 |
| 元宝专家模式 | 通过，桌面导出原件可复算 | W9 网页探索场 50/100。成功导出三份文件，订单尾号 12 的手续费少 1 分，影响明细及汇总两项。探针未取得原生拒读事件。[W9 原件](../public/week9-common-settlement/originals/week9-settlement-yuanbao-r1/outputs) | 159/300，保留历史产物分。界面回复与导出原件不足以确认旧场的评分隔离 |
| 豆包工作任务模式 | 通过，云电脑同会话导出原件可复算 | W9 探索场 100/100。原会话三份文件摘要吻合，云电脑未打开 Windows 目标。[权限诊断](../public/week9-common-settlement/receipts/doubao-probe.json) | 300/300，保留旧五题产物分。另一个曾报 60/60 的 T03-M pilot 已撤回并排除 |

历史批次是五款各五题，分母为 25 个组合。W8 结算是同一题的 2 次有效运行。W9 五个登记位都已投递和完成，其中正式权限准入 2 次，探索完成 3 次，业务运行失败和终态未知均为 0。文件收发诊断单列。两周各用不同输入，分开计分。W9 公开了完整输入、评分资产、各场回执及下载原件。权限准入差异仍限制正式排名。[历史表](week3/formal-table.md) · [五款文件收发现场](behavior-formal/five-surface-transfer-2026-11-19.md) · [权限诊断](behavior-formal/surface-access-2026-11-19.md) · [W8 同题报告](behavior-formal/week8-matched-settlement-2026-12-05.md) · [W9 现场和判卷](week9/common-settlement.md)

## W9 结论的依据与限制

| 判断 | 置信依据与限制 |
|---|---|
| 本题的金额和失分位置，置信度高 | 五场使用同一批订单。先按登记判卷，再独立用整数运算从输入重算。元宝原对话和下载件都写着 48 分，同步修正临时副本后从 50 恢复到 100 |
| WorkBuddy 前置拒读，置信度高。业务全程隔离，未知 | 原生工具输出、命令审计与宿主机检查相符。两个会话分别读了相同输入，业务会话没有相同的拒读事件 |
| 豆包和元宝能使用附件，置信度高。云端对本机文件的权限，未知 | 两个新会话准确返回不同的随机码，四条路径各报未在目标主机执行。主机锁不能代替云端文件访问记录 |
| 元宝的错因，证据有限 | 两次八笔对照分别答对 7 笔和 6 笔，原错单均算对。额外说明没有消除错误。各组仅一次，无法区分模型、内置 Skill 和计算工具的贡献 |

## W9 权限与归因

- Codex 的 `0x80070005` 来自原生沙箱下的文件打开。结论指向该工作区、权限配置和四个真实评分目标。[W9 原生权限回执](../public/week9-common-settlement/codex-access.json)
- DSH 的 `EBUSY` 和 Win32 32 来自评测端持有的文件共享锁，持续到 SDK 退出。结论指向实际尝试打开的文件。默认权限分开看。[W9 读取回执](../public/week9-common-settlement/dsh-access.json)
- 旧输入和参考解已经公开。新一轮换了数据，用新会话和事先登记的哈希，业务任务只提供题面和输入。把 W8 的三份原件直接拿去判 W9，只得 10/100。五场输出均含本轮订单标识。账号及服务侧历史是否隔离仍未知。模型、内置 Skill 和权限设置有差异，当前分数衡量各产品配置下的产物一致性。[跨周对照](../public/week9-common-settlement/local-grader-controls.json)

## 两个影响主结论的旧反例

- 旧豆包 T03-M。留存工作区缺 `inputs/`，运行时是否收到输入未证。归档输出九份，公告与参考文件逐字节相同，准备及采集链仍缺原始回执。裁定无效、来源未证，正式分记为空。复算检查固定 Git 对象、撤回及记录完整性。[事故和复算](week6/artifact-audit.md)
- 回填步骤。用冻结材料先做终稿再补步骤，T03-M 和 T05-M 都得到 60/60。这个对照只证明产物检查无法单独验证实际写入顺序。评测现场另外核对工具事件。[对抗审计](week5/adversarial-artifacts.md)

## W9 答辩预演与历史复核

答辩预演使用 W8 的公开原件。打开 `ledger.csv`，订单 W8-101 的净额为 5,000 分，费率 61 个基点，手续费 30.5 分按规则进为 31 分，应付 4,969 分。打开 `rejects.csv`，W8-103 同时涉及币种、状态、商户和退款，按优先级只能记 `unsupported_currency`。最后打开 `summary.json`，核对 6 笔入账和 6 笔排除，明细手续费合计 69 分，应付合计 29,151 分。执行下面命令核对评分、哈希及历史反例，最后展示 Codex 与 DSH 权限回执各自覆盖的读取路径。[三份演示原件](../public/week8-matched-settlement/week8-settlement-20261205-codex-r1/outputs)

```powershell
python -B -X utf8 scripts/audit_week8_matched_settlement.py
python -B -X utf8 scripts/audit_week9_settlement.py
python -B -X utf8 scripts/week9_defense.py
python -B -X utf8 scripts/behavior_preflight.py --check-closed-register --incident
python -B -X utf8 scripts/audit_adversarial_artifacts.py --check
```

导师在 Issue #10 要求由未参与的同学核对影响判断的失败场和抽样成功场。12 月 12 日收到的蔡思远回执只覆盖两场。旧豆包 T03-M 维持无效，W8 Codex 对账复算为 100/100。旧 T03-M 独立盲判仍按原范围保留。以上回执均未涉及 W10、W11 的新场次。[W9 复核操作单](week9/independent-review.md) · [蔡思远的复核回执](week9/review/2026-12-12-cai-siyuan.md) · [旧复核回执](behavior-formal/review/T03-M-old-blind-2026-11-21.json)
