-- scripts/sec-refs.lua — 把讲义正文里的 `@sec-lXX` 解析成指向对应讲次的链接。
--
-- 为什么需要这个滤镜：Quarto 自带的 `@sec-` 跨文档引用只在 book 项目里成立，
-- 网站（website）项目不解析跨页的章标识；而讲义的唯一事实源同时服务网站与书
-- （HTML / Typst PDF / EPUB）。这里在 Pandoc 阶段把 `Cite` 节点换成普通链接：
--
--   网站        → 相对当前页面的 `lectures/lecture-XX-<slug>.html`
--   书 HTML     → 同目录 `lecture-XX-<slug>.html`（根页为 `chapters/…`）
--   书 Typst    → `#ch-<stem>`（锚点由 book/strip-web-furniture.lua 注入）
--   书 EPUB     → `@@CH@@<stem>`（由 strip-web-furniture.lua 映射为章标题 id）
--
-- 显示文字统一为「第 01 讲」，与章标题、排课表编号一致；讲次与文件名的对应关系
-- 从 `_data/schedule.yml` 读取，找不到引用目标时直接报错，避免死链悄悄上线。

local function load_slugs(proj)
  local paths = { proj .. "/_data/schedule.yml", proj .. "/../_data/schedule.yml" }
  local text
  for _, p in ipairs(paths) do
    local fh = io.open(p, "r")
    if fh then
      text = fh:read("*a")
      fh:close()
      break
    end
  end
  local slugs = {}
  if not text then return slugs end
  local pos = 1
  while true do
    local _, e = text:find("  %- session: ", pos)
    if not e then break end
    local nxt = text:find("\n  %- session: ", e + 1) or (#text + 1)
    local seg = text:sub(e + 1, nxt - 1)
    local n = tonumber(seg:match("^(%d+)"))
    local slug = seg:match("slug:%s*([%w%-]+)")
    if n and slug then
      slugs[n] = string.format("lecture-%02d-%s", n, slug)
    end
    pos = nxt
  end
  return slugs
end

local function is_book_project(proj)
  local fh = io.open(proj .. "/_quarto.yml", "r")
  if not fh then return false end
  local t = fh:read("*a")
  fh:close()
  return t:match("type:%s*book") ~= nil
end

if not (quarto.doc.is_format("html") or quarto.doc.is_format("typst") or quarto.doc.is_format("epub")) then
  return {}
end

local proj = quarto.project.directory or "."
local slugs = load_slugs(proj)
local book = is_book_project(proj)
local is_typst = quarto.doc.is_format("typst")
local is_epub = quarto.doc.is_format("epub")

local function rel_input()
  local input = quarto.doc.input_file or ""
  local prefix = "^" .. proj:gsub("([^%w])", "%%%1") .. "/"
  return input:match(prefix .. "(.*)$") or input
end

local function site_target(stem)
  local rel = rel_input()
  local dir = rel:match("^(.*)/[^/]+$") or ""
  if dir == "lectures" then return stem .. ".html" end
  local depth = 0
  for _ in dir:gmatch("[^/]+") do depth = depth + 1 end
  return string.rep("../", depth) .. "lectures/" .. stem .. ".html"
end

local function book_target(stem)
  if is_typst then return "#ch-" .. stem end
  if is_epub then return "@@CH@@" .. stem end
  if rel_input():match("^chapters/") then return stem .. ".html" end
  return "chapters/" .. stem .. ".html"
end

local function is_cjk(s)
  local b = s:byte(1)
  return b and b >= 0xE3 and b <= 0xE9
end

local function ends_cjk(s)
  local i = #s
  while i > 1 and (s:byte(i) & 0xC0) == 0x80 do i = i - 1 end
  return is_cjk(s:sub(i))
end

local function make_link(id)
  local n = id:match("^sec%-l(%d%d)$") and tonumber(id:match("^sec%-l(%d%d)$"))
  local stem = n and slugs[n]
  if not stem then error("sec-refs: unknown cross-reference @" .. id) end
  local target = book and book_target(stem) or site_target(stem)
  local content = pandoc.Inlines({
    pandoc.Str("第"),
    pandoc.Space(),
    pandoc.Str(string.format("%02d", n)),
    pandoc.Space(),
    pandoc.Str("讲"),
  })
  return pandoc.Link(content, target, "", pandoc.Attr("", { "quarto-xref" }, {}))
end

local function is_sec_cite(el)
  for _, c in ipairs(el.citations) do
    if c.id:match("^sec%-") then return true end
  end
  return false
end

-- 行内容器（强调、链接、脚注引用等）里也允许出现 @sec-lXX，递归处理其内容。
local INLINE_CONTAINERS = {
  Emph = true, Strong = true, Underline = true, Strikeout = true,
  Superscript = true, Subscript = true, SmallCaps = true, Quoted = true,
  Cite = false, Link = true, Span = true, Note = true,
}

local function fix_inlines(inlines)
  local out = pandoc.List()
  local i = 1
  while i <= #inlines do
    local el = inlines[i]
    if el.t == "Cite" and is_sec_cite(el) then
      if #el.citations ~= 1 then
        error("sec-refs: write each @sec-lXX cross-reference as its own citation")
      end
      local link = make_link(el.citations[1].id)
      -- 中文与链接之间不保留来源里的空格：`见 @sec-l01 中` → `见第 01 讲中`
      if #out > 0 and out[#out].t == "Space" and #out > 1
         and out[#out - 1].t == "Str" and ends_cjk(out[#out - 1].text) then
        out:remove(#out)
      end
      out:insert(link)
      local nxt, nxt2 = inlines[i + 1], inlines[i + 2]
      if nxt and nxt.t == "Space" and nxt2 and nxt2.t == "Str" and is_cjk(nxt2.text) then
        i = i + 1
      end
    elseif el.t == "Note" then
      -- Note 的内容是块级元素，交给 Pandoc walk 继续处理
      out:insert(el)
    elseif INLINE_CONTAINERS[el.t] then
      el.content = fix_inlines(el.content)
      out:insert(el)
    else
      out:insert(el)
    end
    i = i + 1
  end
  return out
end

local function fix_block(el)
  el.content = fix_inlines(el.content)
  return el
end
function Para(el) return fix_block(el) end
function Plain(el) return fix_block(el) end
function Header(el) return fix_block(el) end
function LineBlock(el)
  for i, line in ipairs(el.content) do
    el.content[i] = fix_inlines(line)
  end
  return el
end
