#import "@preview/fontawesome:0.5.0": *
#import "typst/r4ds-book.typ": r4ds-book, part, chapter, appendices

// 语法高亮代码块（pandoc 生成的 Skylighting 输出）：左侧青绿条 + 淡底，直角，等宽紧凑
#let Skylighting(fill: none, number: false, start: 1, sourcelines) = {
  let blocks = []
  let lnum = start - 1
  for ln in sourcelines {
    if number {
      lnum += 1
      blocks = blocks + box(width: 24pt, text(fill: luma(160), size: 7.5pt, lnum))
    }
    blocks = blocks + ln + linebreak()
  }
  block(
    width: 100%,
    fill: rgb("#f6f5f1"),
    stroke: (left: 2pt + rgb("#1f6f6b")),
    inset: (x: 10pt, y: 8pt),
    radius: 0pt,
    breakable: true,
    {
      set par(justify: false, leading: 0.56em, spacing: 0.5em, first-line-indent: 0em)
      blocks
    },
  )
}

#show: r4ds-book.with(
  title: [$title$],
  subtitle: [$subtitle$],
$if(by-author)$
  author: "$for(by-author)$$it.name.literal$$sep$, $endfor$",
$else$
  author: "",
$endif$
)
