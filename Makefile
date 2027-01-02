# 《R语言数据分析》课程仓库常用命令（AGENTS.md §4.1）
PY := python3
Q := quarto
FILE ?= lectures/lecture-01-r-and-rstudio.qmd

.PHONY: help preview render book collect nav render-one check-static check-build check-a11y check clean unfreeze

help: ## 显示可用命令
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-12s %s\n", $$1, $$2}'

preview: ## 启动 quarto preview（网站）
	$(Q) preview

render: ## 全量构建：网站 + PPTX → 书籍（HTML/PDF/EPUB）→ 产物归档到 _site/downloads/
	$(Q) render
	$(MAKE) book
	$(MAKE) collect

book: ## 渲染书籍项目（book/_book：HTML + PDF + EPUB；Typst 用仓库内 Latin 字体）
	cd book && TYPST_FONT_PATHS="$(CURDIR)/assets/fonts/ttf" $(Q) render

collect: ## 把书籍产物归档为 _site/downloads/r4ds-2027-book.*
	$(PY) scripts/collect_book.py

nav: ## 从 _data/schedule.yml 重新生成讲义侧栏（_quarto.yml）
	$(PY) scripts/gen_nav.py

render-one: ## 渲染单个文件（make render-one FILE=lectures/lecture-01-r-and-rstudio.qmd）
	$(Q) render $(FILE)

check-static: ## 静态 QA：课程一致性 + 内容契约 + 导航同步
	$(PY) scripts/gen_nav.py --check
	$(PY) scripts/check_deps.py
	$(PY) scripts/check_variants.py
	$(PY) scripts/validate_curriculum.py
	$(PY) scripts/validate_content.py

check-build: ## 渲染后 QA：_site 与 PPTX 产物 + 书籍产物归档
	$(PY) scripts/validate_build.py
	$(PY) scripts/collect_book.py --check

check-a11y: ## 可访问性门（Playwright + axe-core；需先 npm ci && pip install -r scripts/requirements-a11y.txt && playwright install chromium）
	$(PY) scripts/check_a11y.py

check: check-static render check-build ## 全部 QA（结构 + 内容 + 全量构建 + 产物校验）

clean: ## 清理 _site 与临时产物
	rm -rf _site .quarto book/_book

unfreeze: ## 移除某页 freeze 缓存（强制单页重算；本地缓存通常自动失效，一般不需要）
	rm -rf $(if $(findstring _freeze/,$(FILE)),$(FILE:.qmd=),_freeze/$(FILE:.qmd=))
