#import "@preview/zh-format:0.1.1": *
#import "@preview/pointless-size:0.1.3": zh

#let cover-label(width, label, font: "FandolSong", weight: "regular") = box(width: width, {
  set text(font: font, weight: weight)
  stack(dir: ltr, spacing: 1fr, ..label.clusters())
})

#let cover-page(
  title: "课程实验报告",
  course: "数据结构实验",
  class: "计卓 2401",
  student-id: "U2024xxxxx",
  name: "张三",
  teacher: "李四",
  report-date: "2024年1月1日",
  college: "计算机科学与技术学院",
  title-font: "FandolSong",
  font: "FandolSong",
) = {
  v(1em)

  align(center, image("../images/HUSTGreen.svg", width: 20em))

  v(-1em)

  align(center, text(font: title-font, size: zh(0.5), weight: "bold", tracking: 0.5em)[#title])

  v(3em)

  set text(size: zh(3))

  let format-key = cover-label.with(font: font, weight: "bold")
  let format-value(width, s) = text(font: font, weight: "bold")[#u(width: width)[#s]]

  let key = format-key.with(5em)
  let value = format-value.with(10em)

  align(center, text(size: zh(2))[#key("课程名称： ")#value(course)])

  v(8em)

  let key-width = 4em
  let key = format-key.with(key-width)
  let value = format-value.with(12em)

  align(center, grid(
    columns: (key-width, auto),
    column-gutter: 0.5em,
    row-gutter: 2em,
    key("专业班级"), value(class),
    key("学号"), value(student-id),
    key("姓名"), value(name),
    key("指导教师"), value(teacher),
    key("报告日期"), value(report-date),
  ))

  v(3em)

  align(center, text(college, font: font, size: zh(3), weight: "bold"))

  pagebreak()
}
