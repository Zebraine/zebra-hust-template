#import "@preview/zh-format:0.1.1": *
#import "@preview/pointless-size:0.1.3": zh

#let cover-label(width, label, font: "FandolSong", weight: "regular") = box(width: width, {
  set text(font: font, weight: weight)
  stack(dir: ltr, spacing: 1fr, ..label.clusters())
})

#let course-cover(info, font: "FandolSong", title-font: "FandolSong", base-size: 1em) = {
  // 封面尺寸以此字号为基准，可独立于正文调整。
  set text(size: base-size)
  v(1em)

  align(center, image("../../assets/images/course-report/HUSTGreen.svg", width: 20em))

  v(-1em)

  align(center, text(font: title-font, size: zh(0.5), weight: "bold", tracking: 0.5em)[#info.title])

  v(3em)

  set text(size: zh(3))

  let format-key = cover-label.with(font: font, weight: "bold")
  let format-value(width, s) = text(font: font, weight: "bold")[#u(width: width)[#s]]

  let key = format-key.with(5em)
  let value = format-value.with(10em)

  align(center, text(size: zh(2))[#key("课程名称： ")#value(info.course)])

  v(8em)

  let key-width = 4em
  let key = format-key.with(key-width)
  let value = format-value.with(12em)

  align(center, grid(
    columns: (key-width, auto),
    column-gutter: 0.5em,
    row-gutter: 2em,
    ..info.fields.map(((label, field)) => (key(label), value(info.at(field)))).flatten(),
  ))

  v(3em)

  align(center, text(info.college, font: font, size: zh(3), weight: "bold"))

  pagebreak()
}
