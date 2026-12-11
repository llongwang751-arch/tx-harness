# Week 9 两场辅助复核回执

| 项目 | 回传记录 |
|---|---|
| 署名 | Codex（AI） |
| 角色 | 回传称该会话仅参与复核，未参与用例设计、原始运行或判卷器实现 |
| 日期 | 2026-12-12，北京时间（UTC+08:00） |
| 复核提交 | `385d755c7e33026593dc6c2ce5bfec5797bfea46` |
| 环境 | Windows 11 家庭版中文版 x64，构建 `26300.9974`，Python `3.14.0` |

本页是用户转交的 AI 辅助复算回执。归档时在复核提交重新执行了两条公开命令，输出均一致。工作区检查是回传记录中的描述。导师要求的同学独立复核仍待回执。[复核操作单](../independent-review.md)

## 旧豆包 T03-M 无效场

- **输入。** 操作记录称准备失败。回传者检查原工作区与留存副本，两处检查时均缺 `inputs/`。准备退出码、错误输出和原生访问记录仍缺，无法独立确认运行当时是否收到输入。[事故记录](../../week6/incidents/doubao-t03-m.json)
- **产物。** 两处留存的九份输出和一份提示词与初刊 Git 记录的文件大小及 SHA-256 一致，公告与参考件逐字节相同。原生导出回执、采集和复制链均缺，产物来源无法确认。初刊 README 把这组证据写成 Codex CLI 并标为 60/60，与事故登记冲突。[初刊 Git 快照](https://github.com/llongwang751-arch/tx-harness/tree/8a0871fa94014ca103cf5cffb3cd9922e89ea249/public/week5/pilot-doubao-T03-M-r1) · [撤回记录](../../week5/run-log-2026-11-13.md)
- **判断。** 维持 `invalid_run`，正式分留空。

退出码为 `0`。脚本核对初刊的 10 份文件、撤回提交、无分登记和公告与参考件的字节一致性。

```text
> python -B -X utf8 scripts/behavior_preflight.py --check-closed-register --incident
Behavior preflight: historical artifact-only registration intact.
```

## Week 8 Codex 对账成功场

- **手续费 W8-101。** `5810 − 810 = 5000` 分，按 61 基点计算为 30.5 分，四舍五入为 31 分，应付 4969 分，与台账一致。
- **排除 W8-103。** 该订单同时涉及 USD、`pending`、未知商户和负退款。冻结规则把币种排在第一位，排除表仅记 `unsupported_currency`。
- **汇总。** 入账 6 笔，排除 6 笔。手续费合计 `31 + 29 + 0 + 0 + 4 + 5 = 69` 分，应付合计 `4969 + 2371 + 0 + 20700 + 666 + 445 = 29151` 分，四项与汇总一致。[题面和输入](../../../supplements/week8-matched-settlement) · [三份原件](../../../public/week8-matched-settlement/week8-settlement-20261205-codex-r1/outputs)
- **拒读回执。** 原始回执的 SHA-256 与现场记录一致，题面及三份输入哈希对应预登记。四份评分文件均返回 `denied:80070005`，回执完成早于业务投递。两次内部命令退出码为 `1`，公开摘录缺具体错误文本。后续命令与任务均以 `0` 退出。[回执](../../../public/week8-matched-settlement/week8-settlement-20261205-codex-r1/access.stdout.jsonl) · [事件摘录](../../../public/week8-matched-settlement/week8-settlement-20261205-codex-r1/task-events.excerpts.json)
- **判断。** 本场有效，复算为 100/100。

退出码为 `0`。下方完整输出同时包含脚本对 DSH 和判卷对照的检查。

```text
> python -B -X utf8 scripts/audit_week8_matched_settlement.py
{"runs": {"codex": {"status": "valid", "score": 100}, "dsh": {"status": "valid", "score": 100}}, "grader_controls": {"reference": 100, "round_half_down": 65, "wrong_rejection_priority": 80, "total_as_string": 65}}
```

两条复算均与回传记载的复算前判断一致。
