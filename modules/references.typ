#import "@preview/pointless-size:0.1.3": zh

#let references-page(
  source: "/references.bib",
  title: [参考文献],
  full: false,
  style: "gb-7714-2015-numeric",
  font: ("TeX Gyre Termes", "FandolSong"),
  title-font: ("TeX Gyre Termes", "FandolHei"),
  outlined: false,
  title-size: zh(2),
  size: zh(-4),
  title-gap: 2em,
  leading: 1em,
) = {
  pagebreak()

  if outlined {
    show heading: set align(center)
    show heading: set text(font: title-font, size: title-size, weight: "bold")
    heading(level: 1, numbering: none, title)
  } else {
    align(center, text(font: title-font, size: title-size, weight: "bold", title))
  }

  v(title-gap)

  set text(font: font, size: size, lang: "zh")
  set par(leading: leading, first-line-indent: 0em)

  bibliography(source, title: none, full: full, style: style)
}
