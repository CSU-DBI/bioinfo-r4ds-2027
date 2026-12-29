-- book/strip-web-furniture.lua — 讲义在书中是连续章节：剥离网页导航家具，
-- 并把指向书外文件（PPTX、网站页面）的链接降级为纯文本，避免死链。

local function should_demote(target)
  if target == nil then return false end
  if target:match("^https?://") or target:match("^mailto:") then return false end
  if target:match("%.pptx$") or target:match("%.csv$") or target:match("%.zip$")
     or target:match("%.Rmd$") then return true end
  return false
end

function Div(el)
  -- session-meta（上一讲/下一讲/PPTX 下载条）是网页导航，书中移除
  for _, c in ipairs(el.classes) do
    if c == "session-meta" then return {} end
  end
  return el
end

function Link(el)
  local target = el.target
  if target:match("^https?://") or target:match("^mailto:") then return el end
  if target:match("%.qmd") then return el end   -- 书内章节链接，Quarto 会解析
  if target:match("^#") then return el end      -- 书内锚点
  if should_demote(target) then
    return pandoc.Span(el.content)
  end
  return el
end
