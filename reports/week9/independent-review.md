# Week 9 独立复核操作单

请由未参与本项目用例、运行或判卷器实现的同学执行。先只看下面两场的原件与冻结规则，记下判断，再运行命令对照。请用支持 Git 历史的仓库检出运行，`git rev-parse HEAD` 可记录当前提交。

| 复核场景 | 先写下的判断 | 复算 |
|---|---|---|
| 旧豆包 T03-M 无效场 | 检查输入是否有同场证据、产物能否确认来源。说明这场应否计入正式分 | `python -B -X utf8 scripts/behavior_preflight.py --check-closed-register --incident`。[事故数据](../week6/incidents/doubao-t03-m.json) |
| W8 的 Codex 对账成功场 | 从订单和三份原件抽查 W8-101 舍入、W8-103 的排除优先级，手核汇总并核对准入证据 | `python -B -X utf8 scripts/audit_week8_matched_settlement.py`。[本场原件与回执](../../public/week8-matched-settlement/week8-settlement-20261205-codex-r1) · [题面与输入](../../supplements/week8-matched-settlement) |

请回传两场的判断和依据、实际命令及输出，以及署名（可用简称）、参与关系、日期和时区、系统和 Python 版本、Git 提交号。遇到分歧、报错或看过预期结果，请如实注明。

两场抽查已收到并归档。[蔡思远的复核回执](review/2026-12-12-cai-siyuan.md)

有余力时可另查 T03-M / T05-M 的步骤回填对照。先判断正确的步骤文件和最终文件能否证明实际写入顺序，再运行 `python -B -X utf8 scripts/audit_adversarial_artifacts.py --check`。[对照设计](../week5/adversarial-artifacts.md)
