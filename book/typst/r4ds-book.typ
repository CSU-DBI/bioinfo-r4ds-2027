// r4ds-book.typ — 《R语言数据分析》Typst 书籍版式
// 设计语言沿用课程网站的「学术期刊」体系：墨色 / 纸色 / 中南红 / 琥珀 / 青绿，
// 细线、衬线标题、等宽元信息。A4，单栏，中文首行缩进两字，章首页留白。

#let ink = rgb("#1e1e1c")
#let paper = rgb("#faf8f4")
#let crimson = rgb("#8a1c2b")
#let amber = rgb("#b7791f")
#let teal = rgb("#1f6f6b")
#let muted = luma(105)
#let hair = luma(185)

// 拉丁优先：Source 字族（assets/fonts/ttf，CI 与本地渲染前安装）负责拉丁与希腊字母；
// 汉字与全角标点回退到 Noto CJK（Linux CI）→ 苹方 / 宋体（macOS）。
#let font-sans = ("Source Sans 3", "Noto Sans SC", "Noto Sans CJK SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei")
#let font-serif = ("Source Serif 4", "Noto Serif SC", "Noto Serif CJK SC", "Songti SC", "Source Han Serif SC")
#let font-mono = ("JetBrains Mono", "Noto Sans Mono CJK SC", "Noto Sans CJK SC", "PingFang SC", "Microsoft YaHei", "Menlo", "DejaVu Sans Mono")

// —— 文档级状态：目录、书眉、页码偏移 ——
#let r4ds-part-recs = state("r4ds-part-recs", ())
#let r4ds-chapter-recs = state("r4ds-chapter-recs", ())
#let r4ds-current-chapter = state("r4ds-current-chapter", "")
#let r4ds-body-offset = state("r4ds-body-offset", none)
#let r4ds-front = state("r4ds-front", false)

// —— 模块分隔页 ——
// 每个分卷页带一句模块导语与讲次范围，避免整页只有标题而显得空白。
#let part-intros = (
  ("模块 M1", "从打开 RStudio 到交付第一份可重复报告：R 语言基础、数据结构、Quarto 与 tidyverse 全套工作流。", "第 01–04 讲"),
  ("模块 M2", "统计推断的主干：EDA、概率分布、估计与检验、多重检验与功效——用模拟建立直觉，用真实数据落地。", "第 05–11 讲"),
  ("模块 M3", "以线性模型为核心：从矩阵代数与设计矩阵，到回归、诊断、距离、PCA 与聚类。", "第 12–18 讲"),
  ("模块 M4", "Bioconductor 数据结构与高通量统计：实验设计与批次、经验贝叶斯、差异表达、区间注释、富集与生存分析。", "第 19–28 讲"),
  ("模块 M5", "机器学习验证与组学实战、单细胞转录组与空间转录组：从模型可信度到细胞图谱与空间微环境整合。", "第 29–32 讲"),
  ("附录", "术语表与考核说明：全课程术语的中英对照与主讲授讲次，以及课堂表现、平时作业、大作业与期末考试的计分规则。", "附录 A–B"),
)
#let part(title) = {
  page(header: none, footer: none, numbering: none)[
    #set par(justify: false, first-line-indent: 0em)
    #context {
      let pg = here().page()
      r4ds-part-recs.update(r => r + (((title: title, page: pg)),))
    }
    #v(56mm)
    #line(length: 30mm, stroke: 2.5pt + crimson)
    #v(6mm)
    #text(size: 24pt, weight: "bold", font: font-serif, fill: ink, title)
    #context {
      let key = if type(title) == str { title } else { repr(title) }
      let hit = part-intros.find(e => key.contains(e.at(0)))
      if hit != none {
        v(9mm)
        block(width: 116mm, text(size: 11pt, font: font-sans, fill: ink, hit.at(1)))
        v(5mm)
        text(size: 9.5pt, font: font-mono, fill: muted, tracking: 0.06em, hit.at(2))
      }
    }
  ]
}

// —— 占位：orange-book 的 Lua 滤镜可能发出的接口 ——
#let appendices(title, doc, hide-parent: false) = {
  heading(level: 1, title)
  doc
}
#let chapter(title, image: none, l: none) = heading(level: 1, title)

// —— 封面 ——
#let r4ds-cover(title, subtitle, author) = page(
  margin: 0pt, header: none, footer: none, numbering: none,
)[
  #set text(font: font-sans, fill: ink, size: 11pt)
  #set par(justify: false, first-line-indent: 0em)
  #place(top + left, rect(width: 100%, height: 100%, fill: paper))
  #place(top + left, rect(width: 7mm, height: 100%, fill: ink))
  #place(top + right, rect(width: 2.2mm, height: 100%, fill: crimson))
  #place(top + center, dy: 27mm, image("../assets/img/csu_logo.png", width: 46mm))
  #place(top + center, dy: 50mm,
    text(size: 10pt, fill: muted, tracking: 0.08em)[中南大学 · 生物医学信息系])
  #place(top + center, dy: 96mm, align(center, {
    line(length: 30mm, stroke: 2pt + crimson)
    v(7mm)
    text(size: 34pt, weight: "bold", font: font-serif, fill: ink, title)
    v(6mm)
    text(size: 14pt, fill: luma(70), font: font-sans, subtitle)
  }))
  #place(bottom + center, dy: -42mm, align(center, {
    line(length: 58mm, stroke: 0.5pt + hair)
    v(6mm)
    text(size: 13pt, weight: "medium", font: font-serif, author)
    v(3.5mm)
    text(size: 9pt, font: font-mono, fill: muted)[课程编号 280520Z10 · 2027 年春季学期 · 电子版]
  }))
]

// —— 目录（模块 + 各讲；页码为正文页码）——
#let r4ds-toc() = context {
  let off = r4ds-body-offset.final()
  let parts = r4ds-part-recs.final()
  let chapters = r4ds-chapter-recs.final()
  let items = ()
  for p in parts { items.push((kind: "part", title: p.title, page: p.page)) }
  for c in chapters { items.push((kind: "chapter", title: c.title, page: c.page)) }
  let items = items.sorted(key: x => x.page)
  set par(justify: false, first-line-indent: 0em, leading: 0.6em)
  align(center, text(size: 21pt, weight: "bold", font: font-serif, fill: ink, tracking: 0.3em)[目录])
  v(3mm)
  line(length: 100%, stroke: 0.5pt + hair)
  v(4mm)
  for it in items {
    if it.kind == "part" {
      v(7mm)
      text(size: 12pt, weight: "bold", font: font-serif, fill: crimson, it.title)
      v(2.5mm)
    } else {
      grid(
        columns: (auto, 1fr, auto),
        column-gutter: 0.5em,
        align: (left + bottom, left + bottom, right + bottom),
        text(size: 10pt, fill: ink, it.title),
        box(width: 100%, repeat(gap: 0.32em, text(fill: luma(170), "."))),
        text(size: 9pt, font: font-mono, fill: muted, str(it.page - off)),
      )
      v(1.8mm)
    }
  }
}

// —— 正文主函数 ——
#let r4ds-book(title: "", subtitle: "", author: "", doc) = {
  set document(title: title, author: author)
  set text(font: font-sans, size: 10.5pt, lang: "zh", region: "cn", fill: ink)
  set par(
    justify: true,
    leading: 0.72em,
    spacing: 1.02em,
    first-line-indent: (amount: 2em, all: true),
  )

  set list(marker: ([•], [–], [◦]), indent: 1.2em, body-indent: 0.45em)
  set enum(indent: 1.2em, body-indent: 0.45em)
  show list: set par(first-line-indent: 0em)
  show enum: set par(first-line-indent: 0em)
  show figure.caption: set par(first-line-indent: 0em)
  show table.cell: set par(first-line-indent: 0em, justify: false) // 表格单元不两端对齐，避免窄列被拉成「加 权 与」
  show footnote.entry: set par(first-line-indent: 0em)

  // —— 标题层级 ——
  // numbering 必须非 none：Quarto 的 typst 书籍扩展用 counter(heading) 作为公式/图的章号，
  // 而 typst 只对设置了编号的标题递增该计数器。空字符串编号既让计数器继续递增、让图/表/公式
  // 带章号（与 HTML 版「图 7.1」一致），又不把编号写进 PDF 书签；标题正文仍由下面的 show 规则排印。
  set heading(numbering: n => { "" })

  show heading.where(level: 1): it => {
    let body = it.body
    pagebreak(weak: true)
    context {
      let pg = here().page()
      if r4ds-body-offset.get() == none {
        r4ds-body-offset.update(pg - 1)
        counter(page).update(1)
      }
      r4ds-chapter-recs.update(r => r + (((title: body, page: pg)),))
    }
    r4ds-current-chapter.update(body)
    v(6mm, weak: true)
    block(width: 100%, below: 7mm, {
      place(top + left, rect(width: 26mm, height: 2.6pt, fill: crimson))
      v(6mm)
      text(size: 21pt, weight: "bold", font: font-serif, fill: ink, body)
      v(5mm)
      line(length: 100%, stroke: 0.5pt + hair)
    })
  }

  show heading.where(level: 2): it => block(
    above: 17pt,
    below: 9pt,
    sticky: true,
    stroke: (left: 2.5pt + crimson),
    inset: (left: 9pt, y: 2pt),
    text(size: 15pt, weight: "bold", font: font-serif, fill: ink, it.body),
  )
  show heading.where(level: 3): it => block(
    above: 13pt,
    below: 6pt,
    sticky: true,
    text(size: 11.5pt, weight: "bold", font: font-sans, fill: ink, it.body),
  )
  show heading.where(level: 4): it => block(
    above: 11pt,
    below: 5pt,
    text(size: 10.5pt, weight: "bold", font: font-sans, fill: ink, it.body),
  )
  show heading.where(level: 5): it => block(
    above: 9pt,
    below: 4pt,
    text(size: 10pt, weight: "bold", font: font-sans, fill: luma(70), it.body),
  )

  // —— 行内代码与代码块 ——
  show raw: set text(font: font-mono, size: 9pt)
  show raw.where(block: true): it => block(
    width: 100%,
    fill: rgb("#f6f5f1"),
    stroke: (left: 2pt + teal),
    inset: (x: 10pt, y: 8pt),
    radius: 0pt,
    {
      set par(justify: false, leading: 0.56em, spacing: 0.5em, first-line-indent: 0em)
      it
    },
  )

  // —— 表格：三线表 ——
  set table(inset: (x: 5pt, y: 5pt), stroke: none)
  show table.hline: set line(stroke: 0.5pt + luma(140))
  show table.header: set text(weight: "bold")
  show table: it => {
    // 讲义里的表都是小表，整表不跨页；超过 20 行的长表允许分页，避免非断行块溢出页面压住页脚
    let cells = it.children.map(c => if c.func() == table.header { c.children.len() } else { 1 }).sum()
    let ncol = if type(it.columns) == array { it.columns.len() } else { 0 }
    let nrow = if ncol > 0 { calc.ceil(cells / ncol) } else { 0 }
    block(
      width: 100%,
      breakable: nrow > 20,
      stroke: (top: 0.9pt + ink, bottom: 0.9pt + ink),
      inset: (y: 2pt),
      it,
    )
  }

  // —— 图与表：无图注时不显示空图注；编号带章号（与 HTML 版「图 7.1」「表 7.1」一致）——
  show figure: set block(above: 12pt, below: 12pt)
  show figure.where(kind: "quarto-float-fig"): set figure(
    numbering: n => numbering("1.1", counter(heading).get().first(), n),
  )
  show figure.where(kind: "quarto-float-tbl"): set figure(
    numbering: n => numbering("1.1", counter(heading).get().first(), n),
  )
  // 表格的 figure 外层默认不可断页；这里放开，是否跨页由上面 show table 的行数规则决定
  // （小表仍整表同页；附录术语表这类超过一页的长表才能分页续排，不会溢出压住页脚）。
  // 题注设为 sticky，避免小表换页时题注孤零零留在上一页底部。
  show figure.where(kind: "quarto-float-tbl"): it => {
    set block(breakable: true)
    show figure.caption: c => block(sticky: true, c)
    it
  }

  // —— 页面：A4，页眉细线 + 书眉，页脚居中页码 ——
  set page(
    paper: "a4",
    margin: (left: 25mm, right: 21mm, top: 24mm, bottom: 22mm),
     header: context {
      let abs = here().page()
      if r4ds-front.at(here()) {
        none
      } else {
        let starts = query(heading.where(level: 1)).any(h => h.location().page() == abs)
        let is-part = r4ds-part-recs.final().any(p => p.page == abs)
        if starts or is-part {
          none
        } else {
          set text(size: 8pt, font: font-sans, fill: muted)
          set par(first-line-indent: 0em, justify: false)
          let ch = r4ds-current-chapter.at(here())
          let pn = counter(page).get().first()   // 按正文页码（而非物理页）判奇偶
          grid(
            columns: (1fr, 1fr),
            if calc.even(pn) { [#title] } else { [] },
            if calc.odd(pn) { align(right, ch) } else { [] },
          )
          v(-3pt)
          line(length: 100%, stroke: 0.4pt + luma(195))
        }
      }
    },
    footer: context {
      let abs = here().page()
      if not r4ds-front.at(here()) {
        let is-part = r4ds-part-recs.final().any(p => p.page == abs)
        if not is-part {
          set text(size: 8.5pt, font: font-mono, fill: muted)
          counter(page).display()
        }
      }
    },
  )

  // —— 封面与目录（前置部分：罗马页码）——
  r4ds-cover(title, subtitle, author)
  r4ds-front.update(true)
  set page(numbering: "i")
  r4ds-toc()
  pagebreak(weak: true)
  r4ds-front.update(false)
  set page(numbering: "1")

  doc
}
