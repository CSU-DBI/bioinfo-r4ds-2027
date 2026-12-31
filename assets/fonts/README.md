# 字体资产（fonts）

网站、HTML 书籍与 Typst PDF 使用同一套字体：**拉丁优先**的 Source 字族负责西文与希腊字母，汉字回退到系统 CJK 字体。许可证全部为 SIL Open Font License 1.1（`licenses/`）。

| 用途 | 拉丁 / 希腊字形 | 中文回退（系统字体） |
|---|---|---|
| 无衬线正文、表格、导航 | Source Sans 3（400–700 可变） | Noto Sans SC → 苹方 → 微软雅黑 → Noto Sans CJK SC |
| 衬线标题、书名、章题 | Source Serif 4（400–700 可变，opsz 20） | Noto Serif SC → 宋体 → Noto Serif CJK SC |
| 代码、元信息、页码 | JetBrains Mono（400–700 可变） | Noto Sans Mono CJK SC → 苹方 → 微软雅黑 → Menlo |

## 为什么这样选

- **拉丁优先，汉字回退**：把西文字族放在字体栈第一位，浏览器与 Typst 先用西文字形排英文、数字和希腊字母（σ、μ、α 在统计讲义里高频出现），遇到汉字再落到第一个含汉字的 CJK 字体。若把 Noto Sans SC 放第一位，英文会跟着用思源黑体的西文字形，权重和宽度都偏大。
- **拉丁与中文同源**：Source Sans 3 / Source Serif 4 与 Noto Sans SC / Noto Serif SC 同属 Adobe「思源（Source / Noto）」骨架，字宽比例、笔画收口一致；混排时不会出现「西文是几何无衬线、汉字是人文黑体」的割裂。
- **字号补偿**：Source Sans 3 的 x-height 为 0.486 em，汉字黑体约 0.53–0.55 em（Hiragino Sans GB 实测 0.545）。`styles/fonts.css` 对 Source Sans 3 加 `size-adjust: 108%`，西文放大 8% 与汉字视觉等高；Source Serif 4（0.475 em）已接近宋体（0.446 em），JetBrains Mono（0.550 em）与中文等宽字体对齐，二者不加补偿。
- **只自托管 Latin/Greek 子集**：整套 CJK 字体有 10–20 MB，放在机房网络上得不偿失；中文交给 macOS（苹方/宋体）、Windows（微软雅黑/宋体）、Linux（Noto CJK）自带字体。拉丁子集经 `unicode-range` 按脚本切分，只有页面出现希腊字母时才下载 Greek 文件，不阻塞首屏。
- **三套角色分开**：正文无衬线、标题衬线、代码等宽，各司其职；全站（网站 + HTML 书 + EPUB + PDF）共用同一组栈，避免同一篇文章在四个出口换了三种字。

## 目录

| 路径 | 内容 | 谁在用 |
|---|---|---|
| `woff2/` | 24 个 WOFF2 子集：18 个拉丁/希腊子集（Source Sans 3 / Source Serif 4 / JetBrains Mono × {latin, latin-ext, greek} × {normal, italic}，约 1.17 MB）+ 6 个数学符号子集（≥ ≤ → ← ≈ √ ∑ ≠、上下标，约 59 KB） | 网站与 HTML 书（`styles/fonts.css` 的 `@font-face`） |
| `ttf/` | 11 个静态 TTF 子集（约 1.1 MB，含 Source Serif 4 BoldItalic），由 `scripts/build_fonts.py` 从 Google Fonts 可变字体实例化并裁到 Latin/Greek/数学符号 | Typst PDF（CI 安装到 `~/.local/share/fonts`；本地由 `make book` 通过 `TYPST_FONT_PATHS` 指向本目录）；`scripts/collect_book.py` 归档 EPUB 时把这 11 个文件内嵌进包 |
| `licenses/` | 三个字族的 OFL 1.1 许可原文 | 随字体资产分发 |

## 来源与重建

18 个基础 WOFF2 来自 Google Fonts CSS API（`https://fonts.googleapis.com/css2?family=Source+Sans+3:ital,wght@0,400..700;1,400..700&family=Source+Serif+4:opsz,wght@20,400..700&family=JetBrains+Mono:ital,wght@0,400..700;1,400..700&display=swap`，2027-01-01 获取），`styles/fonts.css` 的 `unicode-range` 逐块抄自该 CSS，文件名规则为 `<家族键>-<子集>-<normal|italic>.woff2`（`ss3` / `serif4` / `jbmono`）。这 18 个子集不含 `≥ ≤ → ← ≈ √ ∑ ≠` 与上下标，浏览器会退到系统 CJK 字体；6 个 `*-math-*.woff2` 由 `scripts/build_fonts.py` 从同一组可变字体裁出（保留 `wght`/`opsz` 轴），`unicode-range` 与脚本里的 `MATH_UNICODES` 一致。

TTF 与 6 个数学符号 WOFF2 都来自 `google/fonts` 的可变字体（2027-01-01 经 jsDelivr 获取），重建：

```bash
# 需要 fonttools 与 brotli（pip install fonttools brotli）；把六个可变 TTF 放到同一目录（文件名见 scripts/build_fonts.py 顶部说明）
python3 scripts/build_fonts.py --src /path/to/variable-ttf-dir
```

脚本先检查六个源文件是否齐全再动手，任何缺失都会在写文件前报错退出。

**已知缺口**：三个 Source 字族都没有 `ₙ`（U+2099），网页与 PDF 里这个符号退回系统字体；衬线与等宽的数学子集不含 `⁻`（U+207B），它们出现在衬线或等宽语境时由系统字体补位。正文无衬线子集已含 `⁻`。

## 维护约定

- 改字体栈：同时改 `styles/course.scss`（网站/HTML 书的字体令牌）、`book/typst/r4ds-book.typ`（PDF）与 `book/epub.css`（EPUB）三处，保持一致；组件样式只引用令牌，不直接写字体族。
- 新增字重或字族：先确认 OFL/Apache 许可，再更新本表、`licenses/` 与 `scripts/build_fonts.py`。
- CI 渲染 job 的 `Install CJK fonts + bundled Latin fonts (Typst)` 步骤把 `ttf/` 安装到 `~/.local/share/fonts`，并逐个断言三个字族可被 fontconfig 发现、发现文件数不少于 `ttf/` 文件数，缺任何一个都会让渲染 job 直接失败。
