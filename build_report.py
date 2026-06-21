#!/usr/bin/env python
"""Concatenate all MD files into a single HTML report with TOC navigation.
v2.0: Collapsible TOC + filtered headings + copper-themed redesign."""

import os, re, markdown

BASE = r"D:\AI工作区_AXI_Model&Agent&Claw\WorkBuddy\铜供给研究"

FILES = [
    ("执行摘要_Executive_Summary.md", "执行摘要"),
    ("00_研究框架与方法论.md", "研究框架与方法论"),
    ("03_智利_深度报告.md", "智利深度报告"),
    ("04_秘鲁_深度报告.md", "秘鲁深度报告"),
    ("05_刚果金_深度报告.md", "刚果金深度报告"),
    ("06_中国_深度报告.md", "中国深度报告"),
    ("07_美国_深度报告.md", "美国深度报告"),
    ("08_印尼_深度报告.md", "印尼深度报告"),
    ("09_巴拿马_深度报告.md", "巴拿马深度报告"),
    ("10_七国横向对比与风险定价.md", "七国横向对比与风险定价"),
    ("11-13_公司与矿山.md", "公司与矿山"),
    ("14_全球铜品位下降趋势.md", "14. 品位下降趋势"),
    ("15_资源民族主义浪潮.md", "15. 资源民族主义浪潮"),
    ("16_水资源压力.md", "16. 水资源压力"),
    ("17_中游冶炼瓶颈.md", "17. 中游冶炼瓶颈"),
    ("18_ESG与社区冲突.md", "18. ESG与社区冲突"),
    ("19_供给侧投资不足.md", "19. 供给侧投资不足"),
    ("20_技术变革与成本曲线.md", "20. 技术变革"),
    ("21_铜价周期与供给时滞.md", "21. 铜价周期与时滞"),
    ("22_再生铜.md", "22. 再生铜"),
    ("23_地缘政治与供应链重构.md", "23. 地缘政治"),
    ("24_中国矿企出海.md", "24. 中国矿企出海"),
    ("25_尾矿坝风险.md", "25. 尾矿坝风险"),
    ("26-28_综合研判.md", "26-28. 综合研判"),
    ("独立专家审查报告.md", "独立专家审查报告"),
]

def _preprocess_md(raw_md):
    """Fix markdown content that would break Python-Markdown parsing.

    Key fix: standalone '---' lines are misinterpreted by the fenced_code extension
    as YAML/code-fence openers, swallowing ALL subsequent headings & tables into <pre>.
    Replace them with '***' which is a valid HR but never triggers fenced_code.
    """
    processed = []
    in_fence = False
    for line in raw_md.split('\n'):
        stripped = line.strip()

        # 1) Track code fence state (``` or ~~~)
        if re.match(r'^`{3,}', stripped) or re.match(r'^~{3,}', stripped):
            in_fence = not in_fence
            processed.append(line)
            continue

        # 2) Inside a code fence — pass through unchanged
        if in_fence:
            processed.append(line)
            continue

        # 3) Table separator row like |---|---| or | :-- | -- | — keep it
        if re.match(r'^\s*\|.*---', stripped):
            processed.append(line)
            continue

        # 4) Standalone --- HR — replace with ***
        if stripped == '---':
            processed.append('***')
        else:
            processed.append(line)

    return '\n'.join(processed)


def build_report():
    md_parts = []
    toc_entries = []  # list of (level, heading, is_chapter_root)

    for fname, label in FILES:
        fpath = os.path.join(BASE, fname)
        if not os.path.exists(fpath):
            print(f"  SKIP (not found): {fname}")
            continue

        with open(fpath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Preprocess: fix --- HR vs code fence ambiguity
        content = _preprocess_md(content)

        # Add chapter separator (use *** not --- to avoid fenced_code issue)
        md_parts.append(f'\n\n***\n\n# {label}\n\n')
        # Chapter root marker: level 1, is_chapter_root=True
        toc_entries.append((1, label, True))

        # Extract H2-H4 headings from MD content (skip H1: already in label)
        for line in content.split('\n'):
            m = re.match(r'^(#{2,4})\s+(.+)', line)
            if m:
                level = len(m.group(1))
                heading = m.group(2).strip()
                # Filter out non-heading patterns (images, code, HTML, empty brackets)
                if _is_valid_heading(heading):
                    toc_entries.append((level, heading, False))

        # Skip the file's own H1 title + subtitle lines
        lines = content.split('\n')
        h1_found = False
        filtered = []
        for line in lines:
            if not h1_found and re.match(r'^#\s+', line):
                h1_found = True
                continue
            if h1_found and line.strip() and not re.match(r'^#', line):
                if re.match(r'^>', line) or re.match(r'^\*', line):
                    continue
            filtered.append(line)

        md_parts.append('\n'.join(filtered))
        print(f"  OK: {fname} ({len(content)} chars)")

    full_md = ''.join(md_parts)

    # Build nested collapsible TOC HTML
    toc_html = _build_toc(toc_entries)

    # Convert MD to HTML
    md_extensions = ['tables', 'fenced_code', 'codehilite', 'nl2br', 'sane_lists']
    html_body = markdown.markdown(full_md, extensions=md_extensions)

    # === POST-PROCESS: rescue false code blocks ===
    # Python-Markdown's fenced_code + codehilite extensions aggressively swallow
    # content into <pre> blocks. Two failure modes:
    #   A) '---' is treated as a YAML/fenced-code opener (swallows everything after)
    #   B) Indented text triggers codehilite (swallows headings/tables/lists)
    # Strategy: detect <pre> blocks containing markdown structure (tables/headings),
    # extract raw text, re-run through markdown converter.
    def _rescue_false_code_blocks(html_text):
        # Match all <pre class="codehilite"><code>...</code></pre> blocks
        pattern = r'<pre class="codehilite"><code>(.*?)</code></pre>'
        rescued = 0
        total = 0

        def _should_rescue(raw):
            """Heuristic: does this look like markdown (not real code)?"""
            # Contains table syntax?
            if re.search(r'^\| .+ \|', raw, re.MULTILINE): return True
            # Contains heading markers?
            if re.search(r'^#{1,6} ', raw, re.MULTILINE): return True
            # Contains list markers on multiple lines?
            list_lines = len(re.findall(r'^[\s]*[-*+] ', raw, re.MULTILINE))
            if list_lines >= 3: return True
            # Very long block (>500 chars) with mixed content?
            if len(raw) > 500 and re.search(r'[\u4e00-\u9fff]', raw): return True
            return False

        def _re_convert(match):
            nonlocal rescued, total
            total += 1
            raw = match.group(1)
            if _should_rescue(raw):
                converted = markdown.markdown(raw, extensions=md_extensions)
                rescued += 1
                return converted
            return match.group(0)  # keep original

        html_text = re.sub(pattern, _re_convert, html_text, flags=re.DOTALL)
        print(f"  CODE BLOCKS: {total} total, {rescued} rescued (re-converted to HTML)")
        if total - rescued > 0:
            print(f"  (kept {total - rescued} genuine code blocks)")
        return html_text

    html_body = _rescue_false_code_blocks(html_body)

    # Generate anchor IDs for headings (no 'toc' extension = clean headings to work with)
    def add_anchors(match):
        tag = match.group(1)
        inner = match.group(2)
        text = re.sub(r'<[^>]+>', '', inner)
        anchor = _make_anchor(text)
        return f'<{tag} id="{anchor}">{inner}</{tag}>'

    # Remove any existing id= from markdown extensions, then add our own
    html_body = re.sub(r'<(h[1-4])\s+[^>]*>', lambda m: f'<{m.group(1)}>', html_body)
    html_body = re.sub(r'<(h[1-4])>(.+?)</h[1-4]>', add_anchors, html_body)

    # Full HTML with new design
    html = _build_html(toc_html, html_body)

    out_path = os.path.join(BASE, '铜供给研究_完整报告_全文.html')
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f'Report built: {out_path}')
    print(f'Size: {os.path.getsize(out_path):,} bytes')
    print(f'Files: {len([f for f,_ in FILES if os.path.exists(os.path.join(BASE, f))])}/{len(FILES)}')


def _is_valid_heading(text):
    """Filter out non-heading patterns that get caught by markdown heading regex."""
    # Exclude lines that are image references, code blocks, or purely decorative
    if re.match(r'^!\[', text):        return False  # image markdown
    if re.match(r'^<', text):          return False  # HTML tags
    if re.match(r'^`{3}', text):       return False  # code blocks
    if re.match(r'^\[.+\]\(', text):   return False  # links as headings
    if len(text) > 120:                return False  # too long to be a heading
    return True


def _make_anchor(text):
    """Create a URL-safe anchor from heading text."""
    anchor = re.sub(r'[^a-zA-Z0-9\u4e00-\u9fff]+', '-', text).strip('-').lower()
    return anchor


class _TocNode:
    """Tree node for TOC structure."""
    __slots__ = ('heading', 'anchor', 'level', 'cls', 'children')
    def __init__(self, heading, level):
        self.heading = heading
        self.anchor = _make_anchor(heading)
        self.level = level
        self.cls = 'toc-chapter' if level == 1 else f'toc-l{level}'
        self.children = []


def _build_toc(entries):
    """Build nested collapsible TOC. Uses tree construction then recursive rendering."""
    # Step 1: Build a tree from flat entries
    roots = []
    stack = []  # stack of (node, node_level)

    for level, heading, is_root in entries:
        node = _TocNode(heading, 1 if is_root else level)
        if is_root:
            roots.append(node)
            stack = [node]
        else:
            # Find the right parent in the stack
            while stack and stack[-1].level >= level:
                stack.pop()
            if stack:
                stack[-1].children.append(node)
            else:
                # Orphaned: attach to last root
                if roots:
                    roots[-1].children.append(node)
            stack.append(node)

    # Step 2: Render tree recursively
    def render_node(n):
        html = f'<li class="{n.cls}">'
        html += f'<span class="toc-toggle"></span>'
        html += f'<a href="#{n.anchor}">{n.heading}</a>'
        if n.children:
            html += '\n<ul class="toc-sub">\n'
            for child in n.children:
                html += render_node(child)
            html += '</ul>\n'
        html += '</li>\n'
        return html

    html = '<ul class="toc" id="toc-root">\n'
    for root in roots:
        html += render_node(root)
    html += '</ul>\n'
    return html


def _build_html(toc_html, html_body):
    return f'''<!DOCTYPE html>
<html lang="zh-CN" style="color-scheme:light only">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="color-scheme" content="light only">
<title>全球铜供给深度研究 · 完整报告</title>
<style>
  /* ===== RESET & BASE ===== */
  *,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
  html{{
    font-size:16px;-webkit-text-size-adjust:100%;
    color-scheme:light only!important;
    scroll-behavior:smooth;
  }}
  body{{
    font-family:"Georgia","Times New Roman","Source Han Serif SC","Noto Serif SC","SimSun",serif;
    font-size:1rem;line-height:1.88;color:#2d2d2d;background:#fafaf7;
    -webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;
    color-scheme:light only!important;forced-color-adjust:none!important;
  }}

  /* ===== LAYOUT ===== */
  #app{{display:flex;min-height:100vh}}

  /* ===== SIDEBAR REDESIGN ===== */
  #sidebar{{
    position:fixed;left:0;top:0;width:260px;height:100vh;
    background:linear-gradient(180deg,#1c2128 0%,#1a1f26 100%);
    color:#bcc8d6;overflow-y:auto;overflow-x:hidden;z-index:200;
    transition:transform .35s cubic-bezier(.4,0,.2,1);
    border-right:1px solid rgba(255,255,255,0.05);
    display:flex;flex-direction:column;
  }}
  #sidebar.collapsed{{transform:translateX(-260px)}}

  /* -- sidebar brand -- */
  #sidebar .brand{{
    padding:24px 20px 18px;flex-shrink:0;
    border-bottom:1px solid rgba(255,255,255,0.06);
    background:rgba(255,255,255,0.015);
  }}
  #sidebar .brand h2{{
    font-family:"Microsoft YaHei","PingFang SC","Helvetica Neue",sans-serif;
    font-size:17px;font-weight:700;color:#d4a853;letter-spacing:1.5px;margin:0;
  }}
  #sidebar .brand .brand-sub{{
    font-size:10.5px;color:rgba(255,255,255,0.3);margin-top:6px;line-height:1.6;
  }}

  /* -- toc -- */
  .toc{{list-style:none;padding:0;margin:0;flex:1;overflow-y:auto;padding:12px 0 24px}}
  .toc,.toc-sub{{list-style:none;padding:0;margin:0}}
  .toc li,.toc-sub li{{margin:0;position:relative}}
  .toc a,.toc-sub a{{
    display:block;padding:4px 20px 4px 24px;
    font-family:"Microsoft YaHei","PingFang SC","Helvetica Neue",sans-serif;
    color:rgba(255,255,255,0.55);text-decoration:none;
    font-size:12px;line-height:1.7;border-left:3px solid transparent;
    transition:color .18s,border-color .18s,background .18s;
    white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
  }}
  .toc-chapter>a{{
    font-size:13px;font-weight:600;color:rgba(255,255,255,0.78);
    padding:7px 20px 7px 20px;border-left:3px solid transparent;
    letter-spacing:0.5px;
  }}
  .toc-chapter>a:hover,.toc-chapter>a.active{{
    color:#d4a853;background:rgba(212,168,83,0.07);border-left-color:#d4a853;
  }}
  .toc-l2>a{{padding-left:34px;font-size:11.5px}}
  .toc-l3>a{{padding-left:46px;font-size:11px;color:rgba(255,255,255,0.38)}}
  .toc-l4>a{{padding-left:58px;font-size:10.5px;color:rgba(255,255,255,0.3)}}
  .toc a:hover,.toc-sub a:hover{{color:#d4a853;background:rgba(212,168,83,0.05)}}
  .toc a.active,.toc-sub a.active{{
    color:#d4a853!important;background:rgba(212,168,83,0.08);
    border-left-color:#d4a853!important;
  }}

  /* -- toc expand/collapse -- */
  .toc-sub{{display:none}}
  .toc-sub.expanded{{display:block}}
  .toc-toggle{{
    display:none; /* hidden by default; JS toggles sub visibility */
  }}

  /* -- sidebar toggle button -- */
  #sidebar-toggle{{
    position:fixed;left:260px;top:16px;z-index:300;
    width:28px;height:28px;border-radius:0 4px 4px 0;
    background:#1c2128;border:1px solid rgba(255,255,255,0.08);
    border-left:none;color:#bcc8d6;cursor:pointer;
    font-size:14px;line-height:1;display:flex;
    align-items:center;justify-content:center;
    transition:left .35s cubic-bezier(.4,0,.2,1),background .15s;
  }}
  #sidebar-toggle:hover{{background:#2a303a;color:#d4a853}}
  #sidebar-toggle.shifted{{left:0}}
  #sidebar-toggle svg{{
    width:14px;height:14px;fill:currentColor;transition:transform .35s;
  }}
  #sidebar-toggle.shifted svg{{transform:rotate(180deg)}}

  /* ===== MAIN CONTENT ===== */
  #main{{
    flex:1;margin-left:260px;max-width:1400px;width:calc(100% - 260px);padding:48px 56px 80px;
    transition:margin-left .35s cubic-bezier(.4,0,.2,1);
  }}
  #main.expanded{{margin-left:0;width:100%}}

  /* ===== COVER PAGE REDESIGN ===== */
  .report-cover{{
    text-align:center;padding:64px 0 56px;margin-bottom:52px;
    position:relative;
  }}
  .report-cover::before{{
    content:'';position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);
    width:200px;height:200px;border-radius:50%;
    background:radial-gradient(circle,rgba(212,168,83,0.08) 0%,transparent 70%);
    pointer-events:none;
  }}
  .report-cover .cover-icon{{
    display:inline-block;font-size:42px;margin-bottom:16px;
    position:relative;
  }}
  .report-cover h1{{
    font-family:"Microsoft YaHei","PingFang SC","Helvetica Neue",sans-serif;
    font-size:38px;font-weight:800;color:#1a1a2e;letter-spacing:3px;
    line-height:1.3;margin:0 0 14px;border:none;padding:0;
    position:relative;
  }}
  .report-cover h1::after{{
    content:'';display:block;width:60px;height:3px;
    background:linear-gradient(90deg,#d4a853,#b87333);
    margin:16px auto 0;border-radius:2px;
  }}
  .report-cover .subtitle{{
    font-family:"Microsoft YaHei","PingFang SC","Helvetica Neue",sans-serif;
    font-size:16px;color:#5a6070;font-weight:400;line-height:1.8;
    position:relative;margin:0;
  }}
  .report-cover .meta{{
    margin-top:20px;font-size:12.5px;color:#999;
    font-family:"Microsoft YaHei","PingFang SC",sans-serif;
    position:relative;
  }}

  /* ===== HEADINGS ===== */
  h1{{
    font-family:"Microsoft YaHei","PingFang SC","Helvetica Neue",sans-serif;
    font-size:26px;font-weight:700;color:#1a2332;
    margin:56px 0 20px;padding-bottom:12px;
    border-bottom:2px solid #e0d5c0;line-height:1.35;
    position:relative;
  }}
  h1::after{{
    content:'';position:absolute;bottom:-2px;left:0;width:48px;height:2px;
    background:#b87333;border-radius:1px;
  }}
  h1:first-of-type{{margin-top:0}}
  h2{{
    font-family:"Microsoft YaHei","PingFang SC","Helvetica Neue",sans-serif;
    font-size:20px;font-weight:700;color:#2c3e50;
    margin:38px 0 14px;padding:0 0 8px;line-height:1.4;
    border-bottom:1px solid #ede4d5;
  }}
  h3{{
    font-family:"Microsoft YaHei","PingFang SC","Helvetica Neue",sans-serif;
    font-size:17px;font-weight:700;color:#3a4a5c;
    margin:28px 0 10px;line-height:1.45;
  }}
  h4{{
    font-family:"Microsoft YaHei","PingFang SC","Helvetica Neue",sans-serif;
    font-size:15px;font-weight:700;color:#4a5568;
    margin:20px 0 8px;line-height:1.5;
  }}

  /* ===== PARAGRAPHS ===== */
  p{{margin:0 0 14px;line-height:1.88;text-align:justify}}

  /* ===== LISTS ===== */
  ul,ol{{margin:10px 0 16px;padding-left:26px}}
  li{{margin:4px 0;line-height:1.82}}
  li p{{margin:4px 0}}

  /* ===== TABLES ===== */
  table{{
    width:100%;border-collapse:collapse;
    margin:22px 0 26px;font-size:13.5px;line-height:1.65;
    box-shadow:0 1px 4px rgba(0,0,0,0.04);
    border-radius:6px;overflow:hidden;
  }}
  thead{{border-bottom:2px solid #b87333}}
  th{{
    font-family:"Microsoft YaHei","PingFang SC",sans-serif;
    background:linear-gradient(180deg,#f9f6f0,#f3efe6);
    color:#4a3b2a;font-weight:700;
    padding:11px 8px;text-align:center;font-size:12.5px;
    white-space:nowrap;border-bottom:2px solid #d4c5a9;
  }}
  td{{
    padding:9px 8px;text-align:center;
    border-bottom:1px solid #f0ebe0;color:#3a3a3a;
  }}
  tr:nth-child(even) td{{background:#fcfaf7}}
  tr:hover td{{background:#f7f1e6}}

  /* ===== CODE ===== */
  code{{
    font-family:"Consolas","Source Code Pro","Courier New",monospace;
    background:#f3efe6;color:#8b4513;
    padding:1px 5px;border-radius:3px;font-size:0.9em;
  }}
  pre{{
    background:#fafaf7!important;color:#3a3a3a!important;
    padding:18px 20px;border-radius:6px;overflow-x:auto;
    border:1px solid #e8e1d5;margin:16px 0 20px;
    font-size:13px;line-height:1.65;
  }}
  pre code{{
    background:transparent!important;color:#3a3a3a!important;
    padding:0;font-size:inherit;
  }}

  /* ===== BLOCKQUOTE ===== */
  blockquote{{
    border-left:4px solid #b87333;margin:18px 0 20px;
    padding:14px 20px;background:linear-gradient(90deg,#fdf9f2,#fafaf7);
    color:#4a3b2a;font-style:italic;border-radius:0 6px 6px 0;
  }}
  blockquote p{{margin-bottom:6px;text-align:left}}
  blockquote strong{{font-style:normal;color:#2c5282}}

  /* ===== HORIZONTAL RULE ===== */
  hr{{
    border:none;height:1px;
    background:linear-gradient(90deg,#e0d5c0,transparent);
    margin:48px 0 40px;
  }}

  /* ===== LINKS ===== */
  a{{color:#8b6914;text-decoration:none;border-bottom:1px solid rgba(139,105,20,0.2)}}
  a:hover{{color:#6b4f10;border-bottom-color:#8b6914}}

  /* ===== STRONG / EM ===== */
  strong{{color:#1a1a2e;font-weight:700}}
  em{{font-style:italic;color:#5a5a5a}}

  /* ===== IMAGES ===== */
  img{{max-width:100%;height:auto;display:block;margin:16px auto}}

  /* ===== CHARTS ===== */
  .chart-container{{margin:24px 0 28px}}

  /* ===== RESPONSIVE ===== */
  @media(max-width:1100px){{
    #sidebar{{transform:translateX(-260px)}}
    #sidebar-toggle{{left:0}}
    #sidebar-toggle.shifted{{left:260px}}
    #main{{margin-left:0;width:100%;padding:32px 24px 60px}}
    #main.expanded{{margin-left:0}}
    .report-cover h1{{font-size:28px}}
    .report-cover{{padding:32px 0 40px}}
  }}

  /* ===== PRINT ===== */
  @media print{{
    #sidebar,#sidebar-toggle{{display:none!important}}
    #main{{margin-left:0!important;max-width:100%;padding:0}}
    body{{font-size:11pt;color:#000;background:#fff}}
    h1{{page-break-before:always;font-size:22pt;border-bottom-color:#ccc}}
    h1::after{{background:#000}}
    h1:first-of-type{{page-break-before:avoid}}
    pre,blockquote{{break-inside:avoid}}
    table{{break-inside:avoid;font-size:9pt;box-shadow:none}}
    .report-cover h1::after{{background:#000}}
  }}

  /* ===== DARK-MODE DEFENSE ===== */
  html,body,div,p,span,h1,h2,h3,h4,h5,h6,table,td,th,tr,li,ul,ol,blockquote,code,pre,hr,a,strong,em,#sidebar,#main,.report-cover{{
    color-scheme:light only!important;
  }}
</style>
<script>
(function(){{
  var d=document.documentElement,b=document.body;
  d.style.setProperty('background','#fafaf7','important');
  d.style.setProperty('color','#2d2d2d','important');
  d.style.setProperty('color-scheme','light only','important');
  if(b){{
    b.style.setProperty('background','#fafaf7','important');
    b.style.setProperty('color','#2d2d2d','important');
  }}
  window.addEventListener('DOMContentLoaded',function(){{
    if(b){{
      b.style.setProperty('background','#fafaf7','important');
      b.style.setProperty('color','#2d2d2d','important');
    }}
  }});
}})();
</script>
</head>
<body>
<div id="app">
<button id="sidebar-toggle" title="展开/收起目录" aria-label="Toggle sidebar">
  <svg viewBox="0 0 24 24"><path d="M15.41 7.41L14 6l-6 6 6 6 1.41-1.41L10.83 12z"/></svg>
</button>
<div id="sidebar">
  <div class="brand">
    <h2>铜供给研究</h2>
    <p class="brand-sub">25个研究文件<br>2026年6月21日 &middot; v2.1</p>
  </div>
  {toc_html}
</div>
<div id="main">
<div class="report-cover">
  <div class="cover-icon">&#9679;</div>
  <h1>全球铜供给深度研究</h1>
  <p class="subtitle">七国深度报告 &middot; 十二个跨国专题 &middot; 十五大矿商 &middot; 二十大矿山</p>
  <p class="meta">方法论：因子拆分树 + 三情景推演 + 六段式历史复盘 &middot; 2026年6月</p>
</div>
{html_body}
</div>
</div>
<script>
(function(){{
  // === SIDEBAR TOGGLE ===
  var sidebar=document.getElementById('sidebar');
  var toggleBtn=document.getElementById('sidebar-toggle');
  var main=document.getElementById('main');
  var sidebarVisible=true;

  toggleBtn.addEventListener('click',function(){{
    sidebarVisible=!sidebarVisible;
    if(sidebarVisible){{
      sidebar.classList.remove('collapsed');
      toggleBtn.classList.remove('shifted');
      main.classList.remove('expanded');
    }}else{{
      sidebar.classList.add('collapsed');
      toggleBtn.classList.add('shifted');
      main.classList.add('expanded');
    }}
  }});

  // === TOC EXPAND/COLLAPSE ===
  // Auto-expand sub-lists under the active chapter; collapse others
  var allSubs=document.querySelectorAll('.toc-sub');
  var chapterLinks=document.querySelectorAll('.toc-chapter>a');

  function expandChapter(idx){{
    allSubs.forEach(function(sub,i){{
      if(i===idx)sub.classList.add('expanded');
      else sub.classList.remove('expanded');
    }});
  }}

  // Click on chapter link expands that section
  chapterLinks.forEach(function(link,idx){{
    link.addEventListener('click',function(e){{
      expandChapter(idx);
      // Don't prevent default - allow navigation
    }});
  }});

  // Initial: expand first chapter
  if(allSubs.length>0){{allSubs[0].classList.add('expanded');}}

  // === SCROLL SPY ===
  var allLinks=document.querySelectorAll('.toc a, .toc-sub a');
  var currentActive=null;

  function updateScrollSpy(){{
    var best=null,bestTop=Infinity;
    allLinks.forEach(function(a){{
      var href=a.getAttribute('href');
      if(!href||!href.startsWith('#'))return;
      var el=document.getElementById(href.substring(1));
      if(!el)return;
      var top=el.getBoundingClientRect().top;
      if(top>=0&&top<200&&top<bestTop){{best=a;bestTop=top;}}
    }});
    if(best&&best!==currentActive){{
      if(currentActive)currentActive.classList.remove('active');
      best.classList.add('active');currentActive=best;

      // Auto-expand the chapter containing this heading
      var parentLi=best.closest('.toc-sub');
      if(parentLi)parentLi.classList.add('expanded');
    }}
  }}

  window.addEventListener('scroll',updateScrollSpy,{{passive:true}});
  updateScrollSpy();
}})();
</script>
</body>
</html>'''


if __name__ == '__main__':
    build_report()
