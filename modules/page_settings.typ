#import "../presets/course-report.typ": course-report, header-title
#import "../presets/course-report/page.typ": course-header, course-footer

#let page-setup(
  paper: course-report.page.paper, margin: course-report.page.margin,
  header-font: "FandolKai", footer-font: "FandolSong", body,
) = {
  set page(
    paper: paper, margin: margin, numbering: course-report.page.numbering,
    header: course-header(header-title, font: header-font),
    footer: course-footer(font: footer-font),
  )
  body
}
