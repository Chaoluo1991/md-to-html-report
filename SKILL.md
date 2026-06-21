---
name: md-to-html-report
description: |
  Convert a large collection of Markdown research files into a single, self-contained,
  beautifully-formatted HTML report with inline SVG charts, collapsible table-of-contents
  navigation sidebar, and zero external dependencies.
  Use when: user has 10+ markdown files that should be combined into one deliverable
  HTML with professional typography, embedded charts, and proper navigation.
tags: [report, markdown, html, research, svg-charts, typography, publishing]
agent_created: true
python_version: ">=3.8"
python_deps: [markdown>=3.4]
trigger_keywords: [chu, report, html report, publish, deliverable, final report, build report, generate html]
---

# MD-to-HTML Report Builder

Turns a directory of Markdown research files into a single, professional HTML report.

## What This Skill Does

Given a directory containing multiple `.md` files:
1. Concatenates them in a specified order
2. Preprocesses `---` horizontal rules to `***` (prevents fenced_code misparse)
3. Converts Markdown -> HTML (tables, code blocks, blockquotes, lists all preserved)
4. Post-processes to rescue falsely-classified code blocks (codehilite overreach fix)
5. Generates a collapsible sidebar table-of-contents from all headings (tree structure)
6. Wraps in a beautifully-typed HTML document (serif body, sans-serif headings, cover page)
7. Optionally injects inline SVG charts at landmark headings
8. Applies a nuclear-grade dark-theme defense (works even in hostile preview panels)
9. Outputs a single self-contained HTML file with zero external dependencies

## Usage

```bash
python build_report.py
python build_charts_svg.py
```

The first script builds the text content; the second injects SVG charts.

## Configuration

Edit `build_report.py` to configure:
- `BASE`: path to the directory containing `.md` files
- `FILES`: list of `(filename, display_label)` tuples in desired order
- SVG chart definitions in `build_charts_svg.py`

## Requirements

- Python 3.8+
- `markdown` library (`pip install markdown`)
- No other dependencies needed

## Key Design Decisions (Lessons from Production v4.0)

1. **Zero-Dependency Output**: The generated HTML uses NO CDN scripts, NO external fonts,
   NO JavaScript libraries. Inline SVG charts render everywhere. This eliminates the #1
   source of production HTML failures.

2. **Nuclear Dark-Theme Defense**: Preview panels (like WorkBuddy's) may inject CSS that
   overrides author styles. Our defense: `color-scheme:light only` meta tag + CSS
   `!important` on all elements + inline style on `<html>` and `<body>` + JavaScript
   forced reset after DOMContentLoaded + `forced-color-adjust:none`.

3. **Automation Over Manual Assembly**: For reports with >1000 lines of content,
   manual HTML construction is guaranteed to fail somewhere. Always use systematic
   conversion (Python + markdown library). The scripts are the deliverable, not the HTML.

4. **Preprocess `---` to `***`**: Python-Markdown's `fenced_code` + `codehilite`
   extensions treat standalone `---` as a code fence opener, swallowing ALL subsequent
   content into `<pre><code>`. The `_preprocess_md()` function replaces standalone
   `---` with `***` (also a valid HR) while preserving `---` inside code fences
   and table separator rows.

5. **Post-Process Rescue of False Code Blocks**: Even after fixing `---`, codehilite
   misclassifies ~300+ blocks as code (indented text, CJK content, etc.). The
   `_rescue_false_code_blocks()` function scans all `<pre class="codehilite">` blocks:
   if content contains table syntax (`|`), heading markers (`# `), or >=5 CJK chars,
   it re-runs that content through `markdown.markdown()` and replaces the `<pre>`.

6. **No `toc` Extension**: The `toc` markdown extension auto-assigns sequential IDs
   (`id="_1"`, `id="_2"`) that don't match semantic TOC anchors. Instead: strip all
   existing IDs after conversion, then add anchors using the same `_make_anchor()`
   function that generates TOC links.

7. **Landmark-Based Chart Insertion**: Insert SVG charts by matching H1/H2 heading text
   in the `#main` content area only (not the sidebar). Skip cover-page headings. Falls
   back gracefully to inserting after the cover page if no match is found.

8. **One Source Of Truth**: Edit `.md` files only. HTML output is ALWAYS regenerated
   from source. Never patch generated HTML directly.

9. **Typography Matters**: Serif body text (Georgia/Times New Roman) for readability,
   sans-serif headings (Microsoft YaHei) for hierarchy, 1.88x line-height for comfortable
   reading, justified paragraphs for professional polish. Copper-gold color theme
   (#d4a853/#b87333) with warm off-white background (#fafaf7).

10. **Wide Content Area**: Use `max-width:1400px; width:calc(100%-260px)` for main
    content. Narrow widths (880px) waste 50%+ of modern displays. Sidebar: 260px.

11. **Collapsible TOC**: Chapter-level entries expand/collapse their sub-headings on
    click. A toggle button shows/hides the entire sidebar. Scroll-spy auto-highlights
    the current section and auto-expands its chapter.

12. **Test Standalone**: Every HTML file must work when opened directly in a browser
    (`file://` URL), not just inside an app's preview panel. After every build,
    visually verify: tables render as `<table>` (not raw pipes), headings have correct
    IDs, TOC links navigate properly, no blank sections.

## Common Pitfalls (DO NOT REPEAT)

- Body-fragment HTML without DOCTYPE/html/head/body
- CDN scripts with only `onerror` fallbacks (async race condition -> blank page)
- Manually writing HTML for reports with >1000 lines of content
- Patching generated HTML files directly (always regenerate from source)
- Assuming `color-scheme: light only` alone will prevent dark-theme injection
- Using emoji in Python print() on Windows (GBK terminal crashes)
- Making content summaries instead of including the full text
- Forgetting to add a report cover/title page
- Using `---` as horizontal rule in MD (gets swallowed by fenced_code) -> use `***`
- Using the `toc` markdown extension (sequential IDs break TOC navigation)
- Narrow content area (`max-width:880px`) -> use `calc(100%-260px)` instead
- Not visually verifying output after build -> tables/headings may be broken
- Letting codehilite swallow tables/headings into `<pre>` blocks -> always post-process
