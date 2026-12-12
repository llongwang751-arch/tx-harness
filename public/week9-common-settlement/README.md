# Week 9 公开复算材料

首版 [results.json](results.json) 中的五场状态保持原样。12 月 12 日找回的 WorkBuddy 前置权限事件、云端诊断、原会话摘录和两组舍入回复均在 [receipts](receipts)，见[证据范围与实验说明](../../reports/week9/followup.md)。补证不覆盖原始登记。脚本按提交 `069f089` 核对已发布的原件与回执。

五款都接收了 [同一份合成输入](participant-input/settlement-input.txt)。[现场与扣分说明](../../reports/week9/common-settlement.md) 列出投递、完成、取件和准入依据。[逐场回执](results.json) 将每份文件的 SHA-256 与对应运行绑定。

在保留 Git 历史的仓库检出中执行：

```powershell
python -B -X utf8 scripts/audit_week9_settlement.py
python -B -X utf8 scripts/week9_defense.py
```

脚本会核对事前登记、输入与四份评分资产的 SHA-256、权限回执和 15 份产物，再用同一判卷器重算。可单独复算元宝：

```powershell
python -B -X utf8 public/week9-common-settlement/grader-assets/grader.py --outputs public/week9-common-settlement/originals/week9-settlement-yuanbao-r1/outputs
```

现场记录由操作者采集。元宝两份 CSV 来自文件卡的 CSV 导出，JSON 来自文件卡的本地下载，仓库保留下载字节。权限回执分开标明系统事件、操作者核验与产品回复。产物分用于检查业务文件，只有取得原生拒读证据的场次通过正式权限准入。[事前协议](../../supplements/week9-common-settlement/protocol.md)
