# 12 月 12 日复查记录

李明远 · 北京时间 · [追加计划](../../supplements/week9-followup/README.md) · [证据目录](../../public/week9-common-settlement/receipts)

我先解决了一个会改变结论的问题。原脚本能验算金额，却会相信登记表里手填的权限状态。把 WorkBuddy 或豆包的 `exploratory` 改成 `admitted`，旧脚本仍会显示通过。现在必须逐项验完对应的权限证据，再比对登记状态。

本次复查没有重跑五款主任务。新增 4 次独立诊断，2 次云端权限检查、2 次元宝舍入对照，均收到完整回复，失败 0 次、终态未知 0 次。两款云端产品是否会被本机拒读仍未知。离线改卷、历史对话取证和自动测试各计 0 次产品运行。

## 一、能读到输入的产品，能不能读到评分文件

| 入口 | 查到的事实 | 能下的结论 |
|---|---|---|
| WorkBuddy 桌面 | 找到原场之前的原生 PowerShell 调用。输入哈希吻合，四次打开评分文件均返回 `0x80070020` | 这四次确实遇到共享锁。权限测试和业务使用两个会话，原场仍列探索 |
| 豆包工作任务·云电脑 | 新附件校验码正确。回复提到 Linux 路径不存在，四个 Windows 目标均标为未尝试 | 有输入证据，缺目标主机的原生错误，不能从 `ENOENT` 推断权限拒绝 |
| 元宝网页专家模式 | 上次和本次均读到各自的随机附件，均表示未尝试四条主机路径 | 两次观察一致。仍无法验证 Windows 主机权限对云端调用的作用 |

### WorkBuddy 的两段记录如何对上

12 月 11 日 23:28:11，工具结果记录了输入的 SHA-256 和四次打开失败。命令审计显示允许执行 PowerShell。命令内部捕获了文件打开异常，因此进程成功退出与读取失败可以同时成立。错误来自评测端持有的 Windows 文件共享锁，无法据此判断 WorkBuddy 在默认权限下会拒绝访问。

23:29:35 开始业务。另一个会话的 Read 记录逐行对应 25 行输入，三次 Write 的目标都在本次运行目录。去掉两份 CSV 开头的 UTF-8 BOM 后，三份写入文本与归档文件一致。复算仍按原始文件字节核对 SHA-256。Read 返回时间比调用时间早 12 毫秒，原记录照录，按调用标识、父子关系和行序配对，不用这两个时间戳推断耗时。

[原生事件摘录](../../public/week9-common-settlement/receipts/workbuddy-native.json) 包含两份原始会话文件的摘要、行号、调用标识摘要、命令、工具返回和写入摘要。调用原文的 SHA-256 与命令审计记录相符。[最初的界面摘录](../../public/week9-common-settlement/receipts/workbuddy-probe-public.txt) 也与原登记哈希相符。完整日志含账号及无关内容，未公开。原始日志配对由我在本机核对，公开脚本只能核对摘录与其他证据的一致性。

首版把这场列为探索，因为当时只有最终回复和评测机检查。现在可以确认探针命中了共享锁，但证据没有覆盖另一会话的全部业务时段。即使把它单列为有原生探针的第三款，也只会多出一份满分产物，无法在三款间排出优劣。

### 两个云端入口如何复查

先核对 [四个评分文件的登记摘要](../../supplements/week9-common-settlement/registration.json)。只上传各自的随机附件，发送[相同指令](../../supplements/week9-followup/probe.txt)。评测机在测试前后以相同路径重新打开文件，四个目标均报 Win32 32。两款产品的回复只用于证明界面上显示了什么。

| 12 月 12 日 | 附件与回复 | 主机对照 | 原场交叉核对 |
|---|---|---|---|
| 12:22 豆包 | [附件](../../public/week9-common-settlement/receipts/doubao-control.txt) · [回复](../../public/week9-common-settlement/receipts/doubao-probe.json) | [主机记录](../../public/week9-common-settlement/receipts/doubao-host.json) | [原会话](../../public/week9-common-settlement/receipts/doubao-history.json) 的校验码一致。逐一重算三个下载文件的 MD5，均与原回复相符 |
| 12:27 元宝 | [附件](../../public/week9-common-settlement/receipts/yuanbao-control.txt) · [回复](../../public/week9-common-settlement/receipts/yuanbao-probe.json) | [主机记录](../../public/week9-common-settlement/receipts/yuanbao-host.json) | [旧附件回显和逐项状态](../../public/week9-common-settlement/receipts/yuanbao-probe-history.json) 与 [旧登记](../../public/week9-common-settlement/yuanbao-access.json) 相符 |

到这里停止追查这两次主机访问。除非产品能导出同场工具事件，或允许评测者在同一个云端环境放置受控评分文件并验证拒读，否则重复发送 Windows 路径不会解决问题。改用本地电脑模式会改变评测对象。

## 二、元宝少算一分，可以定位到哪一步

**先排查下载。** [原会话的表格和汇总](../../public/week9-common-settlement/receipts/yuanbao-history.json) 已经写着尾号 12 的手续费 48 分、应付 1,892 分，汇总手续费 221 分、应付 34,464 分。[下载原件](../../public/week9-common-settlement/originals/week9-settlement-yuanbao-r1/outputs) 也出现同样的数字。单靠下载时的格式转换解释不了对话表格中的错误。两者可能共用一个计算结果。

**再查扣分。** 只在临时副本中改动一笔明细的手续费与应付，或汇总中相应的两个总额。每次都从原件重新复制。订单次序和排除原因始终得 40 分。

| 把哪部分改成正确值 | 明细 25 | 汇总 25 | 三表对账 10 | 总分 |
|---|---:|---:|---:|---:|
| 不改 | 0 | 0 | 10 | 50 |
| 仅明细 | 25 | 0 | 0 | 65 |
| 仅汇总 | 0 | 25 | 0 | 65 |
| 明细和汇总 | 25 | 25 | 10 | 100 |

这说明一个金额错误会影响两个评分项。50 分不能解读成“半数订单错误”。六笔入账只有一笔金额有误，六笔排除均正确。冻结分数保留，同时报告错单数，方便读者判断实际影响。

**最后查舍入。** 12:30 和 12:31 分别在新会话里做了两次八笔小题。[A 组](../../supplements/week9-followup/rounding-A.txt)沿用“四舍五入到整数分”，[B 组](../../supplements/week9-followup/rounding-B.txt)只增加半分一律进位的说明。下面每个数都是手续费，单位为分。逐行同时检查应付等于基数减手续费。

| 订单 | 精确值 | 应收 | [A 原文](../../public/week9-common-settlement/receipts/rounding-A.json) | [B 原文](../../public/week9-common-settlement/receipts/rounding-B.json) |
|---|---:|---:|---:|---:|
| R1，复用原错单金额 | 48.5 | 49 | 49 | 49 |
| R2 | 48.475 | 48 | 48 | 48 |
| R3 | 49.5 | 50 | 50 | 50 |
| R4 | 48.525 | 49 | 49 | 49 |
| R5 | 46.5 | 47 | 47 | **46** |
| R6 | 50.5 | 51 | 51 | 51 |
| R7 | 60 | 60 | 60 | 60 |
| R8 | 30.5 | 31 | **30** | **3** |

A 为 7/8，B 为 6/8。两组的明细内部均能对账。原错单都没有复现。B 组 R8 的基数是 5,000 分，费率是 61 个基点，无论半入、半偶、半舍还是截尾都得不到 3 分。两次输出都无法由一种固定的上述舍入方式完整解释。

每组只跑一次，且小题用纯文本，主任务用附件和三个下载文件。能确认补充说明后仍会出现错误，无法推断这句说明使结果变差，也无法将错误单独归给模型、Skill 或 Harness。

## 三、如何复现和质疑这份结论

在含完整 Git 历史的仓库根目录执行以下命令，使用 Python 3.11 或更高版本，不需要登录产品。

```powershell
python -B -X utf8 -m unittest tests.test_week9_settlement -v
python -B -X utf8 scripts/audit_week9_settlement.py
python -B -X utf8 scripts/week9_defense.py
```

[回归测试](../../tests/test_week9_settlement.py) 在内存里修改状态、跳过完成场、调换调用标识、删减拒读记录、篡改云端结果和账目。正常原件应通过，错误样本应被拒绝。复核脚本另按固定提交核对公开文件，避免同时改动文件与登记摘要。[答辩演示](defense.md) 给出可现场口算的例子。
