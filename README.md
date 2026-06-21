# md-to-html-report

> Convert a directory of Markdown research files into a single, self-contained, beautifully-formatted HTML report.

## What It Does

Turns **10-50 Markdown files** into **one HTML file** with:
- Collapsible table-of-contents sidebar (expand/collapse chapters, toggle sidebar)
- Cover page with title, decorative underline, and metadata
- Professional typography (serif body + sans-serif headings, copper-gold theme)
- Inline SVG charts (zero dependencies, works offline)
- Nuclear dark-theme defense (works in hostile preview panels)
- Responsive layout (sidebar auto-hides on narrow screens), print-friendly

## Quick Start

```bash
# 1. Install Python dependency
pip install markdown

# 2. Configure your files in build_report.py
#    Edit the FILES list and BASE path

# 3. Build the report
python build_report.py

# 4. Inject SVG charts (optional)
python build_charts_svg.py
```

Output: a single `.html` file ready for distribution.

## Requirements

- Python 3.8+
- `markdown` library (`pip install markdown`)
- Zero network dependencies for the generated HTML

## Architecture (v4.0)

```
MD source files     build_report.py                build_charts_svg.py
      |                    |                               |
      +- 00_framework.md --+                               |
      +- 01_chapter1.md ---+  1. _preprocess_md(--- -> ***)|
      +- 02_chapter2.md ---+  2. markdown.convert()        |
      +- ...               |  3. _rescue_false_code_blocks()|
                           |  4. add_anchors()              |
                           |  5. _build_toc() (tree)        |
                           |  6. _build_html() (CSS+JS)     |
                           v                               |
                     report.html                           |
                           |                               |
                           +------- SVG charts ------------+
                                     injected at
                                     landmark headings
                                     (main content only)
      v
  final_report.html  (self-contained, zero deps)
```

## How It Prevents Common Failures

| Problem | Solution |
|---------|----------|
| `---` in MD swallowed into `<pre>` code blocks | Preprocess: `---` -> `***` before conversion |
| `toc` extension assigns sequential IDs, TOC links break | Don't use `toc`; generate anchors with same function as TOC |
| codehilite misclassifies 300+ blocks as code | Post-process: re-convert blocks with tables/headings/CJK |
| Dark theme override in preview panels | 3-layer defense: `color-scheme` meta + CSS `!important` all elements + JS forced reset |
| CDN chart libraries fail offline | Inline SVG charts, zero network dependency |
| Typography looks amateur | Serif body (Georgia) + sans-serif headings, 1.88x line-height, 16px base, copper-gold theme |
| Tables overflow on mobile | Responsive layout with auto-hide sidebar |
| TOC goes stale when MDs change | Regenerated from headings on every build |
| Missing DOCTYPE causes rendering quirks | Every HTML file has full `DOCTYPE->html->head->body` |
| Content area too narrow (50% blank) | `max-width:1400px; width:calc(100%-260px)` |
| TOC doesn't navigate on click | Anchor IDs generated with same `_make_anchor()` as TOC links |
| Charts injected into sidebar | Chart insertion searches only `#main` content area |

## Configuration

Edit `build_report.py`:

```python
BASE = "/path/to/your/md/files"
FILES = [
    ("01_intro.md", "Chapter 1: Introduction"),
    ("02_analysis.md", "Chapter 2: Analysis"),
    # ...
]
```

Edit `build_charts_svg.py` to customize SVG chart content, colors, and insertion landmarks.

## Markdown Extensions Used

```python
md_extensions = ['tables', 'fenced_code', 'codehilite', 'nl2br', 'sane_lists']
```

**NOT included** (by design):
- `toc` — auto-assigns sequential IDs that break custom TOC navigation
- `extra` — includes `toc` and other extensions that interfere

## Real-World Example

Built for a **44,000-line copper supply research project** (25 MD files, 3 inline SVG charts,
50-mine database), producing a single 3.5MB HTML report with 1190 rendered tables and 1482
headed sections. See the copper supply research project for a complete example.

## License

MIT
