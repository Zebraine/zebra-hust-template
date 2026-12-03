#import "../presets/course-report/cover.typ": cover-label, course-cover
#import "../presets/course-report.typ": course-report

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
  course-cover(
    course-report.cover + (title: title, course: course, class: class, student-id: student-id,
     name: name, teacher: teacher, report-date: report-date, college: college),
    title-font: title-font, font: font,
  )
}
