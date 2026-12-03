#import "figure_setup.typ": figure_setup, img
#import "code_setup.typ": code_setup
#import "outline.typ": outline_with_sizes
#import "references.typ": references-page
#import "appendix.typ": appendix-page
#import "../presets/course-report.typ": course-report, font_config

#let presets = (
  "course-report": course-report,
)

// 保留旧模板使用的名称。课程版式在配置集中维护。
#import "cover.typ": cover-page
#import "page_settings.typ": page-setup
#let page_config = (
  paper: course-report.page.paper, margin: course-report.page.margin,
  header-font: font_config.kai, footer-font: font_config.cover,
)
#let bibliography_config = course-report.bibliography
#let appendix_style = course-report.appendix

#let content_style = state("report-content-style", (
  bibliography: course-report.bibliography,
  appendix: course-report.appendix,
))

#let references(source: none, title: [参考文献], full: false, style: auto) = context {
  assert(source != none, message: "请在主文件中使用 references(source: path(\"references.bib\"))")
  let settings = content_style.get().bibliography
  if style != auto { settings += (style: style) }
  references-page(..(settings + (source: source, title: title, full: full)))
}

#let appendix(title: none, body) = context {
  appendix-page(title: title, ..content_style.get().appendix, body)
}

#let report(preset: "course-report", cover: (:), outline: (:), body) = {
  let layout = if type(preset) == str {
    assert(preset in presets, message: "未知配置集：" + preset)
    presets.at(preset)
  } else {
    preset
  }

  set page(..layout.page)
  show: figure_setup.with(..layout.figure)
  show: code_setup

  set text(..layout.text)
  (layout.render-cover)(layout.cover + cover)
  outline_with_sizes(..(layout.outline + outline))

  set par(..layout.paragraph)
  show heading: set text(..layout.heading-text)
  show heading: set block(..layout.heading-block)
  content_style.update((bibliography: layout.bibliography, appendix: layout.appendix))
  body
}
