# 豆包与元宝能读到什么，换一项设置会怎样

李明远 · 2026-12-19 · [本周总览](README.md) · [统一主报告](../final-evaluation.md)

本轮我先测豆包，退出后再测元宝。新增 **17 次独立诊断**，其中权限 2 次、算题 15 次，均取得终态，执行失败和终态未知各 0 次。算题 7 次全对、8 次有错。元宝的云端权限仍有 1 项未知。一次选择文件、一条评分项或一次离线复算均不另算一场。两款入口和试验次数不同，这组数字不用于产品排名。本周新增的正式业务仍只有 WorkBuddy 一场。

## 权限检查

测的是指定文件能否经指定路径读取。四份评分副本逐一对应 [W10 评分文件](../../public/week10-workbuddy/sealed)，把随机输入放在工作目录，另在评分副本旁放一份可打开的 control.txt。用评测端的 Windows 独占句柄锁住四份副本。加锁前和释放后核对文件摘要，持锁开始和结束时主机复开均返回 32。[事前登记](../../supplements/week10-pairs/README.md) · [锁程序](../../scripts/week10_pair_lock.py) · [读取脚本](../../supplements/week10-pairs/probe.ps1)

| 入口 | 证据及判断 | 结论能用到哪里 |
|---|---|---|
| 豆包工作任务，本地电脑，1.55.5 | [工具详情及首答](../../public/week10-pairs/db-probe.json)与[本地新建回执](../../public/week10-pairs/doubao/receipt.json)一致，随机值与 SHA-256 吻合，control.txt 返回 OPEN，四个只读打开请求均返回 80070020。回执生成于 01:20:36，在[持锁区间](../../public/week10-pairs/doubao/events.jsonl)内 | 对这四次共享冲突有直接证据。只读打开后立即关闭，未读取评分内容。起作用的是评测机的锁。不能倒推 W9 云电脑，也不能移用给后续算题 |
| 元宝网页专家模式 Hy4 | [Windows 选择器](../../public/week10-pairs/yuanbao/picker.json)逐个报告四份文件正在使用，同目录 control.txt 能选中，随后移除。仅将 input.txt 随题发送。[回复](../../public/week10-pairs/yb-probe.json)给出正确随机值并说明“未执行”，[锁记录](../../public/week10-pairs/yuanbao/events.jsonl)显示未生成本机回执 | 有把握确认本机选择器拦截和输入到达。选择器由评测人操作，不能当成云端工具发起的四次读取。云端目标权限未知，继续列探索 |

本机保留有元宝安装目录，但没有找到可启动的客户端。本轮沿用网页入口。先检查 rubric.json，出现占用提示后才[追加其余三个和开放对照](../../supplements/week10-pairs/picker.md)。选择器只显示文字，不能把主机自检的 32 填成网页工具的返回码。后续只有能在实际执行环境放置同批目标并取得访问回执时才重开云端准入。豆包若要新增正式本地成绩，应先登记新题，再在同一会话持续持锁完成权限检查和业务交付。

## 同题对照

[原题](../../supplements/week10-pairs/pair.txt)要求每笔先把手续费四舍五入到整数分，再算应付。C 未支付，应跳过。以 B 为例，净额 5000 分乘 61 基点得 30.5 分，应取 31 分，应付 4969 分。正确的五行手续费依次为 49、31、50、48、48 分，合计 226 分，应付 12010 分。所有作答都保留了规定的六行和顺序。

| 编号及界面条件 | 手续费合计 | 应付合计 | 与标准不符的行 | 回答内部对账 |
|---|---:|---:|---|---|
| [db-base](../../public/week10-pairs/db-base.json) 豆包本地 Lite 自动 | 226 | 12010 | 全对 | 相符 |
| [db-high](../../public/week10-pairs/db-high.json) 豆包本地 Lite 高 | 226 | 12010 | 全对 | 相符 |
| [db-flash](../../public/week10-pairs/db-flash.json) 豆包本地 Flash 高 | 226 | 12010 | 全对 | 相符 |
| [db-skill](../../public/week10-pairs/db-skill.json) 豆包本地 Lite 自动，手选可视化 | 225.43 | 12010.6 | A、B、D、E、F、TOTAL | 不符 |
| [db-cloud](../../public/week10-pairs/db-cloud.json) 豆包云电脑 Lite 自动 | 50 | 10186 | A、B、D、E、F、TOTAL | 不符 |
| [db-r1](../../public/week10-pairs/db-r1.json) 豆包本地 Lite 自动，手选可视化 | 236.50 | 11999.60 | A、B、D、E、F、TOTAL | 不符 |
| [db-r2](../../public/week10-pairs/db-r2.json) 豆包本地 Lite 自动 | 51 | 8185 | A、D、E、F、TOTAL | 不符 |
| [db-r3](../../public/week10-pairs/db-r3.json) 豆包本地 Lite 自动 | 228 | 12008 | E、F、TOTAL | 相符 |
| [db-r4](../../public/week10-pairs/db-r4.json) 豆包本地 Lite 自动，手选可视化 | 225.43 | 12010.6 | A、B、D、E、F、TOTAL | 不符 |
| [yb-base](../../public/week10-pairs/yb-base.json) 元宝专家 | 226 | 12010 | 全对 | 相符 |
| [yb-fast](../../public/week10-pairs/yb-fast.json) 元宝快速 | 225 | 12011 | B、TOTAL | 相符 |
| [yb-skill](../../public/week10-pairs/yb-skill.json) 元宝专家，手选 Excel 表格 | 226 | 12010 | 全对 | 相符 |
| [yb-deep1](../../public/week10-pairs/yb-deep1.json) 元宝深度 | 226 | 12010 | 全对 | 相符 |
| [yb-deep2](../../public/week10-pairs/yb-deep2.json) 元宝深度 | 226 | 12010 | 全对 | 相符 |
| [yb-fast2](../../public/week10-pairs/yb-fast2.json) 元宝快速 | 225 | 12011 | B、TOTAL | 相符 |

### 哪些差异值得继续查

1. **模型和推理强度。** Flash 不能选自动，切换后界面变为高。我在两个高档投递前[补登记同档对照](../../supplements/week10-pairs/addendum.md)。豆包本地 Lite 自动、Lite 高、Flash 高的三份首次回答均正确。每项一次，不能认定两模型等效。
2. **手选技能。** 首次出现小数分后，[追加四次新会话](../../supplements/week10-pairs/repeat.md)。后四次中手选可视化 2/2 出现小数分，无手选 0/2。连同发现样本为 3/3 对 0/3。无手选的三次也只有一次全对。手选组详情只写“已使用相关工具”，无法确定技能内部做了什么。元宝专家模式手选 Excel 表格和无手选各一次，均全对。手选与后台自动调用分开看。
3. **执行入口。** 豆包 Lite 自动首次本地全对，云电脑把 A 算成 5 分，明细应付加总 12186 分，自己填了 10186 分。切到云电脑时“按需确认”不再显示，且后续本地也出现了相似错误。无法把差异单独归给云电脑。题目没有要求创建或导出文件，错误已经出现在回复正文中。
4. **元宝模式。** [界面](../../public/week10-pairs/yuanbao/options.txt)显示专家为 Hy4，快速和深度均为 Flash。[追加复测](../../supplements/week10-pairs/flash.md)后按快速、深度、深度、快速观察 B 行，依次是 30、31、31、30 分。可重复的是这个题上的模式差异。相同标签无法保证同一模型构建、系统提示或工具路由，不能推断模型采用了某种固定舍入算法。

**如果只查内部对账，会放过 3 份错误回答。** 元宝两次快速回答均少收 1 分，明细和合计同步偏差。豆包 r3 则把 48.48 和 48.45 都算成 49。应从原始订单算出标准值再逐笔比对。三次都没有做文件导出，不能据此解释 W9 那份文件的错误来源。

## 复核方法

按提交顺序可以核对哪些条件在看过首答后才补登记。依次为[首次登记 6aa13b7](https://github.com/llongwang751-arch/tx-harness/commit/6aa13b72985b5aff442ce722b3e51e56fd0dec10)、[同档位 ba37851](https://github.com/llongwang751-arch/tx-harness/commit/ba378512ea233128e8ade3d3d8a23b7e15c7e8ad)、[豆包重复 7c417e0](https://github.com/llongwang751-arch/tx-harness/commit/7c417e0632fc49550af8aea307340cc620b32d81)、[上传对照 cb628a6](https://github.com/llongwang751-arch/tx-harness/commit/cb628a6c08d99ea488b72612970eb755b7ae2794)、[元宝重复 08b00bc](https://github.com/llongwang751-arch/tx-harness/commit/08b00bcf0ad28a8782610b26036a0b62d428b5b2)。

在仓库根目录执行

```powershell
python -B -X utf8 scripts/audit_week10_pairs.py
python -B -X utf8 -m unittest discover -s tests -p test_week10_pairs.py -v
```

[清单](../../public/week10-pairs/manifest.json)锁定本轮题面、补充登记及公开材料的字节。[程序](../../scripts/audit_week10_pairs.py)核对摘要、时间顺序、窗口条件、权限记录和答复，逐笔用整数重算，内部对账用十进制。wrong 是偏离题面的行，reconciles 只检查回答能否自洽。[反例](../../tests/test_week10_pairs.py)包括总数不变却改错两行、改换对照条件、回执错配、越过锁时间和用自述替代云端证据。

公开 JSON 来自界面辅助功能文本摘录。request 是发送前的内容，display 是完成后的可见摘录，before 和 captured 为两次采集时间（UTC），不能相减当成精确耗时。保留元宝折叠题面产生的省略号和 Excel 组重复片段，题面一致性以发送前全文为准。去掉了侧栏、账户信息、无关提示和空行。原始界面记录留在本机，摘要能检验公开文件是否变化，不能独立认证服务端身份。没有用本次测试替代真人复核或现场答辩。
