#!/usr/bin/env python3
"""Accessibility gate (AGENTS.md 2.5 / 4.3): Playwright + axe-core on rendered _site.

Serves _site over a local loopback HTTP server and scans every rendered HTML page
in the light theme plus a representative cross-section of pages (including all
book pages) in the real dark theme (`quartoToggleColorScheme()`). Contexts emulate
`prefers-reduced-motion: reduce` so the motion layer leaves every section in its
final visible state; otherwise fade-in animations make axe read translucent
colors mid-flight and unrevealed sections are skipped at opacity 0. Fails on:
- axe-core violations (WCAG 2.1 A/AA + best-practice rules such as color-contrast,
  heading-order, image-alt, link-name, ARIA roles, table headers). The `region`
  rule is disabled because Quarto's visually hidden skip link sits outside
  landmarks;
- uncaught JavaScript page errors (e.g. knowledge-graph navigation).

Usage:
  python3 scripts/check_a11y.py [--site _site] [--axe node_modules/axe-core/axe.min.js]
                                [--quick] [--schemes light,dark]

Requires: pip install -r scripts/requirements-a11y.txt && playwright install chromium
          npm ci (provides axe-core 4.10.2)
"""
from __future__ import annotations

import argparse
import functools
import http.server
import sys
import threading
from collections import Counter
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SITE = ROOT / "_site"
DEFAULT_AXE = ROOT / "node_modules" / "axe-core" / "axe.min.js"

DARK_SAMPLE = [
    "/index.html", "/schedule.html", "/syllabus.html", "/assessment.html",
    "/ai-policy.html", "/knowledge-graph.html", "/glossary.html", "/about.html",
    "/teachers.html", "/resources.html", "/license.html", "/guides/setup.html",
    "/guides/faq.html", "/assignments/index.html", "/assignments/assignment-1.html",
    "/assignments/assignment-2.html", "/assignments/variants/index.html",
    "/assignments/rubrics.html", "/modules/module-01-foundations.html",
    "/modules/module-05-ml-and-omics.html",
    "/lectures/lecture-01-r-and-rstudio.html",
    "/lectures/lecture-02-objects-and-quarto.html",
    "/lectures/lecture-18-clustering.html",
    "/lectures/lecture-20-design-confounding-normalization.html",
    "/lectures/lecture-26-genomic-ranges.html",
    "/lectures/lecture-28-survival-analysis.html",
    "/lectures/lecture-31-single-cell-transcriptomics.html",
    "/lectures/lecture-32-spatial-transcriptomics.html",
    "/book/index.html", "/book/assessment.html",
    "/book/chapters/lecture-01-r-and-rstudio.html",
    "/book/chapters/lecture-18-clustering.html",
    "/book/chapters/lecture-31-single-cell-transcriptomics.html",
]
QUICK_PAGES = [
    "/index.html", "/schedule.html", "/assessment.html", "/ai-policy.html",
    "/knowledge-graph.html", "/teachers.html",
    "/modules/module-01-foundations.html",
    "/lectures/lecture-01-r-and-rstudio.html",
    "/lectures/lecture-18-clustering.html",
    "/lectures/lecture-20-design-confounding-normalization.html",
    "/lectures/lecture-31-single-cell-transcriptomics.html",
    "/book/index.html", "/book/assessment.html",
    "/book/chapters/lecture-31-single-cell-transcriptomics.html",
]

AXE_RUN = """async () => {
  const result = await axe.run(document, { resultTypes: ['violations'],
    rules: { region: { enabled: false } } });
  return result.violations.map(v => ({
    id: v.id, impact: v.impact,
    nodes: v.nodes.map(n => ({
      target: n.target.join(' '),
      summary: (n.failureSummary || '').split('\\n').slice(1, 3).join(' ').slice(0, 180)
    }))
  }));
}"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return


def start_server(site: Path) -> tuple[http.server.ThreadingHTTPServer, str]:
    handler = functools.partial(QuietHandler, directory=str(site))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def all_html_pages(site: Path) -> list[str]:
    pages = []
    for path in sorted(site.rglob("*.html")):
        parts = path.relative_to(site).parts
        if any(part in {"site_libs", "libs", "node_modules"} for part in parts):
            continue
        if path.name != "404.html":
            pages.append("/" + path.relative_to(site).as_posix())
    return pages


def enable_dark(page, base: str) -> None:
    page.goto(base + "/index.html", wait_until="load")
    page.evaluate("() => { if (window.quartoToggleColorScheme) window.quartoToggleColorScheme(); }")
    page.wait_for_timeout(250)


def scan_page(page, base: str, scheme: str, path: str) -> list[dict]:
    page.goto(base + path, wait_until="load")
    page.wait_for_timeout(100)
    if scheme == "dark":
        is_dark = page.evaluate(
            "() => document.body.classList.contains('quarto-dark') || "
            "document.documentElement.classList.contains('quarto-dark')")
        if not is_dark:
            page.evaluate("() => { if (window.quartoToggleColorScheme) window.quartoToggleColorScheme(); }")
            page.wait_for_timeout(150)
    found = page.evaluate(AXE_RUN)
    for v in found:
        v["scheme"], v["path"] = scheme, path
    return found


def scan_scheme(browser, base, axe_js, scheme, pages, totals, samples, page_errors) -> int:
    # 减少动态效果：动效层在 `prefers-reduced-motion: reduce` 下不添加 reveal/入场类，
    # 扫描的是完整可见的最终静态版面；否则恰好处于淡入动画中的区块会以半透明颜色
    # 被 axe 误判为低对比度，而尚未滚入视口的区块又会以 opacity:0 被跳过。
    ctx = browser.new_context(viewport={"width": 1366, "height": 900},
                              color_scheme=scheme, reduced_motion="reduce")
    ctx.add_init_script(script=axe_js)
    page = ctx.new_page()
    state = {"path": ""}
    page.on("pageerror", lambda exc: page_errors.append(f"{state['path']}: {exc}"))
    if scheme == "dark":
        enable_dark(page, base)
    scanned = 0
    for path in pages:
        state["path"] = f"{scheme}:{path}"
        for v in scan_page(page, base, scheme, path):
            totals[v["id"]] += len(v["nodes"])
            bucket = samples.setdefault(v["id"], [])
            for node in v["nodes"]:
                line = f"{scheme}:{path} | {node['target']} | {node['summary']}"
                if line not in bucket and len(bucket) < 12:
                    bucket.append(line)
        scanned += 1
    ctx.close()
    return scanned


def report(totals, samples, page_errors, scanned, schemes) -> int:
    if not totals and not page_errors:
        print(f"check_a11y: OK ({scanned} page scans, schemes={','.join(schemes)}, "
              "axe-core 0 violations, 0 page errors)")
        return 0
    if totals:
        print(f"check_a11y: {sum(totals.values())} violation node(s) across {scanned} page scans")
        for rule, count in totals.most_common():
            print(f"  - {rule}: {count} node(s)")
            for line in samples.get(rule, [])[:4]:
                print(f"      {line}")
    if page_errors:
        print(f"check_a11y: {len(page_errors)} uncaught page error(s)")
        for error in page_errors[:20]:
            print(f"  - {error}")
    return 1


def resolve_pages(args, site: Path, all_pages: list[str]) -> dict[str, list[str]]:
    if args.quick:
        quick = [p for p in QUICK_PAGES if (site / p.lstrip("/")).exists()]
        return {"light": quick, "dark": quick}
    sampled = [p for p in DARK_SAMPLE if (site / p.lstrip("/")).exists()]
    dark = sampled + [p for p in all_pages if p.startswith("/book/") and p not in DARK_SAMPLE]
    return {"light": all_pages, "dark": dark}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, default=DEFAULT_SITE)
    parser.add_argument("--axe", type=Path, default=DEFAULT_AXE)
    parser.add_argument("--quick", action="store_true", help="scan only representative pages")
    parser.add_argument("--schemes", default="light,dark")
    args = parser.parse_args()

    site = args.site.resolve()
    if not (site / "index.html").exists():
        print(f"check_a11y: {site} has no index.html; render the site first", file=sys.stderr)
        return 1
    axe_path = args.axe.resolve()
    if not axe_path.exists():
        print(f"check_a11y: axe-core not found at {axe_path}; run `npm ci`", file=sys.stderr)
        return 1
    schemes = [s.strip() for s in args.schemes.split(",") if s.strip()]
    if any(s not in {"light", "dark"} for s in schemes):
        print(f"check_a11y: unknown scheme in {schemes}", file=sys.stderr)
        return 1

    pages_by_scheme = resolve_pages(args, site, all_html_pages(site))
    totals: Counter[str] = Counter()
    samples: dict[str, list[str]] = {}
    page_errors: list[str] = []
    scanned = 0
    server, base = start_server(site)
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            for scheme in schemes:
                scanned += scan_scheme(
                    browser, base, axe_path.read_text(encoding="utf-8"), scheme,
                    pages_by_scheme[scheme], totals, samples, page_errors)
            browser.close()
    finally:
        server.shutdown()
    return report(totals, samples, page_errors, scanned, schemes)


if __name__ == "__main__":
    sys.exit(main())
