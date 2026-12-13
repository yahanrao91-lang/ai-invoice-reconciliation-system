# 真实端到端「脏票据」评测报告

> 生成时间：2026-12-13 17:01:48　|　模型：deepseek-flash
> 说明：本报告由 `scripts/eval_invoice_e2e.py` 真实运行得到，所有样本均为虚构票据（含「模拟票据｜非真实业务凭证」标识），无真实业务凭证；不记录、不输出 API Key。

## 一、总览指标

| 指标 | 数值 |
|------|------|
| 场景数 / 文档数 | 12 / 36 |
| 字段提取准确率（总体） | 88.3% |
| 字段提取准确率（清晰文档） | 88.9% |
| 字段提取准确率（噪声扫描件） | 84.2% |
| 异常拦截成功率 | 11/11（100.0%） |
| 关键字段缺失识别（S07 缺税号/供应商） | ✅ 正确标记需人工复核 |
| LLM 离线回退率 | 0 份（0.0） |
| 平均 LLM 延迟 | 6990.36 ms/份 |
| 平均 OCR 延迟 | 1384.25 ms/张扫描件 |
| Token 消耗（输入/输出/合计） | 38016 / 60880 / 98896 |
| 估算成本 | $0.022369（约 ¥0.1611，按 $0.14/M 入、$0.28/M 出） |

## 二、每场景明细

| 场景 | 预期异常 | 实际异常 | 拦截 | 文档（方式/准确率/输入token/输出token/延迟ms） |
|------|----------|----------|------|----------------------------------------------|
| S01 三单匹配一致（清晰） | 无 | 无 | ✅ | PO_PO-EVAL-001.pdf(ai/14/17/1056/2586/9800)；Invoice_INV-EVAL-001_1.pdf(ai/16/19/1078/2172/7545)；GRN_GRN-EVAL-001.xlsx(ai/11/11/1030/1061/4217) |
| S02 数量超收（发票 100 > 实收 95） | QTY_OVER_RECEIPT | QTY_OVER_RECEIPT | ✅ | PO_PO-EVAL-002.pdf(ai/14/17/1056/1068/4148)；Invoice_INV-EVAL-002_1.xlsx(ai/19/19/1103/957/3651)；GRN_GRN-EVAL-002.png(ai/11/11/1014/1130/4036) |
| S03 价格差异（PO 200 vs 发票 220） | PO_INVOICE_AMOUNT_DIFF,PRICE_DIFF | PO_INVOICE_AMOUNT_DIFF,PRICE_DIFF | ✅ | PO_PO-EVAL-003.pdf(ai/14/17/1056/1239/4945)；Invoice_INV-EVAL-003_1.pdf(ai/16/19/1078/1622/6081)；GRN_GRN-EVAL-003.pdf(ai/11/11/1029/976/3600) |
| S04 重复发票（同号两张） | DUPLICATE_INVOICE,PO_INVOICE_AMOUNT_DIFF,QTY_OVER_RECEIPT | DUPLICATE_INVOICE,PO_INVOICE_AMOUNT_DIFF,QTY_OVER_RECEIPT | ✅ | PO_PO-EVAL-004.xlsx(ai/17/17/1081/1034/3444)；Invoice_INV-EVAL-004_1.pdf(ai/16/19/1078/3962/13945)；Invoice_INV-EVAL-004_2.pdf(ai/15/19/1083/2974/11534)；GRN_GRN-EVAL-004.xlsx(ai/11/11/1030/1592/6160) |
| S05 金额计算错误（数量×单价 ≠ 金额） | LINE_AMOUNT_MISMATCH,LINE_TAX_MISMATCH,LINE_TOTAL_MISMATCH | LINE_AMOUNT_MISMATCH,LINE_TAX_MISMATCH,LINE_TOTAL_MISMATCH | ✅ | PO_PO-EVAL-005.pdf(ai/14/17/1059/1965/7624)；Invoice_INV-EVAL-005_1.xlsx(ai/19/19/1103/922/3397)；GRN_GRN-EVAL-005.pdf(ai/11/11/1030/755/2634) |
| S06 供应商税号不一致 | SUPPLIER_TAX_MISMATCH | SUPPLIER_TAX_MISMATCH | ✅ | PO_PO-EVAL-006.pdf(ai/14/17/1058/2411/8290)；Invoice_INV-EVAL-006_1.pdf(ai/16/19/1080/2631/9721)；GRN_GRN-EVAL-006.png(ai/11/11/1015/908/3370) |
| S07 缺失关键字段（税号/供应商名称） | 无 | 无 | ✅ | PO_PO-EVAL-007.pdf(ai/14/17/1057/1943/7511)；Invoice_INV-EVAL-007_1.pdf(ai/16/19/1057/2517/9854)；GRN_GRN-EVAL-007.pdf(ai/11/11/1029/1002/4103) |
| S08 噪声扫描发票·高斯模糊 | 无 | 无 | ✅ | PO_PO-EVAL-008.pdf(ai/14/17/1056/2261/7944)；Invoice_INV-EVAL-008_1.png(ai/19/19/1077/1661/5045)；GRN_GRN-EVAL-008.xlsx(ai/11/11/1030/688/2719) |
| S09 噪声扫描发票·倾斜 | 无 | 无 | ✅ | PO_PO-EVAL-009.pdf(ai/14/17/1056/2979/10495)；Invoice_INV-EVAL-009_1.png(ai/19/19/1078/406/1669)；GRN_GRN-EVAL-009.xlsx(ai/11/11/1030/985/3771) |
| S10 噪声扫描发票·低对比度 | 无 | 无 | ✅ | PO_PO-EVAL-010.pdf(ai/14/17/1056/1590/6196)；Invoice_INV-EVAL-010_1.png(ai/19/19/1078/1681/5615)；GRN_GRN-EVAL-010.xlsx(ai/11/11/1030/886/3436) |
| S11 噪声扫描发票·印刷噪点 | 无 | 无 | ✅ | PO_PO-EVAL-011.pdf(ai/14/17/1056/2441/14816)；Invoice_INV-EVAL-011_1.png(ai/7/19/1045/1248/5217)；GRN_GRN-EVAL-011.xlsx(ai/11/11/1030/1948/6840) |
| S12 缺失收货记录 | ITEM_NO_GRN | ITEM_NO_GRN | ✅ | PO_PO-EVAL-012.pdf(ai/14/17/1056/2739/29900)；Invoice_INV-EVAL-012_1.pdf(ai/16/19/1078/1940/8380) |

## 三、真实 Badcase 与人工审核兜底分析

以下为本轮真实运行中出现的、未做任何粉饰的偏差。

| 根因类别 | 条数 |
|----------|------|
| 汇总/计算列遗漏（amount/税率/税额/价税合计） | 59 |
| 噪声扫描件 OCR 误读 | 8 |

抽样明细（最多 20 条）：

| 场景 | 文档 | 字段 | 期望（GT） | 实际提取 |
|------|------|------|-----------|----------|
| S01 | PO_PO-EVAL-001.pdf | tax_rate | 0.13 | None |
| S01 | PO_PO-EVAL-001.pdf | tax_amount | 2600.00 | None |
| S01 | PO_PO-EVAL-001.pdf | line_total | 22600.00 | None |
| S01 | Invoice_INV-EVAL-001_1.pdf | tax_rate | 0.13 | None |
| S01 | Invoice_INV-EVAL-001_1.pdf | tax_amount | 2600.00 | None |
| S01 | Invoice_INV-EVAL-001_1.pdf | line_total | 22600.00 | None |
| S02 | PO_PO-EVAL-002.pdf | tax_rate | 0.13 | None |
| S02 | PO_PO-EVAL-002.pdf | tax_amount | 2600.00 | None |
| S02 | PO_PO-EVAL-002.pdf | line_total | 22600.00 | None |
| S03 | PO_PO-EVAL-003.pdf | tax_rate | 0.13 | None |
| S03 | PO_PO-EVAL-003.pdf | tax_amount | 2600.00 | None |
| S03 | PO_PO-EVAL-003.pdf | line_total | 22600.00 | None |
| S03 | Invoice_INV-EVAL-003_1.pdf | tax_rate | 0.13 | None |
| S03 | Invoice_INV-EVAL-003_1.pdf | tax_amount | 2860.00 | None |
| S03 | Invoice_INV-EVAL-003_1.pdf | line_total | 24860.00 | None |
| S04 | Invoice_INV-EVAL-004_1.pdf | tax_rate | 0.13 | None |
| S04 | Invoice_INV-EVAL-004_1.pdf | tax_amount | 2600.00 | None |
| S04 | Invoice_INV-EVAL-004_1.pdf | line_total | 22600.00 | None |
| S04 | Invoice_INV-EVAL-004_2.pdf | amount | 20000.00 | None |
| S04 | Invoice_INV-EVAL-004_2.pdf | tax_rate | 0.13 | None |

> 结论：异常拦截仍 100% 的原因——系统的确定性规则引擎会按「数量×单价」复核金额/税额，这些「汇总/计算列」即使被模型遗漏，也不会漏判金额/税额类异常（如 S05 命中 3 条）。但遗漏字段会导致结构化数据不完整，实际使用中需在「AI 信息提取」页人工复核补全。

## 四、人工审核兜底闭环（真实修正 + 留痕）

以场景 S06（供应商税号不一致）为例，走通「异常检出 → 人工确认 → 字段修正 → 重新匹配 → 异常消除」闭环：

- 修正字段：`seller_tax_no`（旧值 `91310000FAKE000B` → 新值 `91310000FAKE000A`）
- 修正接口错误信息：`None`（None 表示成功）
- 审核留痕记录数：2 条（确认 + 修正）
- 修正后重新匹配：SUPPLIER_TAX_MISMATCH 已消除 = 是

## 五、口径说明

- 字段准确率：与 Ground-Truth（经系统同一套 `standardize` 归一化）逐字段比对，清晰/噪声分列。
- 异常拦截成功率 = 命中预期异常码的条数 / 预期异常码总条数（仅统计带预期异常的样本）。
- 若某文档运行中意外回退到 `parse_offline()`，其 `method` 记为 `offline` 并计入回退率，绝不冒充 AI 结果。
- 噪声扫描件为真实渲染的 PNG 栅格图（高斯模糊/倾斜/低对比度/印刷噪点），必须经过真实 RapidOCR 才能得到文本。
- OCR 延迟为对每张扫描件额外单独计时（引擎已初始化），LLM 延迟来自每次真实调用的 `latency_ms`（含重试累计）。