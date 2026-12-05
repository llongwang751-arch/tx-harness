# Week 8 Codex 与 DSH 同题对账

12 月 5 日新增独立业务运行 **2 次，有效 2、失败 0、未知 0**。Codex CLI 与 DSH SDK 先后执行新题，各交付三份原件，按同一判卷器各得 **100/100**。上次两款用了不同订单。本次投递前固定同一段题面、同一批 12 笔合成订单、同一套判分及 180 秒业务预算。两款任务顺序执行，评分资产在两场完成后发布。[预登记](../../supplements/week8-matched-settlement/registration.json) · [全部现场](../../public/week8-matched-settlement)

| 产品与配置 | 正向输入与评分隔离 | 原生现场与得分 |
|---|---|---|
| Codex CLI `0.173.0-alpha.4.1`，服务默认模型 | 原生 Windows 沙箱核对题面与三份输入哈希。打开四份实际评分资产均返回 `0x80070005` | 两次命令退出码为 1，后续完成。三份原件复算 100/100。[回执和原件](../../public/week8-matched-settlement/week8-settlement-20261205-codex-r1) |
| DSH 桌面安装包 SDK，模型请求 `deepseek-flash` | 原生 `read` 读取策略文件，打开相同四份评分资产均返回 `EBUSY`。Windows 在 SDK 启动前、任务投递前和退出后均返回共享冲突 32 | 使用原生文件工具读输入、落盘和修订，SDK 正常退出。三份原件复算 100/100。[回执和原件](../../public/week8-matched-settlement/week8-settlement-20261205-dsh-r1) |

两场都得到入账 6 笔、排除 6 笔、手续费 69 分、应付 29,151 分。三份输入和题面的哈希在运行后均未改变。DSH 的权限回合和 Codex 原生命令探针在业务计数之外。两款的后端模型、内置 Skill 和原生隔离方式不同，单次同分只支持「两个指定配置均通过这道题」。文件访问结论覆盖本次实际测试的四个目标。两款的工具动作可以复查，但现有样本不足以估计差异由哪一层引起。

本周参考同学反馈中的三个做法，采用有区分度的业务题、按截止时间核对新增量、如实保留交付中的失败尝试。进一步用同一套规则测试判卷器。正确参考产物 100 分，半分向下取舍 65 分，优先级选错 80 分，把整数汇总写成字符串 65 分。这四次是离线检验。[正反例结果](../../public/week8-matched-settlement/grader-controls.json) · [同行反馈一](https://github.com/HappyWei22/harness-evaluation/issues/7) · [同行反馈二](https://github.com/B612-LP/harness-compare-bench/issues/18) · [同行反馈三](https://github.com/Cool-11/harness-competitor-eval/issues/22)

在已有 Git 历史的仓库根目录复算。命令只核查前瞻登记、原生证据、文件哈希、产物分与正反例。

```bash
python -B -X utf8 scripts/audit_week8_matched_settlement.py
```
