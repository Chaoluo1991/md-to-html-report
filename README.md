# md-to-html-report

> Convert a directory of Markdown research files into a single, self-contained, beautifully-formatted HTML report.

## What It Does

Turns **10-50 Markdown files** into **one HTML file** with:
- Automatic table-of-contents sidebar
- Cover page with title and metadata
- Professional typography (serif body + sans-serif headings)
- Inline SVG charts (zero dependencies, works offline)
- Nuclear dark-theme defense (works in hostile preview panels)
- Responsive layout, print-friendly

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

## Architecture

```
MD source files     build_report.py      build_charts_svg.py
      │                    │                      │
      ├─ 00_framework.md ──┤                      │
      ├─ 01_chapter1.md ───┤   markdown.convert() │
      ├─ 02_chapter2.md ───┤   + TOC extraction    │
      ├─ ...               │   + CSS template      │
      │                    │   + dark defense      │
      │                    ▼                      │
      │              report.html                   │
      │                    │                      │
      │                    └──── SVG charts ───────┘
      │                          injected at
      │                          landmark headings
      ▼
  final_report.html  (self-contained, zero deps)
```

## How It Prevents Common Failures

| Problem | Solution |
|---------|----------|
| Dark theme override in preview panels | 3-layer defense: `color-scheme` meta + CSS `!important` all elements + JS forced reset |
| CDN chart libraries fail offline | Inline SVG charts, zero network dependency |
| Typography looks amateur | Serif body (Georgia) + sans-serif headings (Microsoft YaHei), 1.88x line-height, 16px base |
| Tables overflow on mobile | `overflow-x:auto` with horizontal scroll |
| TOC goes stale when MDs change | Regenerated from headings on every build |
| Missing DOCTYPE causes rendering quirks | Every HTML file has full `DOCTYPE→html→head→body` |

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

## Real-World Example

Built for a **44,000-line copper supply research project** (27 MD files, 9 visualization charts, 50-mine database), producing a single 3MB HTML report. See the copper supply research project for a complete example.

## License

MIT
