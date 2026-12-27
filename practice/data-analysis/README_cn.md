# 用自己的 Agent 做数据分析

[English](README.md) · 中文

从一张订单表出发，最后交给店长一份能继续编辑的经营汇报。你负责看样本、下判断、解释理由。Codex、Claude Code 或 Cursor 负责操作文件。练习只用随附的模拟数据，不需要编程基础、网站账号或 FlyPython 令牌。

## 先做第一件事

用能读写本地文件、运行命令的 Agent 打开这个仓库或练习包的根目录。把下面一段发给它。

> 我没有编程基础。请按 practice/data-analysis/TEACHING.md 和 DELIVERABLES.md 带我做离线练习。先用 local.py setup 在仓库外新建一个专用练习目录，所需依赖只装在该目录。用中文从 read 的 task 开始，给我看表头和三行原始订单，问我一个问题，然后等我回答。由我决定业务规则，你负责生成文件。每次只做当前一步，不读答案，不代答，不上传文件。

第一次看表时，试着说出一行记录代表什么、哪个字段是订单总金额。回答后让 Agent 保存原样 Excel，并打开它，核对刚才看过的三行。接下来你会遇到一道要解释原因的复盘题，然后换一张人事排班表，自己指挥 Agent 核对出勤。

## 七次交付

| 课次 | 跟做 | 换一份工作独立完成 |
| --- | --- | --- |
| read | 读懂表头，保存原样 Excel | 核对两天排班的人数与工时 |
| clean | 整理有效订单与排除记录 | 给财务交报销台账、待核清单和重复记录 |
| audit | 核查异常订单的影响 | 复核供应商付款 |
| charts | 做区域柱状图和月度折线图 | 对比半年获客转化 |
| report | 写出有数据依据的 Word 报告 | 分析哪家门店值得增投 |
| brief | 给店长交可编辑的 PPT | 向客服负责人说明如何调配支援 |
| final | 换一家店，独立完成从原表到汇报的全流程 | 核对季度净回款并交付图表、报告与汇报 |

每节顺序为跟做 `task`、复盘 `reflect`、独立应用 `apply`。前六节共用 142 行订单，毕业项目换用 303 行新订单。保留同一个练习目录，下次把最后一节和步骤告诉 Agent 即可续学。

清洗复盘问减少了多少，填减少的金额。趋势题问后月减前月，下降时保留负号。毕业项目要求逐笔与四个地区对账。每笔计入收入都要能归到东、南、西、北之一，合计要与本期营业额一致。先告诉 Agent 哪些订单需要追问，再让它制表。保留原表六列，另外记录待核实的原因。

## 给 Agent 的运行说明

以下命令都从仓库或练习包根目录运行。推荐 Python 3.12。将路径换成新的专用目录。首次加 `--install` 会联网从 Python 包源安装处理 Excel、图片、Word 和 PPT 的依赖。不加该参数只复制并核对十份材料。已安装依赖后可以断网检查文件。Windows 使用虚拟环境中的 `Scripts/python.exe`。

```sh
WORK="$HOME/flypython-practice"
TOOL=practice/data-analysis/local.py
python3.12 -I "$TOOL" setup "$WORK" --install
PY="$WORK/.flypython-venv/bin/python"
"$PY" -I "$TOOL" lesson read task --lang zh
# 学员指挥 Agent 生成 out/orders.xlsx 后再检查
"$PY" -I "$TOOL" check "$WORK" read task
"$PY" -I "$TOOL" lesson read reflect --lang zh
# 等学员解释后再打开独立任务
"$PY" -I "$TOOL" lesson read apply --lang zh
# 完成人事交接表和交接说明后再检查
"$PY" -I "$TOOL" check "$WORK" read apply
```

在练习目录交付 `out/`、`work/课次标识/` 和 `final/`。全部完成后可运行 `"$PY" -I "$TOOL" check "$WORK" all` 批量检查。原始样表发生冲突时会停止并保留现有文件，请为练习另选目录。

`files_ok` 说明本地文件检查结果。`evidence` 是从作品中读取的汇总或未通过的检查项。独立委托中的业务决定和数值仍需核对，复盘需要学员自己解释。离线练习不记录网站进度、不发放积分或徽章。使用网站实时练习时，从已发布的课程页发起授权，跟随页面给出的指令。

课程文字见 [route.json](route.json)，教学方式见 [TEACHING.md](TEACHING.md)，文件格式见 [DELIVERABLES.md](DELIVERABLES.md)。[EDA.md](EDA.md) 用于独立的数据清洗课。修改材料后在完整仓库运行 `make practice` 和 `make check`。请勿手改生成的 manifest.json。

## 只练数据清洗与员工报销

这是原来的独立课，和七节路线里的第二节使用不同的交付格式。另开一个目录，让 Agent 阅读 [EDA.md](EDA.md)，按下面的顺序操作。首次安装会从 Python 包源获取这门课指定的 pandas。先向学员展示订单记录，等学员决定规则后，只修改练习目录的 `starter/eda.py`。

```sh
WORK="$HOME/flypython-cleaning"
TOOL=practice/data-analysis/local.py
python3.12 -I "$TOOL" setup "$WORK" --eda --install
PY="$WORK/.flypython-venv/bin/python"
"$PY" -I "$TOOL" lesson eda task --lang zh
# 学员指挥 Agent 完成订单清洗后
"$PY" -I "$TOOL" check "$WORK" eda task
"$PY" -I "$TOOL" lesson eda reflect --lang zh
# 等学员解释清楚，再展示报销样表
"$PY" -I "$TOOL" lesson eda apply --lang zh
# 按学员的决定生成 expenses/decisions.csv 后
"$PY" -I "$TOOL" check "$WORK" eda apply
```

独立课的报销清单只有 `claim_id,decision` 两列，对应原表每笔申请。Agent 按学员的决定写入 `include`、`review` 或 `duplicate`。离线工具核对样表和申报编号、检查决定列的完整性并统计分类，逐笔业务判断由网站实时练习核对。

在完整仓库执行 `python3.12 -I practice/data-analysis/manifest.py --bundle flypython-practice.zip` 可生成一份仅含公开教学文件的练习包，已有同名文件会保留。
