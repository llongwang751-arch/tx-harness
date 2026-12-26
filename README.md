# 五款 Harness 竞品评测

**第十一周评阅入口** [PR #15](https://github.com/llongwang751-arch/tx-harness/pull/15) · [五款主报告](reports/final-evaluation.md) · [四场结算及四次小题](reports/week11/README.md) · [一键复算](scripts/verify_week11.py) · [周报草稿](reports/weekly/2026-12-26.md)

Codex 和 DSH 各测两批订单，四场结算均为满分。另有一份云端答卷，两笔手续费一多一少，合计刚好正确。W9 五款同题仍为两场正式、三场探索。W11 独立复核及本人答辩尚未进行。

**第十周评阅入口** [PR #13](https://github.com/llongwang751-arch/tx-harness/pull/13) · [同会话实测](reports/week10/README.md) · [逐字段答辩演示](reports/week10/defense.md) · [周报草稿](reports/weekly/2026-12-19.md)

第十周 WorkBuddy 用新输入完成 1 场同会话核验，复算 100/100。原五款同题结论保持不变。已收到 [R01 的五场盲核结果](reports/week10/README.md)，与机器判分一致。揭盲后的权限意见和现场答辩待补。

**第九周历史材料** [Week 9 PR #11](https://github.com/llongwang751-arch/tx-harness/pull/11) · [五款主报告](reports/final-evaluation.md) · [公开复算材料](public/week9-common-settlement) · [旧豆包和 W8 成功场回执](reports/week9/review/2026-12-12-cai-siyuan.md)

12 月 12 日复查了三款产品的权限记录，修复复核程序会放过错误准入状态的问题。元宝两组八笔对照分别答对 7 笔和 6 笔。原业务五场中正式准入 2 场，探索 3 场，产物分保持不变。[复查和对照](reports/week9/followup.md) · [三分钟答辩演示](reports/week9/defense.md)

作者：李明远。个人开源仓库：[llongwang751-arch/tx-harness](https://github.com/llongwang751-arch/tx-harness)。比较对象为Codex、WorkBuddy、DeepSeek Harness（DSH）、元宝专家模式、豆包工作任务模式；用户已确认公告中的“豆包办公”指工作任务模式。

12 月 5 日完成 Codex 和 DSH [同题对账实测](reports/behavior-formal/week8-matched-settlement-2026-12-05.md)。两款在同一批 12 笔订单和同一套判分下各得 100/100，权限回执、原件和三类近错复算已公开。[第八期周报](reports/weekly/2026-12-05.md)

2026-11-19 完成五款文件收发实测。每款各一次，5 次有效通过，回复及原始文件均可复算，T03-M 正式任务新增 0 次。[专项报告和五条现场](reports/behavior-formal/five-surface-transfer-2026-11-19.md) · [第六期周报草稿](reports/weekly/2026-11-21.md)

按 Week 5 反馈补归档了豆包旧无效场，修正了对输出来源的判断，并接入新变体投递前的准入检查。[Week 5 反馈 #3](https://github.com/llongwang751-arch/tx-harness/issues/3) · [第六周产物审计](reports/week6/artifact-audit.md)

11 月 21 日完成 [Codex 新版 T03-M 首场正式实测](reports/behavior-formal/codex-t03m-revised-2026-11-21.md)。独立抽查、投递前四份评分文件的拒绝回执、九份原件和 60/60 的复算结果均已归档。

[五款权限准入核对](reports/behavior-formal/surface-access-2026-11-19.md)新增另外四款的五个诊断现场。WorkBuddy 默认权限、DSH SDK 和 DSH 桌面能读取合成评分文件，元宝与豆包未取得系统拒绝证据。

11 月 21 日补做商户结算对账。[Codex 场](reports/behavior-formal/settlement-sealed-run-2026-11-21.md)和[DSH 场](reports/behavior-formal/dsh-locked-settlement-2026-11-21.md)各交付三份原件、各复算 100/100。两个工作区都能读取输入，各自通过操作系统机制阻止读取四份实际评分文件。DSH 旧配置的鉴权停止也有归档。

## 30 秒看懂

**结论先读[结论先行](reports/conclusion-2026-10-31.md)**：在“固定配置、单次、只判产物契约”的条件下，产物分 Codex = WorkBuddy = 豆包（各 300/300）> DSH（270/300）> 元宝专家模式（159/300）；在“可归因到 Harness”的条件下没有排名，因为受控轨道只覆盖 Codex/DSH 且两臂无差异。两条结论同时成立，证据与理由在那一页。

| 课题要求 | 入口 | 当前状态 |
|---|---|---|
| 评测方案 | [已执行方案](docs/evaluation-plan.md)、[台账与归因规范](docs/ledger.md)、[补测协议](supplements/contracts-v2/protocol.json) | 25 个选定组合 + 21 轮补测分别统计；归因规则与分账方式成文 |
| 用例：任务、输入、完成条件 | [cases/T01–T05](cases)、[变体 T03-M/T05-M](supplements/behavior-protocol-v1/README.md)、[压力层固定契约](supplements/contracts-v2/fixtures) | 原题面、输入、答案冻结，可离线核验；两变体已冻结未运行 |
| 表现现场 | [公开现场包](public/pilots)、[补测现场](public/supplements)、[运行台账](ledger/runs.jsonl) | 47 条运行记录（25 端到端 + 4 主臂 + 6 校准 + 4 原生 + 8 同题重复）+ 31 个公开包 |
| 打分细则与赋分 | [原评分细则](docs/rubric.md)、[判卷修订档案](ledger/revisions/index.json)、[正式比较表](reports/week3/formal-table.md) | 机器检查 60 分逐项（产物一致性分）；三道守卫有修前/修后与独立验收；[对抗审计](reports/week5/adversarial-artifacts.md)证明步骤文件可事后补写 |
| 判分口径与原生证据 | [grading-scope](docs/grading-scope.md)、[自证边界](reports/week5/self-verification-boundary.md) | 产物一致性分与原生调用证据分开记；后者五款均未取得，不并入、不扣分 |
| 书面竞品评测报告 | [结论先行](reports/conclusion-2026-10-31.md)、[完整报告 v2](reports/report.md) | 先结论后全文；每项判断标置信依据 |
| 每周六个人周报 | [周报索引](reports/weekly/README.md)、[11月7日正文](reports/weekly/2026-11-07.md) | 10月17日、11月7日已发送；下一期11月14日 |

2026-11-13整理第五周交付（统计窗口11月8日至14日，决策门11月14日）：本周交付回应对[第四周评分反馈](https://github.com/llongwang751-arch/tx-harness/issues/2)（[原文快照](docs/feedback/2026-11-13-issue-2)已归档），并在当晚把"不运行"改为"能跑的先跑"：**两条真实运行出分**——Codex T05-M 60/60、T03-M 42/60，[公开证据包](public/week5/manifest.json)逐文件带哈希。豆包工作模式那条先出了 60/60 又**撤回**：工作区里根本没有 `inputs/`，产物却与 oracle 逐字节相同，属采集事故而非产品数据。元宝记环境无效（Linux 沙箱读不到本机目录），WorkBuddy 记未运行（输入框拒收合成文本）。详见[实跑记录](reports/week5/run-log-2026-11-13.md)。①决策门：[决策记录](reports/week5/decision-gate-2026-11-14.md)写明三条阻塞、预期信息增益、停止条件与重开条件，[实跑记录](reports/week5/run-log-2026-11-13.md)作为增补说明改动；`slots` 不虚报，10 个位实际完成 2 个。②对抗审计：[六臂实验](reports/week5/adversarial-artifacts.md)证明"跳步但事后补写步骤文件"拿满分（两变体均 60/60），只有整目录缺席才掉分（42/60、45/60），自洽的错值仍被精确扣分（45/60、27/60）；据此 60 分改称**产物一致性分**，另设**原生调用证据**维度（五款均未取得，不并入、不因缺失扣分），口径见[grading-scope](docs/grading-scope.md)。③结论快照：[index.json](ledger/conclusions/index.json)把四条结论的文本哈希、证据清单与 Git blob 绑定，`verify_conclusion_snapshots.py --check` 已进 CI；本次 CL-01 修订即按"改动→检查失败→留差异记录"走完。④自证边界：[文档](reports/week5/self-verification-boundary.md)列出自证回答不了的五件事，其中第 2、5 条本轮已有实证。仍缺一位未参与实现者的复核。回复草稿见[issue-2-reply-draft](reports/week5/issue-2-reply-draft.md)，由本人发送。

2026-11-07整理第四周交付（统计窗口11月1日至7日，统一截止时点2026-11-07 09:00 UTC+8）：本周**没有新增产品运行**，四条交付全部回应[第三周评分反馈](https://github.com/llongwang751-arch/tx-harness/issues/1)（[原文快照与转写](docs/feedback/2026-11-03-issue-1)已归档）。①口径对齐：[运行逐条清单](ledger/run-inventory.md)按发生日期与入账提交逐条给出47条运行的窗口归属（历史入账39、第3周新增8），台账增长序列39→41→45→47连同CL-01预期哈希的演化一并补记差异；阶段报告首刊时的三处口径冲突已修正并留修订记录。[自测](ledger/self-test.json)补捕获日期。②独立复核：[复核操作单与记录表](ledger/independent-review/2026-11/README.md)公开（含规范化哈希脚本，规避Windows CRLF坑），**任何人**不读实现代码即可 clone+三条命令复跑；本机双跑逐字节一致、干净克隆复现哈希一致的验证记录已归档（单人口径如实声明，不冒领人员独立）。③行为协议：[多步工具链变体协议v1](supplements/behavior-protocol-v1/README.md)冻结未运行——T03-M/T05-M从既有用例确定性派生（诱饵、注入、中间产物对账全部预登记），**四臂闸门全过**（空跑0分、参考解60/60、语义等效重构60/60不因排版误杀、单点篡改恰好失去被命中检查的权重），是否运行由11月14日决策门决定。④判卷覆盖范围：[正式比较表](reports/week3/formal-table.md)新增"判卷覆盖范围"一节并同步进[formal-table.json](ledger/formal-table.json)的`grading_coverage`字段，明确门槛测试不等于判卷器整体有效性验证。另修复verify_week2的越周误报（原始提交即复现的检查器缺陷）；新增[周报索引机器校验](scripts/verify_weekly_index.py)；全部检查纳入CI。周报正文见[第4周文字周报](reports/weekly/2026-11-07.md)，由本人发送。

2026-10-31整理第三周交付（统计窗口10月25日至31日）：本周新增产品运行8次（DSH 在 T01/T02/T03/T05 各重复两次，八次全部 60/60），另交付记账方式与一个闭环。重复批还改了两处判断：T05 那次 30/60 在两次重复里没有复现（60/60、60/60），只能算单次抽样；其原因也查到了具体两处数值错误（B001 净额 10200 而非 8200，汇总与自身台账差 10000/8000），见[CL-04](ledger/conclusions/CL-04.json)。47条运行按唯一ID和十个字段登记进[运行台账](ledger/runs.jsonl)，产品运行、自测、离线复算、判卷回归、裸模型探针、接口预检拆成[六本互不相加的账](ledger/accounts.json)；[正式比较表](reports/week3/formal-table.md)只纳入规则冻结、题面有效、证据有效、无污染的运行，29条正式轨道记录全部入选、0条被剔除，五款各有5条可判运行，但因模型未证实、协议为草案，表内给分不给名次。判卷三道守卫补[修订档案](ledger/revisions/index.json)（修前/修后代码、正例、近似错误例、独立验收、历史复算影响），并用[另一套实现](scripts/independent_check.py)复核22例36个判定、0分歧。规范与复核命令见[台账与归因规范](docs/ledger.md)，过程与结论见[第三周阶段报告](reports/week3/stage-report.md)和[10月31日文字周报](reports/weekly/2026-10-31-draft.md)；周报仍由本人发送，未发送不写成已交付。

2026-10-25整理第二周交付（统计窗口10月18日至24日）：新增已接受任务14次，有效9、失败0、未知5。其中真实模型WorkBuddy任务4次，Codex/DSH固定响应任务7次，WorkBuddy固定响应校准3次；后10次没有神经模型推理。两次接受前配置拒绝另列，界面预检计零任务。[文字周报草稿](reports/weekly/2026-10-24-draft.md)、[逐次运行登记](supplements/week2/executions.json)、[阶段报告](reports/week2/stage-report.md)已同步，尚未发邮件，由本人发送。

24日[Codex/DSH四次正式固定动作对照](reports/controlled-adapter-v1.md)均通过成功文件或预期错误契约；[WorkBuddy三次接入校准](reports/controlled-workbuddy.md)均未走通，保留为未知，不给产品判负。[三款GUI接口预检](reports/gui-interface-preflight.md)保留版本、界面原图和入口限制。当前只控制指定工具链路的生成动作，未完成五产品全部统一模型或完整Skill消融，旧分不改。

2026-10-23完成[五产品归因边界核对](reports/attribution-boundaries.md)：逐款列模型请求/标签、Skill部分控制或未知、实际边界和停止条件，核对旧15轮全部尝试。本次新增产品运行0次；未将DSH内置Skill保留写成全部关闭，也未将条件通过率用于纯Harness排名。来源字段、SHA及三轮配置见[JSON](reports/attribution-boundaries.json)。

2026-10-22实测及23日材料更新：[阶段报告](reports/week2/stage-report.md)及[验收要求映射](supplements/week2/requirements.md)。当时新增WorkBuddy原生桌面任务4次，有效通过3、失败0、未知1；[v1](reports/window-reopen-v1.md)保留旧关窗采集缺口，另行登记的[v2一对任务](reports/window-reopen-v2.md)验证直接原生取回及关窗观察，不替换旧未知。另有22组合成答案、20次守卫核查及25份旧产物复算，修正三类判卷缺口；七项未知设定下一步及停止条件。本周最新计数见上方25日整理记录，文字周报由本人发送，不用PDF。

截至2026-10-16，原五产品五题的25个选定组合、31个公开证据包及26次旧评分已保留。另行预先登记的21个固定文件契约/权限对照实验位已全部执行并封存，见[补测索引](public/supplements/contracts-v2/README.md)。当前[报告v2](reports/report.md)以Harness边界观察为主，[派生复核](reports/evaluation-v2.md)另列字段差异、声明权重和时间证据。

[2026-10-16方法修订](docs/revision-v2.md)保留旧协议、用例、原件及分数，并分别呈现共同界面契约、额外执行链、业务错误和证据缺口。[旧分析口径](docs/exploratory-analysis-plan.md)及[旧报告原文](reports/report-v1-2026-10-14.md)仍可追溯。模型、Skill和权限未匹配的部分保持因果未知；不发布五产品纯Harness排名。

阅读[书面报告](reports/report.md)和[现场证据索引](public/pilots/README.md)，复核原生交付、现场事件、失败attempt与归因边界。

仓库更新见[变更记录](CHANGELOG.md)，邮件周报见[个人周报索引](reports/weekly/README.md)。2026-10-17周报已按本人确认的发送版本归档。

## 归因原则

模型、Skill、工具权限和Harness会共同影响结果。无法把五产品换成同一模型和同一Skill时，主实验只能比较固定配置的端到端表现。研究者通过现场证据定位故障，再用同模型/同Skill的匹配对照或Harness内消融验证候选原因。没有对照的推测标为待验证，不声称已剥离模型影响。

详见[已执行的评测方案](docs/evaluation-plan.md)、[归因定责](docs/attribution.md)、[Harness 执行链归因补充](docs/harness-attribution-supplement.md)、[原评分细则](docs/rubric.md)和[产品来源](docs/products.md)。补充方法把输入传递、请求执行、文件落地、错误反馈和状态保存作为观察主体；业务答案正确与否另记。[已实施的执行链复核](reports/harness-observations.md)逐项列出DSH六轮预试的写入与错误反馈对应，后续正常编辑不会被算作写入失败。官方能力介绍仅用于锁定入口，不代替实测。

当前材料支持探索性任务比较和有限许可对照，尚未完成五产品排除模型/Skill干扰的独立因果比较。2026-10-20仓库审查补公开6份原先遗漏、哈希已在旧包登记的核查附件，并新增[公开证据定位检查](public/supplements/contracts-v2/evidence-locators.md)及E2交付分母；封存包、旧分和已发周报未覆盖。各报告的用途及历史状态字段说明见[报告索引](reports/README.md)。

## 作业材料映射

| 要求 | 材料 | 当前状态 |
|---|---|---|
| 评测方案 | [已执行方案](docs/evaluation-plan.md)、docs/exploratory-analysis-plan.md、supplements/contracts-v2/protocol.json | 原25组合及21轮补测分别统计；docs/protocol.md及config/protocol.json为未实施75轮草案 |
| 用例：任务、输入、完成条件 | cases/T01至T05，prompt.md、inputs、case.json | 已设计；可离线核验 |
| 表现现场 | public/pilots、public/supplements/contracts-v2 | 旧31个包及25/25组合、新21/21补测；失败、诊断和预算局限保留 |
| 赋分、标准、理由 | config/rubric.json、docs/rubric.md、reports/exploratory-score-review.json | 26次逐项审阅；缺证项保留null及范围 |
| 书面竞品报告 | reports/report.md、reports/evaluation-v2.json、reports/permission-pairs-v2.json | Harness边界为主，业务及旧分辅助；三组实际许可对照与条件核对单列 |
| 每周六个人周报邮件 | reports/weekly/README.md、reports/weekly/2026-10-17.md、reports/weekly/2026-10-31-draft.md、reports/weekly-template.md | 10月17日周报已发送；10月31日正文已写完待本人发送 |
| 运行台账与归因定责 | ledger/runs.jsonl、ledger/accounts.json、ledger/unknowns.json、ledger/run-inventory.md、docs/ledger.md | 47条运行十字段登记；逐条日期与窗口归属见[运行逐条清单](ledger/run-inventory.md)；六账分列；七项未知各带影响/下一步/停止条件 |
| 正式比较表与门槛 | reports/week3/formal-table.md、ledger/formal-table.json | 四道门槛逐行校验；排名门槛无人满足，名次保留为null |
| 判卷修订留档 | ledger/revisions/index.json、scripts/independent_check.py | 三条修订六件套齐全；独立实现复核22例36判定、0分歧 |
| 个人开源GitHub链接 | https://github.com/llongwang751-arch/tx-harness，MIT | 公开方案、代码、真实预试与报告 |

## 快速开始

需要Python3.11或以上，无外部Python依赖。请从仓库根目录运行：

```powershell
python -m harness_eval audit
python -m unittest discover -s tests -v
python scripts/analyze_evaluation_v2.py --check
python scripts/verify_contracts_v2.py --check
python scripts/audit_contract_evidence.py --check
python scripts/audit_grader_v3.py --check
python scripts/verify_week2.py --check
python scripts/verify_window_reopen.py
python scripts/verify_window_reopen_v2.py
python scripts/audit_attribution_boundaries.py --check
python scripts/audit_controlled_adapter.py --check
python scripts/audit_controlled_workbuddy.py --output reports/controlled-workbuddy.json --check
python scripts/verify_gui_controls.py
python scripts/analyze_permission_pairs_v2.py --check
python scripts/ledger.py --check
python scripts/verify_run_inventory.py --check
python scripts/audit_behavior_protocol.py --check
python scripts/verify_weekly_index.py --check
python scripts/ledger.py reproduce CL-01
python scripts/ledger.py reproduce CL-02
python scripts/independent_check.py
python -m harness_eval --help
```

台账相关命令只读公开文件：`ledger.py --check` 重算 47 条运行记录、四道门槛、六本账、结论哈希与修订档案；`reproduce` 重跑对应结论并打印可比较的输出；`independent_check.py` 用另一套实现复核判卷守卫。

后续新产物的有效性验收入口见[evaluation_v3](evaluation_v3/README.md)，例如`python -m evaluation_v3.grader --case T03 --outputs <产物目录>`。新版看`accepted`，旧数值明确置于legacy_artifact_result中，不把旧60分误读成新增契约通过；新批次须先登记规则和代码版本。

下面保留工具使用方法。若继续开展确认性实验，先锁定版本/模型/技能条件并冻结协议；当前五题比较已经按探索性口径完成。每次 `prepare` 只复制参与者可见的prompt和inputs；oracle和评分程序留在评测员目录。把workspace复制/挂载到隔离的产品目录，不让任何参评产品读这个评测仓库。

```powershell
python -m harness_eval prepare --product codex --case T01 --replicate 1 --track pilot
```

按[现场操作单](docs/collection.md)采集后，填写人工判断、封存、评分。原确认性草案安排五产品×五任务×三次，共75个实验位；公告没有要求这组重复，本次交付不据此追加实验。工具生成顺序、验收与汇总；scripts提供三款本地原生CLI的预试适配器，默认dry-run，显式--execute才执行，不能代替五产品实际操作或自动登录。

## 目录

```text
config/         协议、评分权重、产品入口登记
docs/           方法、归因、采集、评分与提交说明
cases/          五套任务、两个行为变体（T03-M/T05-M，冻结未运行）、原始输入、仅供评测员使用的答案
harness_eval/   标准库CLI：准备、记录、核验、封存、打分、汇总
evaluation_v3/  新增验收门槛；保留旧判卷与分数，不另计综合分
tests/          验收判定与证据门槛的回归测试
ledger/         运行台账：47条运行、逐条清单、六本账、正式比较表、未知登记、结论与判卷修订档案、独立复核包
reports/        完整探索性报告、逐项评分、周报与确认性草案
reports/weekly/ 已发送邮件周报的Markdown归档与索引
supplements/    新补测预登记协议、变体输入与提示词、行为协议v1
runs/           本地采集包（Git忽略）
public/pilots/  原31个公开现场包
public/supplements/  新21轮补测现场、原件与分母
public/grader-audit-v3/  合成判卷样例，不能当作产品运行
public/runs/    经审查导出的公开证据包（可提交）
private/        私有原始记录（Git忽略）
```

Hash帮助复核版本与文件一致性，无法证明记录者没有造假。任务和答案公开也有记忆污染风险，因此本套任务用于过程诊断，不作模型能力通用排行榜。正式报告注明作者、采集日期、账号条件、入口、版本与研究局限。
