#!/usr/bin/env python
"""Concatenate all MD files into a single HTML report with TOC navigation."""
import os, re, markdown

BASE = r"D:\AI工作区_AXI_Model&Agent&Claw\WorkBuddy\铜供给研究"

# Files to include in order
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
    ("14_全球铜品位下降趋势.md", "14·品位下降趋势"),
    ("15_资源民族主义浪潮.md", "15·资源民族主义浪潮"),
    ("16_水资源压力.md", "16·水资源压力"),
    ("17_中游冶炼瓶颈.md", "17·中游冶炼瓶颈"),
    ("18_ESG与社区冲突.md", "18·ESG与社区冲突"),
    ("19_供给侧投资不足.md", "19·供给侧投资不足"),
    ("20_技术变革与成本曲线.md", "20·技术变革"),
    ("21_铜价周期与供给时滞.md", "21·铜价周期与时滞"),
    ("22_再生铜.md", "22·再生铜"),
    ("23_地缘政治与供应链重构.md", "23·地缘政治"),
    ("24_中国矿企出海.md", "24·中国矿企出海"),
    ("25_尾矿坝风险.md", "25·尾矿坝风险"),
    ("26-28_综合研判.md", "26-28·综合研判"),
    ("独立专家审查报告.md", "独立专家审查报告"),
]

def build_report():
    md_parts = []
    toc_entries = []
    
    for fname, label in FILES:
        fpath = os.path.join(BASE, fname)
        if not os.path.exists(fpath):
            print(f"  SKIP (not found): {fname}")
            continue
        
        with open(fpath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Add file separator header
        md_parts.append(f'\n\n---\n\n# {label}\n\n')
        toc_entries.append((1, label))
        
        # Extract headings for TOC
        for line in content.split('\n'):
            m = re.match(r'^(#{1,4})\s+(.+)', line)
            if m:
                level = len(m.group(1))
                heading = m.group(2).strip()
                toc_entries.append((level, heading))
        
        # Skip the file's own H1 title to avoid double titles
        lines = content.split('\n')
        start = 0
        # Find first H1 and skip it + any subtitle lines until next non-empty non-heading
        h1_found = False
        filtered = []
        for i, line in enumerate(lines):
            if not h1_found and re.match(r'^#\s+', line):
                h1_found = True
                continue  # skip the H1 title line
            if h1_found and line.strip() and not re.match(r'^#', line):
                # Check if it's a subtitle/date line
                if re.match(r'^>', line) or re.match(r'^\*', line):
                    continue
            filtered.append(line)
        
        md_parts.append('\n'.join(filtered))
        print(f"  OK: {fname} ({len(content)} chars)")
    
    full_md = ''.join(md_parts)
    
    # Build TOC HTML
    toc_html = '<ul class="toc">\n'
    for level, heading in toc_entries:
        anchor = re.sub(r'[^a-zA-Z0-9\u4e00-\u9fff]+', '-', heading).strip('-').lower()
        indent = '  ' * (level - 1)
        toc_html += f'{indent}<li class="toc-l{level}"><a href="#{anchor}">{heading}</a></li>\n'
    toc_html += '</ul>'
    
    # Convert MD to HTML
    md_extensions = ['tables', 'fenced_code', 'codehilite', 'toc', 'nl2br', 'sane_lists']
    html_body = markdown.markdown(full_md, extensions=md_extensions)
    
    # Generate anchor IDs for headings
    def add_anchors(match):
        tag = match.group(0)
        text = re.sub(r'<[^>]+>', '', match.group(2))
        anchor = re.sub(r'[^a-zA-Z0-9\u4e00-\u9fff]+', '-', text).strip('-').lower()
        return f'<{match.group(1)} id="{anchor}">{match.group(2)}</{match.group(1)}>'
    
    html_body = re.sub(r'<(h[1-4])>(.+?)</h[1-4]>', add_anchors, html_body)
    
    # Full HTML
    html = f'''<!DOCTYPE html>
<html lang="zh-CN" style="color-scheme:light only">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="color-scheme" content="light only">
<title>全球铜供给深度研究 · 完整报告</title>
<style>
  /* === RESET & BASE === */
  *,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
  html{{font-size:16px;-webkit-text-size-adjust:100%;color-scheme:light only!important}}
  body{{
    font-family:"Georgia","Times New Roman","Source Han Serif SC","Noto Serif SC","SimSun",serif;
    font-size:1rem;line-height:1.88;color:#222;background:#fdfdfd;
    -webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;
    color-scheme:light only!important;forced-color-adjust:none!important;
  }}

  /* === SIDEBAR === */
  #sidebar{{
    position:fixed;left:0;top:0;width:270px;height:100vh;
    background:#1a2332;color:#c8d6e5;overflow-y:auto;z-index:100;
    padding:28px 0 40px;border-right:1px solid rgba(255,255,255,0.06);
  }}
  #sidebar .brand{{
    padding:0 22px 20px;margin-bottom:12px;
    border-bottom:1px solid rgba(255,255,255,0.08);
  }}
  #sidebar .brand h2{{
    font-family:"Microsoft YaHei","PingFang SC",-apple-system,sans-serif;
    font-size:16px;font-weight:700;color:#f0c060;letter-spacing:1px;margin:0;
  }}
  #sidebar .brand p{{
    font-size:10px;color:rgba(255,255,255,0.35);margin-top:4px;line-height:1.5;
  }}
  .toc{{list-style:none;padding:0;margin:0}}
  .toc li{{margin:0}}
  .toc a{{
    display:block;padding:5px 22px;
    font-family:"Microsoft YaHei","PingFang SC",-apple-system,sans-serif;
    color:rgba(255,255,255,0.62);text-decoration:none;
    font-size:12.5px;line-height:1.6;border-left:3px solid transparent;
    transition:color .15s,border-color .15s,background .15s;
  }}
  .toc-l2 a{{padding-left:36px;font-size:11.5px}}
  .toc-l3 a{{padding-left:48px;font-size:11px;color:rgba(255,255,255,0.4)}}
  .toc a:hover,.toc a.active{{
    color:#f0c060;background:rgba(240,192,96,0.06);border-left-color:#f0c060;
  }}

  /* === MAIN CONTENT === */
  #main{{
    margin-left:270px;max-width:900px;padding:60px 64px 100px;
  }}

  /* === HERO / COVER === */
  .report-cover{{
    text-align:center;padding:40px 0 48px;margin-bottom:48px;
    border-bottom:2px solid #e8e8e8;
  }}
  .report-cover h1{{
    font-family:"Microsoft YaHei","PingFang SC",-apple-system,sans-serif;
    font-size:34px;font-weight:800;color:#1a1a2e;letter-spacing:2px;
    line-height:1.3;margin-bottom:12px;border:none;padding:0;
  }}
  .report-cover .subtitle{{
    font-family:"Microsoft YaHei","PingFang SC",-apple-system,sans-serif;
    font-size:16px;color:#6b7c93;font-weight:400;line-height:1.6;
  }}
  .report-cover .meta{{
    margin-top:16px;font-size:13px;color:#a0aec0;
    font-family:"Microsoft YaHei","PingFang SC",-apple-system,sans-serif;
  }}

  /* === HEADINGS === */
  h1{{
    font-family:"Microsoft YaHei","PingFang SC",-apple-system,sans-serif;
    font-size:26px;font-weight:700;color:#1a1a2e;
    margin:52px 0 18px;padding-bottom:10px;
    border-bottom:2px solid #2c5282;line-height:1.35;
  }}
  h1:first-of-type{{margin-top:0}}
  h2{{
    font-family:"Microsoft YaHei","PingFang SC",-apple-system,sans-serif;
    font-size:20px;font-weight:700;color:#2c3e50;
    margin:36px 0 14px;padding-bottom:6px;
    border-bottom:1px solid #e2e8f0;line-height:1.4;
  }}
  h3{{
    font-family:"Microsoft YaHei","PingFang SC",-apple-system,sans-serif;
    font-size:17px;font-weight:700;color:#34495e;
    margin:28px 0 10px;line-height:1.45;
  }}
  h4{{
    font-family:"Microsoft YaHei","PingFang SC",-apple-system,sans-serif;
    font-size:15px;font-weight:700;color:#4a5568;
    margin:20px 0 8px;line-height:1.5;
  }}
  h5,h6{{
    font-family:"Microsoft YaHei","PingFang SC",-apple-system,sans-serif;
    font-size:14px;font-weight:700;color:#555;margin:16px 0 6px;
  }}

  /* === PARAGRAPHS === */
  p{{margin:0 0 14px;line-height:1.88;text-align:justify}}
  p:last-child{{margin-bottom:0}}

  /* === LISTS === */
  ul,ol{{margin:10px 0 16px;padding-left:28px}}
  li{{margin:5px 0;line-height:1.8}}
  li p{{margin:4px 0}}

  /* === TABLES === */
  table{{
    width:100%;border-collapse:collapse;
    margin:20px 0 24px;font-size:13.5px;line-height:1.6;
  }}
  thead{{border-bottom:2px solid #2c5282}}
  th{{
    font-family:"Microsoft YaHei","PingFang SC",-apple-system,sans-serif;
    background:#f0f4f8;color:#2c5282;font-weight:700;
    padding:10px 8px;text-align:center;font-size:12.5px;
    white-space:nowrap;border-bottom:2px solid #cbd5e0;
  }}
  td{{
    padding:8px 8px;text-align:center;
    border-bottom:1px solid #edf2f7;color:#333;
  }}
  tr:nth-child(even) td{{background:#fafbfc}}
  tr:hover td{{background:#f0f7ff}}

  /* === CODE === */
  code{{
    font-family:"Consolas","Source Code Pro","Courier New",monospace;
    background:#f0f0f0;color:#c7254e;
    padding:1px 5px;border-radius:3px;font-size:0.9em;
  }}
  pre{{
    background:#f6f8fa!important;color:#24292e!important;
    padding:18px 20px;border-radius:6px;overflow-x:auto;
    border:1px solid #e1e4e8;margin:16px 0 20px;
    font-size:13px;line-height:1.65;
  }}
  pre code{{
    background:transparent!important;color:#24292e!important;
    padding:0;font-size:inherit;
  }}

  /* === BLOCKQUOTE === */
  blockquote{{
    border-left:4px solid #b87333;margin:18px 0 20px;
    padding:12px 18px;background:#fef9f0;
    color:#5a4a3a;font-style:italic;border-radius:0 4px 4px 0;
  }}
  blockquote p{{margin-bottom:6px;text-align:left}}
  blockquote strong{{font-style:normal;color:#2c5282}}

  /* === HORIZONTAL RULE === */
  hr{{
    border:none;height:1px;background:linear-gradient(90deg,#e2e8f0,transparent);
    margin:48px 0 40px;
  }}

  /* === LINKS === */
  a{{color:#2c5282;text-decoration:none;border-bottom:1px solid rgba(44,82,130,0.2)}}
  a:hover{{color:#1a365d;border-bottom-color:#2c5282}}

  /* === STRONG / EMPHASIS === */
  strong{{color:#1a1a2e;font-weight:700}}
  em{{font-style:italic;color:#555}}

  /* === IMAGES === */
  img{{max-width:100%;height:auto;display:block;margin:16px auto}}

  /* === CHARTS CONTAINER === */
  .chart-container{{margin:24px 0 28px}}

  /* === RESPONSIVE === */
  @media(max-width:900px){{
    #sidebar{{display:none}}
    #main{{margin-left:0;padding:32px 20px 60px}}
    .report-cover h1{{font-size:26px}}
  }}

  /* === PRINT === */
  @media print{{
    #sidebar{{display:none!important}}
    #main{{margin-left:0!important;max-width:100%;padding:0}}
    body{{font-size:11pt;color:#000;background:#fff}}
    h1{{page-break-before:always;font-size:22pt}}
    h1:first-of-type{{page-break-before:avoid}}
    pre,blockquote{{break-inside:avoid}}
    table{{break-inside:avoid;font-size:9pt}}
  }}

  /* === DARK-MODE DEFENSE === */
  html,body,div,p,span,h1,h2,h3,h4,h5,h6,table,td,th,tr,li,ul,ol,blockquote,code,pre,hr,a,strong,em{{
    color-scheme:light only!important;
  }}
</style>
<script>
(function(){{var d=document.documentElement,b=document.body;d.style.setProperty('background','#fdfdfd','important');d.style.setProperty('color','#222','important');d.style.setProperty('color-scheme','light only','important');if(b){{b.style.setProperty('background','#fdfdfd','important');b.style.setProperty('color','#222','important');}}window.addEventListener('DOMContentLoaded',function(){{if(b){{b.style.setProperty('background','#fdfdfd','important');b.style.setProperty('color','#222','important');}}}});}})();
</script>
</head>
<body>
<div id="sidebar">
  <div class="brand">
    <h2>铜供给研究</h2>
    <p>25个文件 &middot; ~44,000行<br>2026年6月21日</p>
  </div>
  {toc_html}
</div>
<div id="main">
<div class="report-cover">
  <h1>全球铜供给深度研究</h1>
  <p class="subtitle">7国深度报告 &middot; 12个跨国专题 &middot; Top 15矿商 &middot; Top 20矿山</p>
  <p class="meta">精修版 v2.1 &middot; 2026年6月21日 &middot; 方法论：因子拆分树 + 三情景推演 + 六段式复盘</p>
</div>
{html_body}
</div>
<script>
(function(){{
  var links=document.querySelectorAll('.toc a'),current=null,active=null;
  function update(){{
    current=null;
    links.forEach(function(a){{
      var id=a.getAttribute('href');if(!id||!id.startsWith('#'))return;
      var el=document.getElementById(id.substring(1));
      if(el&&el.getBoundingClientRect().top<160)current=a;
    }});
    if(current&&current!==active){{
      if(active)active.classList.remove('active');
      current.classList.add('active');active=current;
    }}
  }}
  window.addEventListener('scroll',update,{{passive:true}});
  update();
}})();
</script>
</body>
</html>'''
    
    out_path = os.path.join(BASE, '铜供给研究_完整报告_全文.html')
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f'Report built: {out_path}')
    print(f'Size: {os.path.getsize(out_path):,} bytes')
    print(f'Files: {len([f for f,_ in FILES if os.path.exists(os.path.join(BASE, f))])}/{len(FILES)}')

if __name__ == '__main__':
    build_report()
