---
name: md-to-html-report
description: |
  Convert a large collection of Markdown research files into a single, self-contained,
  beautifully-formatted HTML report with inline SVG charts, automatic table-of-contents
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
2. Converts Markdown → HTML (tables, code blocks, blockquotes, lists all preserved)
3. Generates a fixed sidebar table-of-contents from all headings
4. Wraps in a beautifully-typed HTML document (serif body, sans-serif headings, cover page)
5. Optionally injects inline SVG charts at landmark headings
6. Applies a nuclear-grade dark-theme defense (works even in hostile preview panels)
7. Outputs a single self-contained HTML file with zero external dependencies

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

## Key Design Decisions (Lessons from Production)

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

4. **Landmark-Based Chart Insertion**: Insert SVG charts by matching H1/H2 heading text,
   not fragile keyword patterns in paragraphs. Falls back gracefully to inserting
   after the cover page if no match is found.

5. **One Source Of Truth**: Edit `.md` files only. HTML output is ALWAYS regenerated
   from source. Never patch generated HTML directly.

6. **Typography Matters**: Serif body text (Georgia/Times New Roman) for readability,
   sans-serif headings (Microsoft YaHei) for hierarchy, 1.88x line-height for comfortable
   reading, justified paragraphs for professional polish.

7. **Test Standalone**: Every HTML file must work when opened directly in a browser
   (`file://` URL), not just inside an app's preview panel.

8. **Inline SVG Charts Over Canvas Libraries**: Chart.js requires CDN/network access and
   JavaScript execution. Pure SVG charts embedded in HTML work offline, print correctly,
   and never break due to CDN failures.

## Common Pitfalls (DO NOT REPEAT)

- ❌ Creating HTML fragments without DOCTYPE/html/head/body
- ❌ Using CDN scripts with only `onerror` fallbacks (the fallback is async, inline JS
  is sync → race condition → blank page)
- ❌ Manually writing HTML for reports with >1000 lines of content
- ❌ Patching generated HTML files directly (always regenerate from source)
- ❌ Assuming `color-scheme: light only` alone will prevent dark-theme injection
- ❌ Using emoji in Python print() on Windows (GBK terminal crashes)
- ❌ Making content summaries instead of including the full text
- ❌ Forgetting to add a report cover/title page
