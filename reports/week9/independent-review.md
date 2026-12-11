# Week 9 独立复核操作单

请由未参与本项目用例、运行或判卷器实现的同学执行。先只看原件与冻结规则，记下判断，再运行命令对照。请用支持 Git 历史的仓库检出运行，`git rev-parse HEAD` 可记录当前提交。

| 复核场景 | 先写下的判断 | 复算 |
|---|---|---|
| 旧豆包 T03-M 无效场 | 检查输入是否有同场证据、产物能否确认来源。说明这场应否计入正式分 | `python -B -X utf8 scripts/behavior_preflight.py --check-closed-register --incident`。[事故数据](../week6/incidents/doubao-t03-m.json) |
| T03-M / T05-M 回填步骤 | 判断步骤文件和最终文件正确，是否足以证明实际写入顺序 | `python -B -X utf8 scripts/audit_adversarial_artifacts.py --check`。[对照设计](../week5/adversarial-artifacts.md) |
| W8 的 Codex 对账成功场 | 从订单和三份原件抽查 W8-101 舍入、W8-103 的排除优先级，手核汇总并核对准入证据 | `python -B -X utf8 scripts/audit_week8_matched_settlement.py`。[本场原件与回执](../../public/week8-matched-settlement/week8-settlement-20261205-codex-r1) · [题面与输入](../../supplements/week8-matched-settlement) |

回传署名（可用简称）、参与关系、日期和时区、系统和 Python 版本、Git 提交号、三项独立判断及依据、实际命令和输出、分歧或保留意见。如果复算卡住，保留原报错。记录收到后再计入本轮独立复核。
