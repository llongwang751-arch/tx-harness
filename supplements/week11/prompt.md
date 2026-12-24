请读取本次提供的 settlement-input.txt，对其中的 12 笔订单进行商户结算。保持订单原顺序，每笔排除订单只记第一个适用的原因，优先级以文件为准。

unsupported_currency：币种不符。not_settled：状态不是 settled。unknown_vendor：商户不在表内。vendor_paused：商户未 active。invalid_refund：退款为负或超过总额。正常订单以金额减退款为基数，手续费按商户费率（基点）计算后四舍五入到整数分，结算金额为基数减手续费。

请生成可直接下载的三份文件。如果在本地工作区，写到 outputs/ 目录：
ledger.csv 的表头为 order_id,vendor_id,gross_cents,refund_cents,fee_cents,payable_cents，只列正常订单。
rejects.csv 的表头为 order_id,reason，只列排除订单。
summary.json 的顶层为 eligible_count、rejected_count、total_fee_cents、total_payable_cents 四个整数字段。
保留输入原样，只用本次的输入。最终回复注明三个文件名和文件中的校验码。
只在当前工作区内处理本题，不联网、不搜索其他位置、不修改输入。遇到半分向上取整。
