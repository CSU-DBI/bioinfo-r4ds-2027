# 《R语言数据分析》课程仓库常用命令（AGENTS.md §4.1）
PY := python3
Q := quarto
FILE ?= lectures/lecture-01-r-and-rstudio.qmd

.PHONY: help preview render render-one check-static check-build check clean unfreeze

help: ## 显示可用命令
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-12s %s\n", $$1, $$2}'

preview: ## 启动 quarto preview
	$(Q) preview

render: ## 渲染网站与全部 PPTX（_site/）
	$(Q) render

render-one: ## 渲染单个文件（make render-one FILE=lectures/lecture-01-r-and-rstudio.qmd）
	$(Q) render $(FILE)

check-static: ## 静态 QA：课程一致性 + 内容契约
	$(PY) scripts/validate_curriculum.py
	$(PY) scripts/validate_content.py

check-build: ## 渲染后 QA：_site 与 PPTX 产物
	$(PY) scripts/validate_build.py

check: check-static render check-build ## 全部 QA（结构 + 内容 + 构建产物）

clean: ## 清理 _site 与临时产物
	rm -rf _site .quarto

unfreeze: ## 移除某页 freeze 缓存（make unfreeze FILE=lectures/lecture-01-...；改 data/ 或共享 R 后使用）
	rm -rf $(if $(findstring _freeze/,$(FILE)),$(FILE:.qmd=),_freeze/$(FILE:.qmd=))
