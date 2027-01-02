-- book/strip-web-furniture.lua — 讲义在书中是连续章节：剥离网页导航家具，
-- 把链接改写成书内可用的形态（HTML 指向 .html 章页，Typst 指向 #ch-<stem> 内部锚点，
-- 书外站点页指向课程网站绝对 URL），指向书外附件（PPTX、数据、Markdown）的链接降级为纯文本。
--
-- 注意：Quarto book 的 Typst 管线把全书合成一个文档后只调用一次用户滤镜
-- （quarto.doc.input_file 恒为 book/index.qmd），因此章节锚点按「章标题 → 排课表
-- 文件名」的映射在合并文档里的每个一级标题前注入。

local SITE = "https://csu-dbi.github.io/bioinfo-r4ds-2027/"

local function is_typst()
  return quarto.doc.is_format("typst")
end

local function is_epub()
  return quarto.doc.is_format("epub")
end

-- 读 _data/schedule.yml 得到 讲次 → 讲义文件名 stem 的映射（渲染时 cwd 为 book/）
local function load_session_stems()
  local stems = {}
  local fh = io.open("../_data/schedule.yml", "r")
  if not fh then return stems end
  local text = fh:read("*a")
  fh:close()
  local pos = 1
  while true do
    local _, e = text:find("  %- session: ", pos)
    if not e then break end
    local nxt = text:find("\n  %- session: ", e + 1) or (#text + 1)
    local seg = text:sub(e + 1, nxt - 1)
    local n = seg:match("^(%d+)")
    local slug = seg:match("slug:%s*([%w%-]+)")
    if n and slug then
      n = tonumber(n)
      stems[n] = string.format("lecture-%02d-%s", n, slug)
    end
    pos = nxt
  end
  return stems
end

-- 统一成仓库根目录下的相对路径（讲义写在 lectures/ 下：同目录写 lecture-XX-*.qmd）
local function repo_path(target)
  local t = target:gsub("^%./", "")
  local up = 0
  while t:match("^%.%./") do
    t = t:sub(4)
    up = up + 1
  end
  if up == 0 and not t:match("/") then
    return "lectures/" .. t
  end
  return t
end

-- 返回书内章节的 stem（与 chapters/ 或书籍根目录的文件名一致）；不在书内返回 nil
local function book_stem(path)
  local stem = path:match("^lectures/(lecture%-%d%d%-[%w%-]+)%.qmd$")
  if stem then return stem end
  if path == "assessment.qmd" then return "assessment" end
  if path == "glossary.qmd" then return "glossary" end
  return nil
end

local function current_dir()
  local input = quarto.doc.input_file or ""
  local proj = quarto.project.directory or "."
  local prefix = "^" .. proj:gsub("([^%w])", "%%%1") .. "/"
  input = input:match(prefix .. "(.*)$") or input
  return input:match("^(.*)/[^/]+$") or ""
end

local function rewrite_link(el)
  local target = el.target
  if target:match("^https?://") or target:match("^mailto:") or target:match("^#") then
    return el
  end
  -- 拆出锚点
  local base, anchor = target:match("^(.-)(#.+)$")
  if not base then
    base, anchor = target, ""
  end
  if base:match("%.qmd$") then
    local path = repo_path(base)
    local stem = book_stem(path)
    if stem then
      if is_typst() then
        el.target = "#ch-" .. stem
        return el
      elseif is_epub() then
        el.target = "@@CH@@" .. stem
        return el
      else
        local dir = current_dir()
        if path:match("^lectures/") then
          local base = dir == "chapters" and "" or "chapters/"
          el.target = base .. stem .. ".html" .. anchor
        else
          local prefix = dir == "chapters" and "../" or ""
          el.target = prefix .. stem .. ".html" .. anchor
        end
        return el
      end
    end
    el.target = SITE .. path:gsub("%.qmd$", ".html") .. anchor
    return el
  end
  -- 书外附件：PPTX、数据表、Markdown、脚本等 → 纯文本
  if target:match("%.pptx$") or target:match("%.csv$") or target:match("%.zip$")
     or target:match("%.md$") or target:match("%.R$") or target:match("%.rds$") then
    return pandoc.Span(el.content)
  end
  return el
end

local function typst_escape(s)
  return (s:gsub("([\\%[%]%$#%*_@<>])", "\\%1"))
end

function Div(el)
  for _, c in ipairs(el.classes) do
    -- session-meta（上一讲/下一讲/PPTX 下载条）是网页导航，书中移除
    if c == "session-meta" then return {} end
    -- 概念五步锚标：书中用琥珀细线标出
    if c == "concept-anchor" and is_typst() then
      local txt = typst_escape(pandoc.utils.stringify(el.content))
      return pandoc.RawBlock("typst",
        '#block(stroke: (left: 1.5pt + rgb("#b7791f")), inset: (left: 8pt, y: 1pt), above: 2pt, below: 10pt, text(size: 8.5pt, fill: luma(110))['
        .. txt .. "])")
    end
  end
  return el
end

function Link(el)
  return rewrite_link(el)
end

-- 统计单元格的显示宽度（单位：半个汉字宽；CJK 字符按 2 计，ASCII 按 1.15 计——拉丁字母平均比半角宽）
local function display_width(s)
  if s == nil then return 0 end
  local ok, w = pcall(function()
    local n = 0
    for _, cp in utf8.codes(s) do
      n = n + ((cp >= 0x2E80) and 2 or 1.15)
    end
    return n
  end)
  return ok and w or #s
end

-- Typst 表格列宽统一按内容重算：短 pipe 表（整行 < 72 字符）pandoc 不给列宽，
-- 长 pipe 表 pandoc 按分隔行虚线的个数定宽（`|---|:---:|---|` 会让「时长」列占 45%），
-- 两者都不可靠。只对 Typst 输出：先量各列自然宽度，再按版心做「水填充」——
-- 自然宽度放得下的列按自然宽度给（短列不被挤到折行），其余列按比例分剩余宽度。
local function fix_typst_table_widths(tbl)
  local ncol = #tbl.colspecs
  local natural = {}
  for i = 1, ncol do natural[i] = 4 end
  local function scan_rows(rows)
    if not rows then return end
    for _, row in ipairs(rows) do
      for i, cell in ipairs(row.cells) do
        if i <= ncol then
          local w = display_width(pandoc.utils.stringify(cell.contents))
          if w > natural[i] then natural[i] = math.min(w, 56) end
        end
      end
    end
  end
  scan_rows(tbl.head and tbl.head.rows)
  for _, body in ipairs(tbl.bodies or {}) do
    scan_rows(body.head)
    scan_rows(body.body)
  end
  scan_rows(tbl.foot and tbl.foot.rows)
  -- 自然宽度换算为 pt：半个汉字宽 5.25pt（正文 10.5pt），每列内边距共 10pt；版心 164mm = 465pt
  local budget = 465
  for i = 1, ncol do natural[i] = natural[i] * 5.25 + 15 end -- 内边距 10pt + 5pt 余量（字形宽度估算略偏小）
  local widths, remaining, todo = {}, budget, {}
  for i = 1, ncol do todo[i] = i end
  while #todo > 0 do
    local fixed_any = true
    while fixed_any and #todo > 0 do
      fixed_any = false
      local share = remaining / #todo
      for k = #todo, 1, -1 do
        local i = todo[k]
        if natural[i] <= share then
          widths[i] = natural[i]
          remaining = remaining - natural[i]
          table.remove(todo, k)
          fixed_any = true
        end
      end
    end
    if #todo == 0 then break end
    local sum = 0
    for _, i in ipairs(todo) do sum = sum + natural[i] end
    for _, i in ipairs(todo) do widths[i] = remaining * natural[i] / sum end
    remaining, todo = 0, {}
  end
  if remaining > 0 then -- 所有列都放得下自然宽度：余量按比例摊给各列
    local sum = 0
    for i = 1, ncol do sum = sum + widths[i] end
    for i = 1, ncol do widths[i] = widths[i] + remaining * widths[i] / sum end
  end
  for i = 1, ncol do
    tbl.colspecs[i] = { tbl.colspecs[i][1], widths[i] / budget }
  end
  return tbl
end

local BOOK_LABELS = {
  ["术语表"] = "glossary",
  ["考核总览"] = "assessment",
  ["前言"] = "index",
}

function Pandoc(doc)
  if not (is_typst() or is_epub()) then return doc end
  local stems = load_session_stems()
  local out = {}
  local id_by_stem = {}
  for _, block in ipairs(doc.blocks) do
    if block.t == "Header" and block.level == 1 then
      local txt = pandoc.utils.stringify(block.content)
      local n = txt:match("^第 (%d%d) 讲")
      local lab = n and stems[tonumber(n)] or BOOK_LABELS[txt]
      if lab then
        if is_typst() then
          table.insert(out, pandoc.RawBlock("typst", "#metadata(none) <ch-" .. lab .. ">"))
        else
          id_by_stem[lab] = block.identifier
        end
      end
    end
    table.insert(out, block)
  end
  doc.blocks = out
  if is_typst() then
    doc = doc:walk({ Table = fix_typst_table_widths })
  end
  if is_epub() then
    doc = doc:walk({
      Link = function(el)
        local stem = el.target:match("^@@CH@@(.+)$")
        if not stem then return nil end
        local id = id_by_stem[stem]
        if id and id ~= "" then
          el.target = "#" .. id
          return el
        end
        return pandoc.Span(el.content)
      end,
    })
  end
  return doc
end
