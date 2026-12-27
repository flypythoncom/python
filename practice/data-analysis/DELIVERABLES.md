Independent assignments. Every case uses work/ID/ with handoff.xlsx and
handoff.md (>=60 characters in learner language, include the first TWO
summary figures as digits, evidence, limitation and next action). Workbook:
detail sheet = unchanged source CSV with original headers and order, plus
a final decision column ONLY when specified. summary sheet = two columns
(key, numeric value), NO header, exact key order below, values not formulas.
For chart cases also add series sheet with no header, YYYY-MM and numeric
value in chronological order. Use the series to draw labeled trend.png,
at least 480x300. Source cases/ID.csv except clean uses expenses.csv.

- read: decision include for first staff shift per day, extra for subsequent
  shifts (retain hours). Keys staff (distinct across dates), day1, day2
  (distinct people each day), hours (all shifts).
- clean: decision include, review or duplicate. Keys included, review,
  duplicate (counts), known_cents (confirmed sum in cents).
- audit: decision include, review or duplicate. Keys payable, held, repeated
  (three sums in whole yuan). Mark large payments for manual attention in memo.
- charts: keys leads, deals, rate (overall conversion in basis points,
  1%=100), best (month number by conversion). series monthly conversion in
  percent units, two decimals. Include the chart.
- report: keys north, south, gap (store results after costs and refunds,
  absolute difference in yuan). Add report.docx with both store results as
  digits in paragraphs, >=60 characters, decision, caveat and next step.
- brief: keys red, blue (overall late rates in basis points), reopenRed,
  reopenBlue (counts). Memo and brief.pptx state both rates as percentages
  without trailing zeroes. Use >=3 slides with editable text on EACH.
- final: decision include, refund, review or duplicate. Keys paid, refunded
  (positive sums in yuan), net, review, duplicate (last two are counts).
  series monthly net receipts. Deliver trend.png, report.docx and brief.pptx
  matching the above Office requirements. Embed the original chart in BOTH
  documents. Paid and refunded totals must appear in editable text in both.
  Include the net amount, review items, decision and next steps.

Use the learner's language for report text, slide text and chart labels.
For Chinese charts, choose an installed CJK font and check the rendered labels.
If no suitable font is available, preserve the numeric labels and explain
any English fallback in the conversation. Keep technical file and key names.
Check for clipped slide text, unreadable labels and overlapping pictures.

File contract for the Agent, not a checklist for the learner. Use out/ for
transactions.csv, final/ for orders.csv. Never use real client data.
1. read: show a few sample rows. Ask what one row and amount represent
   (export field definition: amount is the order total, quantity is items).
   Save orders.xlsx with original headers, values, order and all rows.
2. clean: show suspicious examples without deciding. Save clean.xlsx and
   exceptions.xlsx with the same columns, every source row accounted for.
3. audit: write audit.json with order_id, amount, decision (keep_review or
   remove), duplicate_excess in currency units, from learner instructions.
4. charts: regions.png (regional bars), trend.png (monthly line), each
   labeled >=480x300. Generate both from chart-data.json with regions
   {region: revenue} and trend {YYYY-MM: revenue} in money units.
5. report: report.docx with a finding, limitation and action (>=60 characters).
6. brief: brief.pptx with >=3 slides, editable text on each. Both Office
   files must state kept count and revenue to two decimals in text (Word
   paragraphs, PPT text boxes), embed both original PNGs as pictures.
7. final: first state the store's requirement. Counted revenue must reconcile
   exactly to East, South, West and North. Ask how to handle a missing region.
   Keep the six original fields intact and record any follow-up separately.
   Produce all above except audit.json. Also create
   results.json with rows_total, duplicates_removed, rows_clean, total_revenue,
   avg_order_value, total_quantity, revenue_by_region, top_category,
   first_date, last_date (ISO). Round money to cents. report.md must contain
   ## Data quality, ## Findings, ## Appendix and revenue without thousands
   separators. The helper runs the pinned original capstone verifier locally.

## 中文交付说明

以下是给 Agent 的文件约定。文件名、字段、数值单位和顺序按上面的英文契约执行，
不要把技术清单念给学员。只使用教学样表，正文、图表标签和汇报使用学员的语言。
中文图表先检查字体，导出后检查裁切、文字遮挡和图片重叠。

- 前六节使用 transactions.csv，交到 out/。依次交付保留原表的订单簿、清洗与排除表、
  异常核查记录、区域柱状图和月度折线图及绘图数据、Word 报告、至少三页可编辑 PPT。
  两份文档都需含原图、有效笔数和保留两位小数的营业额。报告写发现、限制和下一步。
- 毕业换用 orders.csv，交到 final/。先向学员说明每笔计入收入都要能归属到四区之一，
  四区合计要与本期营业额一致。让学员决定地区空白时如何对账和跟进。原始六列保持原样，
  另记跟进说明。
  除异常核查记录外，完成同类交付，另交 results.json 和用于原毕业验收的 report.md。
- 每次独立委托交到 work/课次标识/。handoff.xlsx 保留原始明细的表头和行序，按约定附
  决定列及无表头的汇总表。handoff.md 至少 60 个字符，用数字列出前两项汇总，交代证据、
  限制和下一步。人事核对人数与工时，财务核对票据，采购复核付款，市场分析转化趋势，
  店长需要门店对比报告，客服需要可编辑的支援建议汇报，季度对账要同时交图、报告和汇报。
  图表任务附按月份排序的数据表，核对图表与交付文件使用相同数据。
