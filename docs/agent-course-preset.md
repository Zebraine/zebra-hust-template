# 给 Agent 的课程报告配置集适配指南

接到某门课的格式要求时，默认从 `course-report` 派生一个有独立名称的 preset，供这门课的报告显式选用。公共基线包括 [course-report.typ](../presets/course-report.typ) 及其同名目录下的封面和页眉页脚。只有用户明确要求调整公共模板时才修改基线。

## 从课程要求确定改动

先读取教师提供的规范或样张，以及需要接入的报告入口。把每项要求记成“规范原文或样张页码 → 配置位置 → 如何验收”。例如，“四边页距均为 25 mm”对应 `page.margin`，可在编译后的页面上量取。样张能看出标题居中时，可以据此设置对齐；精确字号、字体等无法确认的值沿用基线，并在交付时注明。遇到影响交付的矛盾要求时，列出原文请用户确认。

拿到 DOCX 时，先提取分节、段落和文字的格式声明，再用相同文本核对参考 PDF 与 Typst PDF 的实际间距。两个工具的命令、单位换算和行距校准实例见 [从 DOCX 样张量取格式](docx-measurement.md)。

| 教师要求 | 派生 preset 中的修改位置 | 核对要点 |
| --- | --- | --- |
| 纸张、页边距、页眉页脚 | `page` 的 `paper`、`margin`、`header`、`footer`、`numbering` | 分别看封面、目录、正文首页。默认页脚从第二页显示 1，目录使用文档页码。 |
| 正文字体、行距、段距、标题留白 | `text`、`paragraph`、`heading-text`、`heading-block` | 用跨行段落测行距，用相邻段落测段距。`paragraph.leading` 表示行间额外空白，不能直接填入教师给的整行高度。 |
| 封面信息项或排列顺序 | `cover` 中的字段及 `cover.fields` | 新的字段名要同时出现在数据和字段列表中。用较长的课程名检查换行。 |
| 目录层级、图题、参考文献、附录 | `outline`、`figure`、`bibliography`、`appendix` | `outline.font_sizes` 的项数须等于 `depth`。按要求核对实际目录条目、图题或引用。 |

## 派生并接入一个 preset

以下以数字逻辑实验为例。假设课程要求四边页距 25 mm、正文 11 pt、首行缩进两字，封面增加实验组号。示例数值只用于演示这门课的要求。

新建 `presets/digital-logic.typ`。Typst 字典的 `+` 按当前层合并，因此修改哪一层，就在那一层合并基线值。封面的 `fields` 是有序数组，追加一项即可保留原有字段顺序。

```typ
#import "course-report.typ": course-report

#let digital-logic = course-report + (
  page: course-report.page + (margin: 25mm,),
  text: course-report.text + (size: 11pt,),
  paragraph: course-report.paragraph + (first-line-indent: (amount: 2em, all: true),),
  cover: course-report.cover + (
    course: [数字逻辑实验],
    group: [实验组号],
    fields: course-report.cover.fields + (("实验组号", "group"),),
  ),
)
```

在目标报告入口导入配置集字典，并将变量 `digital-logic` 传给 `preset`。字符串名称由 [报告入口模块](../modules/report.typ) 的注册表解析，直接传字典即可使用新配置集。姓名、组号、单次实验标题写在这份报告里。下面是可保存为 `examples/digital-logic.typ` 的最小示例；接入已有报告时，只更新导入和已有的 `#show: report.with(...)`，保留正文。

```typ
#import "/modules/report.typ": report
#import "/presets/digital-logic.typ": digital-logic

#show: report.with(
  preset: digital-logic,
  cover: (title: [组合逻辑实验], name: [张三], group: [第 3 组]),
)

= 1. 实验目的

验证组合逻辑电路的真值表。
```

如果教师提供了另一份封面样张，在 `presets/<课程名>/cover.typ` 定义接收封面数据的函数，在派生字典中将 `render-cover` 指向该函数。[默认封面](../presets/course-report/cover.typ) 展示了字段读取和末尾分页的写法。自定义页眉页脚可参考 [默认页眉页脚](../presets/course-report/page.typ)，将生成的内容传给派生配置的 `page.header`、`page.footer`。课程专用的封面素材放在 `assets/images/<课程名>/`，正文插图放在根目录 `images/`。

## 编译与交付

从仓库根目录编译目标报告和默认课程示例。将第一条命令中的示例文件替换为实际报告入口。

```bash
typst compile --root . --font-path assets/fonts examples/digital-logic.typ /tmp/digital-logic.pdf
typst compile --root . --font-path assets/fonts examples/course-report.typ /tmp/course-report.pdf
```

对照课程规范逐项检查目标 PDF。上例应在封面看到“实验组号”和“第 3 组”，在正文核对字号、缩进与页边距。检查改动范围，确认默认 preset 和默认示例仍可独立使用。向用户交付新 preset 的路径、接入方式、已验证的要求及仍需确认的项目。README 仅在用户明确要求时更新。

## 可直接使用的提示词

> 请按我提供的【课程名称、规范文件或样张、目标报告入口】适配报告。从 `course-report` 派生该课程专用的 preset，只覆盖课程明确要求的格式，保留现有报告正文。编译目标报告和默认课程示例，按规范逐项核对，并说明仍需确认的细节。
