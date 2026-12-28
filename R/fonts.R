# 图内中文字体注册（showtext；构建期无网络，仅读取系统字体文件）
# 用法：每个含中文图形的讲义在首个代码块 source("R/fonts.R")
register_course_cjk_font <- function() {
  if (!requireNamespace("showtext", quietly = TRUE) ||
      !requireNamespace("sysfonts", quietly = TRUE)) {
    warning("showtext/sysfonts 未安装：图形中文可能回退默认字体")
    return(invisible(NULL))
  }
  candidates <- c(
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",      # Linux/CI
    "/System/Library/Fonts/Hiragino Sans GB.ttc",                  # macOS
    "~/Library/Fonts/NotoSansSC-Regular.otf",                      # macOS 用户字体
    "C:/Windows/Fonts/msyh.ttc",                                   # Windows 微软雅黑
    "C:/Windows/Fonts/msyh.ttf"
  )
  found <- candidates[file.exists(candidates)]
  if (length(found) == 0) {
    warning("未找到系统中文字体文件；请安装 Noto Sans CJK 或微软雅黑")
    return(invisible(NULL))
  }
  sysfonts::font_add("course-cjk", regular = path.expand(found[1]))
  showtext::showtext_auto()
  showtext::showtext_opts(dpi = 200)  # 与 fig-dpi 对齐
}
register_course_cjk_font()
