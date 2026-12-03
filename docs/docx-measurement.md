# 从 DOCX 样张量取格式

先选取能代表课程要求的对象，例如封面标题、一级标题、包含两行以上文字的正文段落。记录一小段可定位的原文。用 DOCX 查格式声明，用 PDF 查文字落在页面上的位置；两者都保留来源和单位。测得的课程专用数值写入从 `course-report` 派生的 preset。

## 读取 Word 保存的数值

在仓库根目录运行。脚本只读 DOCX，使用 Python 3.9+ 标准库。将路径和搜索词换成实际样张的内容。

```bash
python3 docs/tools/measure_docx.py "课程样张.docx" --text "实验目的"
python3 docs/tools/measure_docx.py "课程样张.docx" > /tmp/course-format.json
```

`sections` 按节给出纸张、四边页距、装订线、页眉页脚距纸边的位置以及文档网格。`paragraphs` 给出部件、段落序号、原文、段落属性和逐段文字（run）的字号与字体声明。先用 `--text` 找到样本，再看该段落对应的 `section`。页眉和页脚按部件名定位，某节省略引用时还可能沿用前一节。

每个值都有 XML 原值 `raw` 和来源 `source`。工具逐属性读取文档默认值、沿 `basedOn` 继承的段落样式、字符样式和直接格式。例如，`sz.val = {"raw": "22", "source": "pStyle:CourseBase", "pt": 11.0}` 表示该文字从段落样式取得 11 pt 字号。同段另一处文字若显示 `source: "rPr"`，说明那一段文字单独指定了属性。缺失字段只说明在已读取的层级中未找到声明。

| 要测的值 | 查看字段 | 解释 |
| --- | --- | --- |
| 页面尺寸与边距 | `pgSz.w/h`、`pgMar.left/right/top/bottom` | 普通整数单位为 twip，1440 twip = 72 pt = 25.4 mm。分节、装订线和镜像页边距都会影响页面左右位置。 |
| 中文与西文字号、字体 | `runs[].format` 中的 `sz.val`、`szCs.val`、`rFonts.*` | 字号整数以半磅计，24 表示 12 pt。`eastAsia` 和 `ascii` 等字段分别用于不同文字，`*Theme` 是主题引用。实际字形还取决于主题和机器安装的字体。 |
| 首行或悬挂缩进 | `ind.firstLine`、`ind.hanging` 及各自的 `*Chars` | 长度用 twip，字符数用百分之一字符。`firstLineChars=200` 是两字。保留字符单位，连同段落左右缩进、编号和实际换行一起核对。 |
| 行距 | `spacing.line` 和 `spacing.lineRule` | 同一个原值 360，在 `auto` 下是 360/240 = 1.5 倍，在 `exact` 下是固定 18 pt，在 `atLeast` 下是最小 18 pt。 |
| 段前、段后与网格 | `spacing.before/after`、`beforeLines/afterLines`、`*Autospacing`、`contextualSpacing`、`docGrid.linePitch`、`snapToGrid` | `*Lines` 单位为百分之一行。自动段距、同样式段间距处理、网格和空段落都可能改变实际留白；在真实相邻段落上复核。 |

这些是 XML 属性的声明值。工具会标记表格内段落与显式编号段落；条件表格样式、编号级别、主题字体解析、浮动对象和文本框仍需结合原文件及渲染结果判断。封面使用图片时，可在对应部件的 `wp:extent` 查宽高，`cx/cy` 每 36000 EMU 为 1 mm。表格可从 `w:tblW` 的类型与 `w:tblGrid/w:gridCol` 入手，自动或百分比表宽应在渲染后核实。字段定义见 [ECMA-376 第 1 部分](https://ecma-international.org/publications-and-standards/standards/ecma-376/)及 [Microsoft 的行距单位说明](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.wordprocessing.spacingbetweenlines.line?view=openxml-3.0.1)。

## 用 PDF 坐标校准派生 preset

优先使用教师随样张提供的 PDF，或在原字体环境中用 Word 导出。仅有 DOCX 时，可用 LibreOffice 导出参照 PDF，并记录渲染器及缺失字体。以下命令从仓库根目录执行，请替换样张和课程报告入口路径。测量脚本需要 Poppler 的 `pdftotext` 在 PATH 中。

```bash
out=$(mktemp -d)
soffice -env:UserInstallation="file://$out/lo-profile" --headless --convert-to pdf --outdir "$out" "教师样张.docx"
typst compile --root . --font-path assets/fonts examples/digital-logic.typ "$out/课程报告.pdf"
python3 docs/tools/measure_pdf.py "$out/教师样张.pdf" --page 3 --first "实验目的" --second "本次实验通过"
python3 docs/tools/measure_pdf.py "$out/课程报告.pdf" --page 3 --first "实验目的" --second "本次实验通过"
```

`--page` 按物理页从 1 计，两份 PDF 可分别指定页码。两个定位词各选该页唯一的行内片段，工具会忽略空白。输出单位为 pt，坐标从页面左上角起算。

- **标题到正文留白**看 `vertical_gap`，即下一行文字框顶端减去上一行文字框底端。根据差值调整派生 preset 的 `heading-block.below`，再测同一对文字。
- **实际行距**选同段内字号、字体一致的相邻行，看 `top_delta`。它是行框顶端之差；混排字体、公式和上下标会改变行框，宜换几个普通正文位置复核。
- **首行缩进**选同段首行和续行，看 `left_delta`。横排左对齐时，首行比续行右移 22 pt，结果为 −22 pt。测页边距应读取节设置，单行的 `xMin` 还包含缩进和对齐的影响。
- **扫描件、转曲文字或浮动图形**可能没有可匹配的文本。在已知纸张尺寸的完整页面上，按“像素距离 × 页面实际宽度 / 页面像素宽度”估算水平距离；垂直方向使用页面高度。标明估算和像素误差。裁剪截图缺少比例尺时，保留待确认项。

### 一次行距校准的实测结果

两行同为 11 pt 的 Liberation Serif。Word 指定固定 18 pt 行距，导出的参考 PDF 测得 `top_delta = 18.00 pt`。在同文字的 Typst 样段中，将 `paragraph.leading` 设为 7 pt，得到 14.20 pt。按差值试调到 `7 + (18.00 − 14.20) = 10.80 pt`，重新编译后测得 18.00 pt。这个 10.80 pt 只适用于该次字体与字号组合。

向用户报告时，给出能复查的记录，例如“正文第 1 节、第 1 段；Word 继承自 CourseBase，固定 18 pt；参考 PDF 18.00 pt；派生报告 18.00 pt”。同时保留书面规范中明确的数值。若样张与文字要求冲突，列出两项证据并标注采用依据。
