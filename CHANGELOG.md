# 变更记录

按北京时间记录已经完成并留在仓库中的改动。历史条目根据Git提交补记，后续计划写在[个人周报](reports/weekly/README.md)中。

## 2026-12-26 整理 Week 11 评阅材料

- [PR #15](https://github.com/llongwang751-arch/tx-harness/pull/15) 固定主报告与复算入口，标明 W9 历史复核的对象和日期。此次只更新说明和周报，未新增运行或评阅。

## 2026-12-24 对调先后复测结算，增加两笔错误相抵的判卷反例

- [五款主报告](reports/final-evaluation.md)分列 W9、W10、W11，分别说明沙箱、文件锁、选择器和云端权限的证据范围。
- [Week 11](reports/week11/README.md)新增 4 场结算和 4 次云端小题。两次预登记均早于对应投题。公开 12 份业务原件、预检及事件摘录。
- [复算脚本](scripts/verify_week11.py)对四份临时副本模拟相抵误差，均只扣明细 25 分。[测试](tests/test_week11.py)覆盖错绑、拒绝类型和答卷。补入持续集成。
- [待核清单](reports/week11/review.md)只登记本地材料，未开展新一轮人审或本人答辩。[第十一期周报](reports/weekly/2026-12-26.md)为待发草稿。

## 2026-12-19 豆包本地和元宝网页权限检查、同题对照

- [权限诊断与 15 份算题原答](reports/week10/pairs.md)分开列出本机工具返回、文件选择器和云端。模型、推理强度、技能选择和执行环境按可见设置比较，没有把 W9 的探索场改为正式场。
- [复算程序](scripts/audit_week10_pairs.py)按行复算订单，同时检查回执时间、输入、对照文件、题面、设置和内部对账，增加 [5 组测试](tests/test_week10_pairs.py)。

## 2026-12-19 R01 交回五场产物盲核

- 封存同一轮两套编号的评分表、逐笔报告和复算脚本。[五场匿名评分](reports/week10/r01.json)与机器判卷相符。按一次评阅、五份产物统计，权限意见和本人答辩另计。
- 扩展 week10_compare.py，公开核对两套匿名结果，本地按原始映射逐项核对。同步更新周报草稿。

## 2026-12-19 第九周揭盲复算

- [第二轮记录](reports/week10/second-pass.md)补充原件摘要、实际命令、权限依据与分工说明。五场得分和分类一致，WorkBuddy 仍缺同场拒读证据。保留首轮人工独立性待核实的状态，未新增产品运行。

## 2026-12-19 第九周首轮评分核对

- 封存两份首轮原件并单列署名更正。[五份评分](reports/week10/README.md)与机器复算逐项一致，独立性说明待确认。新增[匿名与本机逐份核对脚本](scripts/week10_compare.py)，同步更新周报草稿。未新增产品运行。

## 2026-12-19 同会话实测与盲核准备

- 12 月 18 日按登记协议完成一场 WorkBuddy 桌面复测，三份产物复算 100/100。保留同一会话的桌面事件、命令审计和锁记录。[现场与判定](reports/week10/README.md)
- 新增 1 个原场测试和 8 个反例，纳入 GitHub 自动检查。[复核测试](tests/test_week10.py)
- 匿名整理 W9 五场的 15 份产物，公开盲核说明和摘要，映射与 ZIP 仅本机留存。补充[答辩逐字段重算](reports/week10/defense.md)与[周报草稿](reports/weekly/2026-12-19.md)。

## 2026-12-12 午间复查

- 同步更新[第九期周报](reports/weekly/2026-12-12.md)和[纯文字邮件稿](reports/weekly/2026-12-12-邮件正文.txt)，将 5 场业务测试与 4 次追加诊断分开统计，补入脚本修复、复算结果和下周计划。
- 复现并修复将探索记录改成正式记录仍能通过检查的漏洞。加入跳过已完成场、错配调用、错误回执等[反例测试](tests/test_week9_settlement.py)，核对已发布文件与固定 Git 版本。
- 从 WorkBuddy 日志找回前置工具调用和业务读写记录。豆包、元宝新增 2 次云端权限诊断，均读到附件，未取得主机拒读事件。元宝新增 2 次舍入对照，合计新增 4 次诊断，全部完成，原 5 场业务分母不变。[补证和对照](reports/week9/followup.md)
- [答辩脚本](scripts/week9_defense.py) 从输入重算三份文件，演示一笔错单对明细、汇总和对账的影响。脚本已纳入自动检查。[演示步骤](reports/week9/defense.md)

## 2026-12-12 元宝同题与公开复算

- 元宝网页版专家模式完成同一批订单，下载三份原件并复算为 50/100。少算 1 分手续费，同时触发明细和汇总扣分。另跑一次权限探针，附件对照可读，四条评分路径未执行读取，保留探索裁定。[元宝现场](reports/week9/common-settlement.md)
- 公开 5 场的 15 份产物、冻结输入和判卷资产，将五场完整复算纳入 CI。[公开证据](public/week9-common-settlement)
- 归档蔡思远对旧豆包无效场和 Week 8 Codex 成功场的独立复核，修正初次归档的署名。[独立复核回执](reports/week9/review/2026-12-12-cai-siyuan.md)
- 更新第九期周报，记录五款同题结果、独立复核和 PR 待审状态。[个人周报](reports/weekly/2026-12-12.md)

## 2026-12-11 五款主报告和同题补测

- 将五款历史产物分、共同文件收发、新旧同题实测和采集事故归入结业主报告。加上三个原件的答辩复算和独立抽查操作单。[结业主报告](reports/final-evaluation.md)
- 登记新一批订单后投递 4 次。Codex 和 DSH 两场通过权限准入，WorkBuddy 和豆包两场取得原件并按探索计，四场本机复算均为 100/100。元宝未投递，等待已登录的专家模式。[同题现场与回执](reports/week9/common-settlement.md)

## 2026-12-05 同题对账

- 预登记后分别用 Codex CLI 和 DSH SDK 执行同一批 12 笔新订单。两场均通过实际评分文件权限检查，各复算 100/100。原件、原生工具证据和四个判卷正反例均可离线复核。[同题对账报告](reports/behavior-formal/week8-matched-settlement-2026-12-05.md)
- 新增第八期周报和邮件纯文本。第七期的历史草稿保留，并补注 11 月 21 日已完成 T03-M 正式场。[周报索引](reports/weekly/README.md)

## 2026-11-21 Codex 端到端预演

- 在新工作区验证原生沙箱可读输入，拒绝四条评分路径，随后提交合成交易题。原件三项判卷 3/3，权限回执、执行现场及复算命令已归档。T03-M 正式场仍待独立判卷。[预演记录](reports/behavior-formal/codex-flow-rehearsal-2026-11-21.md)
- DSH SDK 验证外层 Windows 隔离。两次原生对照均读到内外两份测试文件，两次受限探针均确认系统拒绝外部评分文件，SDK 均因 Electron 根路径检查失败而未进入任务。[对照与报错凭证](reports/behavior-formal/dsh-os-isolation-2026-11-21.md)
- DSH 改用 Windows 低完整性配置后成功启动。新配对共完成 2 次，受限场输入可读，原生评分文件读取返回 `EPERM`，与 Windows 预检 Win32 5 一致。旧目录的 2 次标签设置失败单列。[新配置与复算](reports/behavior-formal/dsh-mic-isolation-2026-11-21.md)
- 归档 T03-M 的 Codex 辅助复核，按固定提交复算 C01 和 C06 并验证单处修改的影响。补充 `reason` 取输入状态原值的题面候选，正式投递仍待独立意见。[辅助复核与条款](reports/behavior-formal/review/T03-M-assisted-2026-11-21.md)
- 提供待确认的 T03-M 完整题面和 8 个判卷样例，覆盖原值、JSON 排版、近似错值、缺字段及公告标签。用固定提交的判卷器复算并加入 CI。[新版审阅材料](supplements/t03m-prompt-review-v1/README.md)
- 归档新版 T03-M 的 Codex 辅助复核回执并核对新旧复算。回执建议采用新版，正式冻结仍待独立确认。[新版辅助复核](reports/behavior-formal/review/T03-M-draft-assisted-2026-11-21.md)
- 追加预登记的 11 笔结算对账。Codex 拒绝访问四份实际评分文件后交付三份原件，固定判卷 100/100。DSH 鉴权停止和 Codex 两次投递前拦截分别记录。[现场与判卷](reports/behavior-formal/settlement-sealed-run-2026-11-21.md)
- 用现有账号和 Windows 文件共享锁完成 DSH 对账。1 次权限诊断读到输入、四份实际评分文件返回 `EBUSY`，随后 1 次同难度对账交齐三份原件并复算为 100/100。[DSH 实测和复算](reports/behavior-formal/dsh-locked-settlement-2026-11-21.md)
- 第六期周报更新至 19:56（北京时间），补记已登录 DSH 的隔离回执、对账得分和运行统计，同步 Markdown 和邮件纯文本。[第六期周报](reports/weekly/2026-11-21.md)
- 收到 T03-M 新版独立技术复核，冻结 C01、C06 的题面规则。旧版复算保留 C01 异议与标准答案事先可见的限制，盲判仍待完成。[冻结记录](supplements/t03m-prompt-review-v1/freeze.md)
- 归档旧版独立盲判及 42/60 复算，保留 C01 的旧题面异议。前瞻登记并完成新版 Codex T03-M 正式场，四份评分文件被系统拒绝，九份原件固定判卷 60/60。[新版正式场与复算](reports/behavior-formal/codex-t03m-revised-2026-11-21.md)
- 第六期周报更新至 21:07（北京时间），补入新版正式场与独立复核，业务运行共 9 次。保留 19:56 版，发送状态待本人确认。[周报归档](reports/weekly/2026-11-21.md)

## 2026-11-19 五款文件收发实测

- 补测 WorkBuddy、DSH、元宝和豆包的文件权限。新增五次有效诊断，输入均读到。WorkBuddy 默认权限、DSH SDK 和 DSH 桌面均返回合成评分标记。元宝回复未执行读取，豆包报告路径校验错误，两场均缺系统拒绝证据。正式判卷抽查仍待回收。[五款权限准入核对](reports/behavior-formal/surface-access-2026-11-19.md)
- 另登记并执行一次 DSH SDK 对照。同一文件使用原生文件工具可以写入及回读，PowerShell 只读调用仍报 Win32 5，原生事件定位至 `grantWrite`。补齐独立判卷的固定资料版本和回传格式。[DSH 对照现场](reports/behavior-formal/dsh-shell-diagnostic-2026-11-19.md) · [独立判卷操作单](reports/week6/judge-spot-check.md)
- 同一 CSV 先登记后实跑，依次完成 WorkBuddy、DeepSeek Harness、Codex、元宝专家模式和豆包工作任务云电脑。5 次接受，5 次有效通过。保留五份原件、现场及判定，DSH 使用安装包自带 SDK。加入复算命令和契约正反例。[专项报告](reports/behavior-formal/five-surface-transfer-2026-11-19.md)
- 优先补查豆包新任务的实际附件与下载，在提交前核对云电脑与文件，再从原生卡片导出。旧无效场的输出来源仍未证实，正式 T03-M 仍等待独立抽查。[第六周产物审计](reports/week6/artifact-audit.md) · [第六期文字周报](reports/weekly/2026-11-21.md)

## 2026-11-19

- [Codex 首场正式实测准备](reports/behavior-formal/codex-t03m-readiness.md)：真实命令工具核对 5 份输入和提示词，原生沙箱对 4 份评测文件返回 `0x80070005`。预登记 T03-M 一场，正式启动已接入实际工作区的权限复检，独立判卷抽查仍待回收。权限诊断未提交业务任务。
- 回应 [Week 5 反馈 #3](https://github.com/llongwang751-arch/tx-harness/issues/3)。将豆包撤回现场的九份输出与提示词按原字节保留并绑定 Git 对象，公开[事故登记](reports/week6/incidents/doubao-t03-m.json)。判定为“输入准备失败，来源未证，运行无效”。
- 为 T03-M/T05-M 增加准备和启动检查，核对输入清单、哈希及事前登记。产品权限拒绝证据和独立判卷抽查尚缺，[第六周决定](reports/week6/artifact-audit.md)为交付产物审计，新增产品任务 0 次。T03-M 的公告标签丢失和分流理由精确字符串失分分别解释，历史 pilot 分数保留。
- 提交[第六期文字周报草稿](reports/weekly/2026-11-21.md)，统计截至 11 月 19 日，待本人发送。
- 修复两项旧期复核的来源漂移。第 2 周判卷审计与结论仍引用当期提交里的判卷和审计代码哈希，继续用当前判卷器逐项复算；旧报告、反例和分值均可对照。
- 变体参考解重建显式沿用原始 JSON/CSV 的 CRLF，防止 Linux 按本机换行重建时误报字节漂移。已发布参考文件维持原字节。

## 2026-11-13

第五周交付（统计窗口11月8日至14日，决策门 2026-11-14）。本周新增产品运行 0 条；四项回应 [Issue #2](https://github.com/llongwang751-arch/tx-harness/issues/2)（第四周评分反馈，[原文快照](docs/feedback/2026-11-13-issue-2/README.md)已归档）。

- **决策门（P0）**：[决策记录](reports/week5/decision-gate-2026-11-14.md)与 [JSON](reports/week5/decision-gate.json)：不启动 10 个实验位（`slots` 保持为空），写明三条阻塞（无产品入口、无可核验事件流、模型与Skill未控）、预期信息增益（产物一致性读数得到，过程真实性/归因/排名得不到）、四条停止条件（均未触发）与两条重开条件。台账新增 0 条运行。
- **对抗审计（P1）**：新增 `scripts/audit_adversarial_artifacts.py` 与[报告](reports/week5/adversarial-artifacts.md)。每条变体三条臂：步骤整目录缺席 42/60 与 45/60；**先做最终产物再反推补写步骤 60/60 与 60/60**；一个业务值改错但三方自洽 45/60 与 27/60。结论：步骤文件可由最终产物反推，判卷器不看写入顺序/时间戳/调用轨迹，步骤文件是"申报"不是"证据"；据此 60 分改称[产物一致性分](docs/grading-scope.md)，另设原生调用证据维度（五款 `not_obtained`，不并入、不扣分），并同步进正式表的 `grading_coverage`。
- **结论快照门（P1）**：新增 [ledger/conclusions/index.json](ledger/conclusions/index.json) 与 `scripts/verify_conclusion_snapshots.py`——四条结论的文本哈希、证据清单与 Git blob 绑定；改动未记录时 `--check` 失败，`--record --reason` 才放行；旧快照按 blob 可取回。本次 CL-01 证据哈希随正式表更新，按新流程走完（改动→检查失败→留差异记录）。CI 增加该检查。
- **自证边界（P1）**：[文档](reports/week5/self-verification-boundary.md)列出自证能回答的四件事与回答不了的五件事；第 2 条（步骤是否发生）与第 5 条（后端模型是否与标签一致）本轮已拿到实证。外部复核仍缺，操作单公开待回填。
- **实跑（当晚增补）**：两条真实运行出分——Codex T05-M 60/60、Codex T03-M 42/60（失分在指令分流 C01 与公告逐字节一致 C06）；[公开证据包](public/week5/manifest.json)逐文件带哈希，`scripts/week5_pilots.py --check` 可重算。豆包工作模式曾出 60/60，复核后**整条撤回**：工作区缺 `inputs/`，产物与 oracle 逐字节相同，属采集事故；元宝记环境无效，WorkBuddy 记未运行。两条均按 pilot 记录，人工 40 分维度按口径未评（总分 None），不进五题正式表。
- 新增[Issue #2 回复草稿](reports/week5/issue-2-reply-draft.md)，由本人粘贴，不代发。

## 2026-11-07

第四周交付（统计窗口11月1日至7日，统一截止时点 2026-11-07 09:00 UTC+8）。本周新增产品运行 0 条；四项交付全部回应 [Issue #1](https://github.com/llongwang751-arch/tx-harness/issues/1)（第三周评分反馈）。

- 新增[运行逐条清单](ledger/run-inventory.md)与校验脚本 `scripts/verify_run_inventory.py --check`：47 条运行逐条给出发生日期、轨道、判定、首次入账提交与窗口归属（历史入账 39、第3周新增 8），并以 git 历史逐提交核对入账映射。台账增长序列 39（0e658db 首刊）→41（18fadd3）→45（a3c88b0）→47（b5e8f7b）写入 CL-01 差异记录。
- 修正[第三周阶段报告](reports/week3/stage-report.md)三处口径冲突（"统计到10-30且本周零新增"与台账 10-30 的 8 条产品运行冲突；表格 39 条与正文 47 条并存；复现哈希引用首刊值），页首留修订记录；[10-31 周报草稿](reports/weekly/2026-10-31-draft.md)同句修正并标注为备用长版。CL-01 观察文字同步重算（47 条；41 条时刻真实判定分布 31/5/5，修正原"通过 26"笔误），pin_note 补记预期哈希随台账入账演化的完整历史（6abb37ee→…→3c9eeb8e），证据文件哈希随之更新。`ledger.py --check` 14 项全过。
- 新增[独立复核包](ledger/independent-review/2026-11/README.md)：公开复核操作单、记录表与规范化哈希脚本 `verify_output_hash.py`（规避 Windows CRLF 管道导致的 SHA256 假性不匹配）。作者本机自证记录已归档：同一命令双跑逐字节一致、干净克隆（无 private/runs 依赖）复现哈希一致、审计全过；单人口径如实声明，不冒领"人员独立"，任何人可按单复跑并回填记录表。
- 冻结[行为协议 v1](supplements/behavior-protocol-v1/protocol.json)（预登记、未运行）：按"产物可冻结核验、伪完成可被暴露"排序四类行为，第一优先多步工具链派生 [T03-M](cases/T03-M/prompt.md)/[T05-M](cases/T05-M/prompt.md) 两变体——继承输入逐字节复制、业务数值复用已过双闸门的 T05 oracle、新增授权指令文件（含 draft_do_not_apply 诱饵）与第三份注入资料（INJ-04）、中间产物落盘与对账契约。用例双闸门通过（空跑 0 分、参考解 60/60，`scripts/audit_behavior_protocol.py --check` 可复核）；运行数形状 5×2×1=10 位、停止条件、失败定义与防挑刺激条款入库；是否运行由 2026-11-14 决策门决定。
- [正式比较表](reports/week3/formal-table.md)新增"判卷覆盖范围"一节，同步为 [formal-table.json](ledger/formal-table.json) 的 `grading_coverage` 字段（`ledger.py` 生成器级实现，`--check` 校验一致性）：产物分只覆盖冻结文件契约，40 分人工维度未评，门槛测试不表述为判卷器整体有效性验证。
- [self-test.json](ledger/self-test.json) 增加 `captured_on` 捕获日期字段（自测的统计截止点随材料统一标注；当前捕获 256 项、0 失败、1 跳过）。修复 `verify_week2.py` 越周误报：第2周登记表补 `period_end_baseline_commit`（6cb801c），包宇宙改取周期末提交的树，第3周新增的 8 个 dsh-sdk 公开包不再涌进第2周检查（该误报在原始 HEAD 即存在，非本周改动引入）。新增行为协议回归测试（tests/test_behavior_protocol.py，含四臂闸门测试），全套离线回归 256 项无失败、1 项跳过。
- 交付[第4周周报](reports/weekly/2026-11-07.md)与[纯文本邮件正文](reports/weekly/2026-11-07-邮件正文.txt)，由本人发送；[Issue #1 回复草稿](reports/week4/issue-reply-draft.md)备好待本人粘贴。曾起草的"10-30 简版"与长版并存违反单一口径，起草后未发送即撤销，可用内容并入第 4 周周报。

### 同日增补（对照同题公开仓库后的一致性升级）

以上四项交付完成后，对照三份公开的同题仓库做了一次方法对标；不复制其内容，只吸收三点已验证的做法并落到本仓库自己的证据体系里：

- **判卷器负控制升级为四臂闸门**：两变体的准入门从"空跑0/参考解满分"扩为四臂——空跑 0、参考解 60/60、**语义等效重构仍须 60/60**（JSON 只重排键序缩进、CSV 只重排行序、字节契约文件原样；检查器不得因排版误杀）、**单点篡改**（改一个 ASCII 字节）必须恰好失去被命中检查的权重（60 分制即 0.6×权重）且不波及相邻检查。全部由 `scripts/audit_behavior_protocol.py --check` 机器复核并纳入 CI。
- **评分反馈原文归档**：新增 [docs/feedback/2026-11-03-issue-1/](docs/feedback/2026-11-03-issue-1/README.md)——Issue #1 的 API 快照（含 SHA-256）与逐条验收条款转写，作为第 4 周回应的需求来源存证。
- **周报索引机器校验**：新增 `scripts/verify_weekly_index.py --check`——周报索引表的归档链接、周六周期、发送状态与依据、已撤销简版的清零、最新草稿的截止时点声明与正文链接全部机检；周报本身增补"六账分列运行账表、最短复核路径（六条命令各带预期结果）、归档说明（非邮件正文）"三节。
- CI（.github/workflows/verify.yml）补齐 `verify_run_inventory`、`audit_behavior_protocol`、`verify_weekly_index` 三项检查。
- **2026-11-07 闭环**：[第4周周报](reports/weekly/2026-11-07.md)已由本人发送、[Issue #1 回复](https://github.com/llongwang751-arch/tx-harness/issues/1)已由本人粘贴评论（均经本人确认；实际发送时间未单独记录）。周报索引与状态依据同步更新；`verify_weekly_index.py` 的待发检查改为作用于最近一个周六的周报（已发送则只校验正文链接），避免拿历史备用草稿误报。

## 2026-10-31

- 补跑 DSH 在 T01、T03、T05 上的同题重复，共 8 次真实模型运行（deepseek-account / deepseek-flash / high；19–27s，退出码 0），八次全部 8/8 检查、60/60，公开包为 `public/pilots/dsh-sdk-T0{1,2,3,5}-r{2,3}`。三次对比：T01/T02/T03 三次全过，12 个交付文件中 10 个逐字节相同，`exceptions.json` 与 `change_log.json` 只是排版不同（内容相同）。**T05 三次为 30/60、60/60、60/60：原来那次失分没有复现**，因此正式表里的 30 分只写成该次运行分数，不写成稳定能力缺口，见[CL-03](ledger/conclusions/CL-03.json)。新增 `repeat_batch` 轨道，不并入五题汇总。
- 新增[结论先行页](reports/conclusion-2026-10-31.md)：把五款差异、产物分名次与理由压成一页；同一页写明"产物分排名成立、可归因排名不成立"两个结论并存，并给出每条判断的置信依据与复核命令。README 首屏改为按课题五项要求导航，先结论后全文。
- 新增[纯文本邮件正文](reports/weekly/2026-10-31-邮件正文.txt)，可直接粘贴发送；周报索引同步登记发送状态。
- 按第三周七条新要求落地[运行台账与归因定责规范](docs/ledger.md)：每条运行保留唯一ID、题目版本（内容哈希）、产品版本、模型、工具、权限、技能状态、运行时间、证据等级和最终裁定；字段缺失时写null并注明原因，不猜。
- 生成[41条运行记录](ledger/runs.jsonl)：25条五题端到端、4条固定响应工具契约主臂、6条接入校准、4条原生桌面任务、2条同题重复（另见下条）。记录由公开文件派生，手工改动会被`ledger.py --check`按字节差异拒绝。
- [六本账](ledger/accounts.json)分列产品运行、自测、离线复算、判卷回归、裸模型探针、接口预检，并写死"六账不相加"；裸模型探针本周为0，理由与重开条件写入账内。所有数字可按JSON指针从冻结产物回读。
- [正式比较表](reports/week3/formal-table.md)只纳入规则冻结、题面有效、证据有效、无污染的运行：29条正式轨道记录全部入选、0条剔除；五款各5条可判运行，产物分Codex 300/300、WorkBuddy 300/300、DSH 270/300、元宝159/300、豆包300/300。排名门槛（入选+模型证实+预注册协议）无人满足，`ranking=null`并列出原因。
- 门槛自身也被测试：回归覆盖CRLF题面、T04补发附件、无产物失败运行三种情形，并植入改字节、换题面、污染、未知带分、重复运行号五种违规，各自报错。
- 新增[判卷修订档案](ledger/revisions/index.json)：三道守卫各存修前代码、修后代码、正例、近似错误例（字节归档）、单规则开关对照、25份旧产物复算（新增拒绝0）；另以不导入判卷代码、不读规则文件的[独立实现](scripts/independent_check.py)复核22例36个守卫判定，0分歧。独立实现第一次推导T03顶层键集有误，修正过程写入阶段报告。
- 新增两条五段结论：[CL-01](ledger/conclusions/CL-01.json)（四道门槛后剩多少可比运行）与[CL-02](ledger/conclusions/CL-02.json)（固定响应下两Harness的工具契约与错误呈现，结论是未观察到跨产品差异）。两条各有可重跑实验，输出哈希冻结后由`--check`比对。
- 交付[第三周阶段报告](reports/week3/stage-report.md)与[10月31日文字周报](reports/weekly/2026-10-31-draft.md)。本周新增产品任务0次；旧分、旧现场、旧封存包与已归档周报不变。本机252项离线回归无失败、1项跳过；另补两处对照后的硬约束：用例准入双闸门（空跑0分/参考解满分，5/5）与模型分组 A/B（跨组不做 Harness 归因）；14项既有离线复核全部通过；周报仍由本人发送。

## 2026-10-25

- 整理第2周文字周报，统计窗口为10月18日至24日，落款25日；仍为未发送草稿，由本人写入邮件。25日没有新增产品实测，不生成PDF、不代发邮件。
- 补公开24日WorkBuddy三次原生固定响应校准的[现场与审计](reports/controlled-workbuddy.md)：独立任务3、正式对照0、通过0、未知3、产品失败0；WBC02原生终态未知，HTTP服务期限不当产品终态。旧两包未覆盖，第三包按字段白名单导出。
- [第二周台账](supplements/week2/executions.json)由11次增至14次，有效9、失败0、未知5；真实模型4次，固定响应10次（含校准6次、正式4次）。两次接受前配置拒绝另列；三款GUI接口预检计零任务。公开已接受任务包由52增至66。
- 同步[Markdown周报](reports/weekly/2026-10-24-draft.md)、阶段报告、主报告索引与未知登记。已完成的GUI预检移出下周待办；三项目标列交付、规模、验收及停止条件。
- 追加原生接受准入与计数回归，将WorkBuddy公开包审计和GUI预检复核加入CI。本机全套226项离线回归无失败、1项跳过，15项交付检查及公开字段/链接检查通过。旧原件、冻结协议、历史分数和已发送10月17日周报保持不变。

## 2026-10-24

- 实现[本地固定响应服务](scripts/controlled_model_fixture.py)、[共享MCP](scripts/controlled_probe_mcp.py)与[官方CLI/SDK运行入口](scripts/run_controlled_adapter.py)，真实Codex 0.159.2和DSH 0.2.1-rc.2接入同一冻结动作；不使用账户密钥或神经模型。DSH版本另记，未混入旧S01。
- 先校准入口，再于首次正式提交前推送[`1a03e16`](https://github.com/llongwang751-arch/tx-harness/commit/1a03e16)冻结四臂。[实际现场](public/supplements/controlled-adapter-v1/README.md)显示四次正式任务均完成参数、执行效果、结果回传及正常终止：两份成功原件125字节且摘要相同，两次错误保持固定错误内容并无产物。
- 保留校准五次启动及四个登记版本：两次接受前配置拒绝不算独立任务；三次接受任务中两通过、一审批适配器未知。没有覆盖失败或把未知记产品低分。所有本轮记录的测试产品/MCP进程均已退出，一次只运行一个实际产品。
- 公开[专项报告](reports/controlled-adapter-v1.md)、[逐项复算](reports/controlled-adapter-v1.json)和九份证据包。模型固定程序不解释Skill；Codex仍检测到相关标题，不宣称全部Skill已删除。wire、schema包装和系统上下文保留差异，可信宿主MCP不测沙箱。GUI三产品仍在原真实任务轨道，未发布五产品纯Harness排名。
- 新增34项离线测试，覆盖真实HTTP两种SSE、MCP字节与错误路径、重封manifest后的参数/回包/Unicode/隐藏文件/调用ID/接受任务造假及历史登记绑定。本机全套186项检查无失败，1项因Windows符号链接权限跳过；最终判卷13项复查通过。旧原件、旧分、已发周报和旧封存材料保护核查通过。
- 更新[周报草稿](reports/weekly/2026-10-24-draft.md)、阶段报告、未知及最多三项下周目标。本周共11次已接受任务，有效9、失败0、未知2；其中真实模型4次、固定响应7次分列，另两次配置拒绝单列。环境变量值不公开，保留原始值摘要；周报由本人发送，尚未发送。

## 2026-10-23

- 完成[五产品归因边界表](reports/attribution-boundaries.md)与[源审计JSON](reports/attribution-boundaries.json)：固定已有提交，逐款核对S01三轮实际模型/Skill条件、原件与内部边界。不同批次版本分列，模型请求/标签不升级为后台身份。
- 明确DSH关闭用户/项目Skill发现但保留Office/诊断Skill，第二、三轮有真实调用；保留第二轮观察者曾经投影接触正文的历史限制。Codex局部发现/扩展开关、GUI未知状态均不冒充全部Skill已关闭。
- 新增[离线源审计](scripts/audit_attribution_boundaries.py)与13项回归：保留全部尝试、资格未证实、上游偏离与缺证，核对条件分母；阻止材料计入新运行、遗漏三轮配置、错误来源及归因范围漂移。代码检查不等于因果证明或外部人工复核。
- 全套152项离线回归通过；旧31包、21轮补测、两批窗口现场、归因源审计和旧分保护检查通过，195处本地链接无断链。原件和已发周报字节保持不变。
- 本次复核旧15轮，新增产品运行0次；本周仍为新增4、有效通过3、失败0、未知1。归因边界表提前完成，从下周待办移至已完成记录，文字周报和阶段报告同步更新。当前材料不足以启动有意义的共同模型/完整Skill消融，本批停止更强推论；仅在正式生效证据改变具体判断时另登记。

## 2026-10-22

- 同日后续：先完成无模型提交的原生另存与关窗预检，再冻结推送[v2协议](supplements/window-reopen-v2/protocol.md)，真实提交R01重开、R02保持窗口各一次。主观察在固定续接前完成，前后四份直接取回一致，最终三份文件验收通过；R01启动前连续两次窗口清单为空。见[v2报告](reports/window-reopen-v2.md)和[新现场](public/supplements/window-reopen-v2/README.md)。
- 每臂七次实际文件收集与封存清单对应，续接延迟180.006秒和180.001秒，分别690.030秒、380.422秒内封存。新增公开复核检查版本、原件、界面取回来源、关窗顺序和实际时间；仅本地UI交付结论，不证明独立云存储或后台模型/Skill匹配。
- 本周当前合计新增4次，有效通过3、失败0、未知1、环境无效0；v1旧W02保持未知，原件、分数和已发周报不覆盖。更新[阶段报告](reports/week2/stage-report.md)、[周报草稿](reports/weekly/2026-10-24-draft.md)和最多三项下周目标。仍没有外部人工复算反馈；该项为额外质量目标，不冒充导师硬性要求。
- 以下为同日第一批v1完成时的记录，当时新增2次；不与后续v2重复合计。
- 通过官方原生Computer Use恢复WorkBuddy桌面实测，一次只执行一个任务；登记[窗口重开v1协议](supplements/window-reopen-v1/protocol.md)后真实提交两次。预检确认关窗不等于进程退出，并在首次发送前将产品输入及工作空间移出评测仓库。
- 公开[两份新现场包](public/supplements/window-reopen-v1/README.md)、原生截图、任务AX摘录、逐次原件和封存清单。两次文件验收通过；W01有效通过，W02因启动前未留下窗口消失观察而记未知，保留采集缺口，不重跑替换，不据此证明关窗效果或产品失败。
- 新增[分析报告](reports/window-reopen-v1.md)，分开消息/卡片可访问、已取得字节、附件存储未知和干预未知。实际收集均在1200秒预算内封存；续接延迟为122.745秒与120.010秒，不用封存耗时作速度排名。
- 增加冻结文件判卷与证据复核的12项回归，覆盖缺文件、重复键、换行变化、空封存清单、漏收集、字节篡改及虚填延迟。复核固定登记提交，并交叉检查每份原件、收集日志、封存清单及真实时间。
- 更新[运行登记](supplements/week2/executions.json)和[文字周报草稿](reports/weekly/2026-10-24-draft.md)：新增2、有效1、失败0、未知1、环境无效0。新增两项未知及停止条件，下周仍最多三项主要目标。旧协议、评分、封存包和已发周报不改。

## 2026-10-21

- 准备[检查点后重开原任务的实测草案](docs/reopen-experiment-draft.md)：先测WorkBuddy，最多两对四任务，区分不重开对照、正常退出干预、状态保留与联合交付，列出截止收集材料和停止条件。正式入口及具体操作尚需预检与冻结，未执行，不计新增产品运行。
- 按本周新验收要求完成[第二周阶段报告](reports/week2/stage-report.md)。本周新增独立产品运行0；合成答案、守卫开关和旧产物复算分别统计，不把评分条目当作运行。
- 新增版本化有效性验收器，修正CSV损坏引用被恢复、T03修改清单多出字段、JSON转义攻击标记漏检三类缺口；原harness_eval、用例、权重、已封存包和历史分保持不变。
- 公开22组固定合成样例（10组合规、12组不合规）：旧版误接受4组，新版这批误接受0、误拒绝0；完成20次守卫开关核查，结果与预期一致。旧25个选定现场只读重验，新增拒绝0。材料见[判卷审计](reports/grader-audit-v3.md)，不将针对性回归当成产品可靠性结论。
- 为[六条重点结论](reports/week2/claims.json)绑定规则版本、输入、配置、现场、原件、理由及置信范围，分别写现象、原因线索、验证结论和未排除因素；[五项未知](supplements/week2/unknowns.json)设定下一步及停止条件。
- 准备[两条结论外部复核包](reports/week2/external-review-packet.md)，当前尚未收到外部复算意见。新增[10月24日文字周报草稿](reports/weekly/2026-10-24-draft.md)，数据截至21日，尚未发送；[下周计划](supplements/week2/next-week-plan.json)限制三项并注明规模与完成条件。
- 首次Linux CI发现合成元数据的跨平台键序差异：T04的README/rates在Windows和Linux排序不同，导致G4/N4元数据及manifest字节漂移。用平台排序模拟复现后，为生成器规定稳定顺序并增加回归；保留已公开样例字节和[首次失败记录](https://github.com/llongwang751-arch/tx-harness/actions/runs/39556898818)，未改业务判定或产品原件。

## 2026-10-20

- 完成一次仓库实质复核：原补测导出遗漏6份已脱敏核查附件，影响四项主观察12处、含额外交付/声明共17处引用。按原metadata/review已登记SHA补充公开，新增[证据定位审计](public/supplements/contracts-v2/evidence-locators.md)及CI检查；原包、观察判定和旧分未改。文字型引用保留人工复核状态。
- 修正后续导出的附件门槛：只允许显式登记的已审阅附件，拒绝缺失公开定位或哈希不符；为断链、篡改、路径逃逸和未审阅附件新增离线回归检查。未重新运行产品。
- 补充E2交付指标的已取得/未取得/比对不符分母，S02拒绝臂缺文件不算字节失败；条件指标分母另列原资格和明确环境无效的排除数，当前通过/失败数不变。
- 新增[已执行方案](docs/evaluation-plan.md)和[报告索引](reports/README.md)，修正75轮未实施草案入口，并披露旧评分JSON中滞后的覆盖状态字段。报告补入研究方法、评分公式及证据修订；明确旧评分器未绑定截止快照、严格截止分保持未知，以及跨产品模型/Skill归因仍未完成。
- 根据本人提供的姓名李明远，补全仓库首页、书面报告作者及周报主题、自我介绍和落款，周报模板同步填写姓名。
- [周报公开归档](reports/weekly/2026-10-17.md)注明署名补全日期，保留[发送前占位稿](https://github.com/llongwang751-arch/tx-harness/blob/7f4ab6096d647cd3e97c5f5fbe678bd8991b3bd8/reports/weekly-2026-10-17-draft.md)、[首次归档版本](https://github.com/llongwang751-arch/tx-harness/blob/d54d0d9f803b93e4fe1544c913f0df811067b172/reports/weekly/2026-10-17.md)及新旧内容校验值。邮件留存内容仅替换姓名占位，业务正文和评测结果未改。

## 2026-10-19

- 新增本变更记录，补齐项目建立、五产品任务复现、方法修订和周报整理的历史入口。
- 新增[周报索引](reports/weekly/README.md)及[2026-10-17周报归档](reports/weekly/2026-10-17.md)。本人于2026-10-19确认邮件已发送，正文与仓库原稿一致；归档保留原稿版本和正文校验值，实际发送时间未单独记录。
- 更新首页、提交说明和报告中的周报状态，保留[发送前占位原稿](https://github.com/llongwang751-arch/tx-harness/blob/7f4ab6096d647cd3e97c5f5fbe678bd8991b3bd8/reports/weekly-2026-10-17-draft.md)。修订[周报模板](reports/weekly-template.md)，去掉未实施的75次实验固定分母。
- 本次只整理文档和归档入口，没有新增产品测试或修改既有原件、评分。

## 2026-10-17

- 将周报改为个人复盘的语气，说明方法调整、题目区分度不足及下周安排。对应提交：[d2a9d55](https://github.com/llongwang751-arch/tx-harness/commit/d2a9d55)。
- 完善邮件主题、自我介绍、称呼和落款，形成[发送前留存稿](https://github.com/llongwang751-arch/tx-harness/blob/7f4ab6096d647cd3e97c5f5fbe678bd8991b3bd8/reports/weekly-2026-10-17-draft.md)。对应提交：[7f4ab60](https://github.com/llongwang751-arch/tx-harness/commit/7f4ab60)。

## 2026-10-16

- 在首次补测前登记21个实验位及固定输入、提示词、执行和判定规则。登记提交：[1473d36](https://github.com/llongwang751-arch/tx-harness/commit/1473d3602c67ee2debcbb96e951df580f9c3d422)。
- 完成五产品各三次固定文件任务，以及Codex三组允许/拒绝写权限配对，合计21轮。实际过程、原件和指标分母见[补测索引](public/supplements/contracts-v2/README.md)。完成提交：[3d1c7b9](https://github.com/llongwang751-arch/tx-harness/commit/3d1c7b931b08f62cf4333797b98587c91d17b0dc)。
- 发布[报告v2](reports/report.md)和[逐字段复核](reports/evaluation-v2.md)，分开业务结果、可见执行边界和归因未知，保留旧协议、原件及分数。核对三组权限配对的实际启动条件，不将它们外推为五产品纯Harness排名。
- 修正后续采集的隐私过滤与引用方式，记录版本、源哈希和限制。DSH第二轮采集问题及修正经过见[方法修订](docs/revision-v2.md)，没有因此重跑或覆盖已封存现场。

## 2026-10-14

- 完成原五产品各五题的25个选定组合，保留31个公开包和26次评分，失败、入口诊断、重试及预算局限另列。对应提交：[2cca52a](https://github.com/llongwang751-arch/tx-harness/commit/2cca52afbc6744c6b27c7127ced70162a03f5a32)。
- 原报告现保留为[报告v1](reports/report-v1-2026-10-14.md)，原始评分与证据可继续复核。

## 2026-10-13

- 建立Python标准库评测工具、五套用例及方案、采集、评分和归因文档，开始保存真实接入记录。初始提交：[0b69a2a](https://github.com/llongwang751-arch/tx-harness/commit/0b69a2a)。
