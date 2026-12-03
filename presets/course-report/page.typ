#import "@preview/pointless-size:0.1.3": zh

#let colorful-title(title) = {
  let letters = box(width: 22em, {
    set text(weight: "bold")
    stack(dir: ltr, spacing: 1fr, ..title.clusters())
  })
  align(center, text(size: zh(3), fill: rgb("#e80808"), letters))

  let rule = line(length: 100%, stroke: rgb(24, 116, 205))
  v(-0.5em)
  rule
  v(-1em)
  rule
}

#let course-header(title, font: "FandolKai", first-page: 2) = context {
  if counter(page).get().first() >= first-page {
    text(font: font, colorful-title(title))
  }
}

// 从 first-page 开始显示页码，格式取自配置集的 page.numbering。
#let course-footer(font: "FandolSong", first-page: 2) = context {
  let page-num = counter(page).get().first()
  if page-num >= first-page and page.numbering != none {
    let rule = line(length: 95%, stroke: gray)
    grid(
      columns: (1fr, auto, 1fr), align: (left, center, right),
      rule,
      text(font: font, size: zh(4), baseline: -0.3em, numbering(page.numbering, page-num - first-page + 1)),
      rule,
    )
  }
}
