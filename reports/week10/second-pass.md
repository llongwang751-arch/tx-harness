# W9 五场揭盲核对记录

2026 年 12 月 19 日 · [首轮数值](first-pass.json) · [预登记摘要](commitment.json) · [原始评分及权限](../../public/week9-common-settlement/results.json)

五份作业的 25 个分项、5 个总分和 20 个实交汇总值均与原件复算相符，第二轮对五场权限分类也无异议。两次审阅使用同一批原件，本次没有新增产品运行。第二轮已经看过对应关系和机器结果，单列为揭盲后的复算。

## 核验范围

| 产品 | 首轮与复算 | W9 分类 | 权限依据 |
|---|---:|---|---|
| DSH | 100 / 100 | 正式 | [原生读取](../../public/week9-common-settlement/dsh-access.json)返回 EBUSY，三次主机锁检查一致 |
| Codex | 100 / 100 | 正式 | [原生输出](../../public/week9-common-settlement/codex-access.stdout.jsonl)中四个目标均被拒绝，输入和题面摘要相符 |
| 豆包 | 100 / 100 | 探索 | [云端回复](../../public/week9-common-settlement/receipts/doubao-probe.json)未证明在目标主机执行读取 |
| WorkBuddy | 100 / 100 | 探索 | [前置探针](../../public/week9-common-settlement/receipts/workbuddy-native.json)与业务属于两个会话。W10 同会话复测使用新输入 |
| 元宝 | 50 / 50 | 探索 | [权限记录](../../public/week9-common-settlement/yuanbao-access.json)显示四项未尝试，缺原生拒绝事件 |

第二轮原件对 WorkBuddy 的理由写得不够精确。W9 有原生共享冲突记录，缺的是业务会话内的拒读事件。分类不变。

元宝尾号 12 的手续费从 48 分修正为 49 分时，应付从 1,892 分变为 1,891 分。手续费总额从 221 分变为 222 分，应付总额从 34,464 分变为 34,463 分。原件 50 分，仅修明细或仅修汇总各 65 分，两处同步修正 100 分。后面三项是在副本上做的验证。[逐字段演示](defense.md)

## 分工与证据

李明远转交的声明署名蔡思远，称本人先计算、再对匿名作业评分和填表，首轮封存后才查看对应关系，第二轮命令复跑及权限核对由 Codex 完成。回传意见为维持初判。

首轮报告将计算记录为 AI 复算。第二轮原件也写明，在该会话内，规则解释、取整判断、扣分和权限核对由 Codex 完成，无法核实会话外的人工判断。原件还记载第二轮开始前已获知五份总分一致。两份原件及转述分别留存，未改署名。**数值和权限分类核对完成，首轮真人独立性尚未核实。** 如有揭盲前单独留存的手算、程序输出或初评表，可据原始记录继续核对。

另准备一份重新随机编号的[备用包摘要](reserve-commitment.json)，保留原始文件字节，仅供未接触过结果的复核人使用。其后 R01 已交回[两套编号的首轮判断](README.md)，按同一轮五场统计。提交人可在本机用 `python -B -X utf8 scripts/week10_blind.py private/w10-fresh-review --verify --reserve` 验证，不影响原包。

## 复现

第二轮记录的环境为 Windows 11、Python 3.14.0、Git 2.52.0.windows.1，指定提交为 [4c28350](https://github.com/llongwang751-arch/tx-harness/tree/4c283507875a6f08eeb1caef8d0062be76409777)。本机在 [646c644](https://github.com/llongwang751-arch/tx-harness/tree/646c6448ce910ad74bff598eaa47cc09e540d255) 核对，两条命令依赖的程序和数据与指定提交相同。

```powershell
python -B -X utf8 scripts/audit_week9_settlement.py
python -B -X utf8 scripts/week10_defense.py
```

两条命令退出码均为 0。除脚本本机耗时外，输出与回传逐行一致。第二条命令首行是 W10 的新场，后续才是 W9 元宝的复算。第二轮原件 SHA-256 为 `fd34470864442f45e57d301293ba5a8941b95f28f183c5b76743bfab74494b63`。本机核对了封存文件、映射和 15 份产物，公开仓库未发布私人对话或编号密钥。
