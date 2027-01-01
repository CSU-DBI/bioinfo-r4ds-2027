# 图片与素材出处（assets/figures）

本目录只存放 R 代码无法生成、需要作为静态文件提交的图片（目前 2 张，均为本机软件界面截图）。讲义与课件中的统计图、数据图、示意图由 `lectures/*.qmd` 里的 R 代码块在构建期生成（`#| label: fig-lXX-<name>`，数据来自 `data/` 或 R 包），源数据与许可见 `data/README.md`，不在此重复登记。

## 本地截图

| 文件 | 用于 | 说明 |
|---|---|---|
| `l01-rstudio-panes.png` | S01 概念四 | RStudio 主窗口四面板界面（左上 Source 脚本编辑器、左下 Console、右上 Environment、右下 Files），课程组于 2027-01-01 在 macOS 本机截取，软件版本 RStudio Desktop 2025.09.2+418（Posit Software, PBC；RStudio Desktop 以 AGPL-3.0 发布）。截图中编辑器打开的是演示用示例脚本 `demo-l01.R`（`counts <- c(412, 873, 501, NA, 905, 120)`，与正文示例的向量略有不同，仅用于展示脚本编辑、运行与在 Environment 面板查看对象），未包含学生信息、个人路径或受限数据；界面与标识版权归 Posit Software, PBC，仅作教学说明使用。 |
| `l01-positron-workspace.png` | S01 概念四 | Positron 主窗口界面（左侧 Explorer 与 `demo-l01.R` 脚本、上方编辑器、下方 Console 运行 `mean(counts, na.rm = TRUE)` 得到 `[1] 562.2`、右侧 SESSION 面板 Variables 显示 `counts`、状态栏显示 `Quarto: 1.11.10`），课程组于 2027-01-01 在 macOS 本机以隔离的空白用户配置截取，软件版本 Positron 1.130.0（Posit Software, PBC；Positron 以 Elastic License 2.0 发布，源码基于 VS Code / Code OSS）。截图前已关闭 AI 功能与通知标记；示例数据与 `l01-rstudio-panes.png` 相同，未包含学生信息、个人路径或受限数据；界面与标识版权归 Posit Software, PBC，仅作教学说明使用。 |

## 外部素材

（暂无。使用外部图片前必须核实许可为 CC0 / CC BY / 公有领域，并在此登记：文件、作者、来源 URL、许可、获取日期。规则见 `AGENTS.md` §7 与 `docs/design/content-rebuild.md` §2.9。不得使用版权保留的图片，例如 <https://book.bioinfo.info/> 的图。）

## 已废止的做法

2026-12-31 为 32 讲各生成过 1 张 AI 手绘信息图风格的 SVG 概念图（`lXX-*.svg`），并在 20 份零图 deck 中生成过 PPT 风格的 PNG 位图。负责人 2027-01-01 明确否决全部 AI 风格配图（「生成的 png 全都是 ppt 样式的 ai 生成产物」），要求能用 R 代码生成的自己生成、软件界面用真实截图、概念原理可用开放许可示意图。上述 SVG 与 PNG 已全部删除，相关讲义引用句已改写为文字或 R 生成的图；详见 `docs/design/evaluation-report.md` §11.2 第 4 条。
