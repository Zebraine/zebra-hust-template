#import "@preview/pointless-size:0.1.3": zh
#import "course-report/cover.typ": course-cover
#import "course-report/page.typ": course-header, course-footer

#let font_config = (
  latin: ("Times New Roman", "Libertinus Serif", "TeX Gyre Termes"),
  song: ("SimSun", "Noto Serif CJK SC", "FandolSong"),
  hei: ("SimHei", "Noto Sans CJK SC", "FandolHei"),
  kai: ("KaiTi", "FandolKai", "Noto Serif CJK SC"),
  cover: ("STZhongsong", "Noto Serif CJK SC", "FandolSong"),
)
#let body-font = (..font_config.latin, ..font_config.song)
#let heading-font = (..font_config.latin, ..font_config.hei)
#let header-title = "华中科技大学课程实验报告"

#let course-report = (
  // page、text、paragraph 分别接受 Typst 的 page、text、par 参数。
  page: (
    paper: "a4",
    margin: (top: 9.5em),
    numbering: "1",
    header: course-header(header-title, font: font_config.kai),
    footer: course-footer(font: font_config.cover),
  ),
  text: (font: body-font, size: 12pt, lang: "zh"),
  paragraph: (leading: 0.65em, spacing: 1.2em, first-line-indent: 0pt),
  heading-text: (font: heading-font,),
  heading-block: (below: 0.9em,),

  // 封面数据可在 main.typ 覆盖。fields 中每一项依次给出标签和取值的字段名。
  cover: (
    title: [文档标题],
    course: [课程名称],
    class: [班级名称],
    student-id: [学号],
    name: [作者姓名],
    teacher: [指导老师],
    report-date: [报告完成日期],
    college: [学院名称],
    fields: (
      ("专业班级", "class"),
      ("学号", "student-id"),
      ("姓名", "name"),
      ("指导教师", "teacher"),
      ("报告日期", "report-date"),
    ),
  ),
  render-cover: course-cover.with(font: font_config.cover, title-font: font_config.cover, base-size: 12pt),

  outline: (
    depth: 3, font_sizes: (12pt, 12pt, 12pt),
    font: body-font, title-font: heading-font, title-size: zh(2),
    entry-gap: 0.4em, title-gap: -1em,
  ),
  figure: (font: heading-font, caption-gap: 0.5em, below: 1em),
  bibliography: (
    style: "gb-7714-2015-numeric",
    font: body-font, size: zh(-4), title-font: heading-font, title-size: zh(2),
    title-gap: 2em, leading: 1em,
  ),
  appendix: (font: heading-font, size: 18pt, title-gap: 1em),
)
