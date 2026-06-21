#!/usr/bin/env python
"""Generate inline SVG charts and insert into the full HTML report."""
import re, os

BASE = r"D:\AI工作区_AXI_Model&Agent&Claw\WorkBuddy\铜供给研究"
HTML_PATH = os.path.join(BASE, "铜供给研究_完整报告_全文.html")

def svg_gap_chart():
    """Supply-demand gap bar chart."""
    labels = ['2024','2025E','2026E','2027E','2028E','2029E','2030E','2031E','2032E','2033E','2034E','2035E']
    supply = [2200,2234,2280,2330,2404,2455,2513,2560,2581,2600,2625,2653]
    demand = [2200,2260,2338,2416,2497,2578,2660,2745,2830,2918,3008,3100]
    n = len(labels)
    W, H = 900, 420
    padL, padR, padT, padB = 70, 30, 30, 60
    cw = (W - padL - padR) / n
    maxV = 3200
    scale = (H - padT - padB) / maxV
    
    bars = []
    for i in range(n):
        x = padL + i * cw
        sh = supply[i] * scale
        dh = demand[i] * scale
        sy = H - padB - sh
        dy = H - padB - dh
        # Supply bar
        bars.append(f'<rect x="{x+4:.1f}" y="{sy:.1f}" width="{cw*0.4:.1f}" height="{sh:.1f}" fill="#2196F3" rx="1"/>')
        # Demand bar
        bars.append(f'<rect x="{x+cw*0.44:.1f}" y="{dy:.1f}" width="{cw*0.4:.1f}" height="{dh:.1f}" fill="#FF5722" fill-opacity="0.7" rx="1"/>')
        # Label
        bars.append(f'<text x="{x+cw/2:.1f}" y="{H-padB+16}" text-anchor="middle" font-size="9" fill="#555" font-family="Microsoft YaHei,sans-serif">{labels[i]}</text>')
    
    # Grid lines
    for v in range(2000, 3300, 200):
        y = H - padB - v * scale
        bars.append(f'<line x1="{padL}" y1="{y:.1f}" x2="{W-padR}" y2="{y:.1f}" stroke="#eee" stroke-width="0.5"/>')
        bars.append(f'<text x="{padL-6}" y="{y+4:.1f}" text-anchor="end" font-size="9" fill="#999" font-family="Microsoft YaHei,sans-serif">{v}</text>')
    
    # Legend
    bars.append(f'<rect x="{padL}" y="16" width="14" height="14" fill="#2196F3" rx="2"/>')
    bars.append(f'<text x="{padL+20}" y="27" font-size="12" fill="#333" font-family="Microsoft YaHei,sans-serif">矿山供给(BASE)</text>')
    bars.append(f'<rect x="{padL+180}" y="16" width="14" height="14" fill="#FF5722" fill-opacity="0.7" rx="2"/>')
    bars.append(f'<text x="{padL+200}" y="27" font-size="12" fill="#333" font-family="Microsoft YaHei,sans-serif">精炼需求(BASE)</text>')
    
    return f'''<div style="margin:16px 0;background:#fafcfd;border-radius:8px;border:1px solid #e0e4e8;padding:16px">
  <h3 style="text-align:center;color:#2c5282;margin:0 0 4px 0;font-size:17px">全球铜矿供给 vs 精炼需求（BASE基准情景，万吨）</h3>
  <p style="text-align:center;color:#888;margin:0 0 12px 0;font-size:12px">蓝=供给 橙=需求 · 2035E需求3,100万吨 vs 供给2,653万吨 → 缺口约450万吨</p>
  <svg viewBox="0 0 {W} {H}" style="width:100%;max-width:900px;display:block;margin:0 auto">
    <style>.bar-label{{font-family:"Microsoft YaHei","PingFang SC",sans-serif}}</style>
    {''.join(bars)}
  </svg>
</div>'''


def svg_cost_curve():
    """C1 cost curve chart."""
    mines = [
        (5, 0.80, 'Kamoa-Kakula', '刚果金'),
        (10, 1.10, 'TFM', '刚果金'),
        (20, 1.35, 'Grasberg(扣金)', '印尼'),
        (30, 1.55, 'Collahuasi', '智利'),
        (40, 1.75, 'Escondida', '智利'),
        (50, 2.00, 'Cerro Verde', '秘鲁'),
        (60, 2.20, 'Los Pelambres', '智利'),
        (70, 2.45, 'Morenci', '美国'),
        (80, 2.70, 'Bingham', '美国'),
        (90, 3.10, '驱龙铜矿', '中国'),
        (95, 3.50, '小型矿山', '中国'),
    ]
    
    W, H = 900, 420
    padL, padR, padT, padB = 70, 30, 30, 60
    scaleX = (W - padL - padR) / 100
    scaleY = (H - padT - padB) / 4.5
    
    elements = []
    
    # C1 curve (smoothed)
    pts_c1 = []
    for pct in range(0, 101):
        if pct <= 5: v = 0.75 + pct/5*0.05
        elif pct <= 10: v = 0.80 + (pct-5)/5*0.30
        elif pct <= 20: v = 1.10 + (pct-10)/10*0.25
        elif pct <= 30: v = 1.35 + (pct-20)/10*0.20
        elif pct <= 40: v = 1.55 + (pct-30)/10*0.20
        elif pct <= 50: v = 1.75 + (pct-40)/10*0.25
        elif pct <= 60: v = 2.00 + (pct-50)/10*0.20
        elif pct <= 70: v = 2.20 + (pct-60)/10*0.25
        elif pct <= 80: v = 2.45 + (pct-70)/10*0.25
        elif pct <= 90: v = 2.70 + (pct-80)/10*0.40
        elif pct <= 95: v = 3.10 + (pct-90)/5*0.40
        else: v = 3.50 + (pct-95)/5*0.50
        x = padL + pct * scaleX
        y = H - padB - v * scaleY
        pts_c1.append(f'{x:.1f},{y:.1f}')
    
    # AISC curve
    pts_aisc = []
    for pct in range(0, 101):
        if pct <= 5: v = 0.75 + pct/5*0.05 + 0.70
        elif pct <= 10: v = 0.80 + (pct-5)/5*0.30 + 0.70
        elif pct <= 20: v = 1.10 + (pct-10)/10*0.25 + 0.70
        elif pct <= 30: v = 1.35 + (pct-20)/10*0.20 + 0.70
        elif pct <= 40: v = 1.55 + (pct-30)/10*0.20 + 0.70
        elif pct <= 50: v = 1.75 + (pct-40)/10*0.25 + 0.70
        elif pct <= 60: v = 2.00 + (pct-50)/10*0.20 + 0.70
        elif pct <= 70: v = 2.20 + (pct-60)/10*0.25 + 0.70
        elif pct <= 80: v = 2.45 + (pct-70)/10*0.25 + 0.70
        elif pct <= 90: v = 2.70 + (pct-80)/10*0.40 + 0.70
        elif pct <= 95: v = 3.10 + (pct-90)/5*0.40 + 0.70
        else: v = 3.50 + (pct-95)/5*0.50 + 0.70
        x = padL + pct * scaleX
        y = H - padB - v * scaleY
        pts_aisc.append(f'{x:.1f},{y:.1f}')
    
    elements.append(f'<polyline points="{" ".join(pts_c1)}" fill="none" stroke="#2196F3" stroke-width="2.5" stroke-linejoin="round"/>')
    elements.append(f'<polyline points="{" ".join(pts_aisc)}" fill="none" stroke="#FF9800" stroke-width="2" stroke-dasharray="8,4" stroke-linejoin="round"/>')
    
    # LME price line
    lme_y = H - padB - 4.20 * scaleY
    elements.append(f'<line x1="{padL}" y1="{lme_y:.1f}" x2="{W-padR}" y2="{lme_y:.1f}" stroke="#E53935" stroke-width="2" stroke-dasharray="6,3"/>')
    elements.append(f'<text x="{W-padR-6}" y="{lme_y-8:.1f}" text-anchor="end" font-size="11" fill="#E53935" font-weight="bold" font-family="Microsoft YaHei,sans-serif">LME均价 $4.20/lb</text>')
    
    # Mine points and labels
    for pct, c1, name, country in mines:
        x = padL + pct * scaleX
        y = H - padB - c1 * scaleY
        elements.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#2196F3" stroke="#fff" stroke-width="1.5"/>')
        tx = x + (12 if pct < 60 else -12)
        ty = y + (16 if pct < 30 else -12)
        anchor = 'start' if pct < 60 else 'end'
        elements.append(f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" font-size="10" fill="#333" font-family="Microsoft YaHei,sans-serif">{name}</text>')
        elements.append(f'<text x="{tx:.1f}" y="{ty+14:.1f}" text-anchor="{anchor}" font-size="9" fill="#888" font-family="Microsoft YaHei,sans-serif">{country} ${c1:.2f}/lb</text>')
    
    # Grid
    for v in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]:
        y = H - padB - v * scaleY
        elements.append(f'<line x1="{padL}" y1="{y:.1f}" x2="{W-padR}" y2="{y:.1f}" stroke="#eee" stroke-width="0.5"/>')
        elements.append(f'<text x="{padL-6}" y="{y+4:.1f}" text-anchor="end" font-size="9" fill="#999" font-family="Microsoft YaHei,sans-serif">${v:.1f}</text>')
    
    for p in [0, 20, 40, 60, 80, 100]:
        x = padL + p * scaleX
        elements.append(f'<text x="{x:.1f}" y="{H-padB+16}" text-anchor="middle" font-size="9" fill="#555" font-family="Microsoft YaHei,sans-serif">{p}%</text>')
    
    # Profit/loss zones
    elements.append(f'<rect x="{padL}" y="{padT}" width="{W-padL-padR}" height="{lme_y-padT:.1f}" fill="rgba(76,175,80,0.05)"/>')
    elements.append(f'<text x="{padL+8}" y="{padT+20}" font-size="11" fill="#4CAF50" font-style="italic" font-family="Microsoft YaHei,sans-serif">盈利区 (C1 &lt; 铜价)</text>')
    elements.append(f'<text x="{padL+8}" y="{lme_y+20:.1f}" font-size="11" fill="#E53935" font-style="italic" font-family="Microsoft YaHei,sans-serif">亏损区 (C1 &gt; 铜价)</text>')
    
    return f'''<div style="margin:16px 0;background:#fafcfd;border-radius:8px;border:1px solid #e0e4e8;padding:16px">
  <h3 style="text-align:center;color:#2c5282;margin:0 0 4px 0;font-size:17px">全球铜矿C1现金成本累积曲线（2025年）</h3>
  <p style="text-align:center;color:#888;margin:0 0 12px 0;font-size:12px">横轴=累积产量百分比 · 纵轴=C1成本$/lb · 虚线=LME均价$4.20</p>
  <svg viewBox="0 0 {W} {H}" style="width:100%;max-width:900px;display:block;margin:0 auto">
    {''.join(elements)}
  </svg>
</div>'''


def svg_country_bars():
    """Seven-country production comparison."""
    countries = ['智利', '秘鲁', '刚果金', '中国', '美国', '印尼', '巴拿马']
    prod_2024 = [550, 273, 330, 170, 110, 78, 0]
    prod_2030 = [570, 300, 435, 200, 135, 100, 8]
    
    W, H = 800, 360
    padL, padR, padT, padB = 80, 30, 40, 80
    n = len(countries)
    gW = (W - padL - padR) / (n * 2 + n * 0.5)
    barW = gW * 0.8
    
    elements = []
    maxV = 600
    scale = (H - padT - padB) / maxV
    
    for i, country in enumerate(countries):
        cx = padL + i * (2*gW + gW*0.5) + gW*0.1
        # 2024 bar
        h24 = prod_2024[i] * scale
        elements.append(f'<rect x="{cx:.1f}" y="{H-padB-h24:.1f}" width="{barW:.1f}" height="{h24:.1f}" fill="#90CAF9" rx="2"/>')
        # 2030 bar
        h30 = prod_2030[i] * scale
        elements.append(f'<rect x="{cx+barW:.1f}" y="{H-padB-h30:.1f}" width="{barW:.1f}" height="{h30:.1f}" fill="#1976D2" rx="2"/>')
        # Country label
        elements.append(f'<text x="{cx+barW:.1f}" y="{H-padB+16}" text-anchor="middle" font-size="11" fill="#333" font-weight="bold" font-family="Microsoft YaHei,sans-serif">{country}</text>')
        # Value labels
        elements.append(f'<text x="{cx+barW/2:.1f}" y="{H-padB-h24-5:.1f}" text-anchor="middle" font-size="9" fill="#555" font-family="Microsoft YaHei,sans-serif">{prod_2024[i]}</text>')
        if prod_2030[i] > 20:
            elements.append(f'<text x="{cx+barW*1.5:.1f}" y="{H-padB-h30-5:.1f}" text-anchor="middle" font-size="9" fill="#1976D2" font-weight="bold" font-family="Microsoft YaHei,sans-serif">{prod_2030[i]}</text>')
    
    # Legend
    elements.append(f'<rect x="{padL}" y="14" width="12" height="12" fill="#90CAF9" rx="2"/>')
    elements.append(f'<text x="{padL+18}" y="24" font-size="11" fill="#555" font-family="Microsoft YaHei,sans-serif">2024实际</text>')
    elements.append(f'<rect x="{padL+120}" y="14" width="12" height="12" fill="#1976D2" rx="2"/>')
    elements.append(f'<text x="{padL+138}" y="24" font-size="11" fill="#555" font-family="Microsoft YaHei,sans-serif">2030E BASE</text>')
    
    # Grid
    for v in [0, 100, 200, 300, 400, 500]:
        y = H - padB - v * scale
        elements.append(f'<line x1="{padL}" y1="{y:.1f}" x2="{W-padR}" y2="{y:.1f}" stroke="#eee" stroke-width="0.5"/>')
        elements.append(f'<text x="{padL-6}" y="{y+4:.1f}" text-anchor="end" font-size="9" fill="#999" font-family="Microsoft YaHei,sans-serif">{v}万t</text>')
    
    return f'''<div style="margin:16px 0;background:#fafcfd;border-radius:8px;border:1px solid #e0e4e8;padding:16px">
  <h3 style="text-align:center;color:#2c5282;margin:0 0 4px 0;font-size:17px">七国铜矿产量对比（2024实际 vs 2030E BASE）</h3>
  <p style="text-align:center;color:#888;margin:0 0 12px 0;font-size:12px">浅蓝=2024实际 · 深蓝=2030基准预估 · 刚果金增量最大(+105万吨)</p>
  <svg viewBox="0 0 {W} {H}" style="width:100%;max-width:800px;display:block;margin:0 auto">
    {''.join(elements)}
  </svg>
</div>'''


def insert_charts():
    """Insert SVG charts at landmark headings in the HTML (main content only)."""
    with open(HTML_PATH, 'r', encoding='utf-8') as f:
        html = f.read()

    # Split HTML: only search for headings inside #main content area
    main_start = html.find('<div id="main">')
    if main_start < 0:
        print('ERROR: Cannot find #main div')
        return

    prefix = html[:main_start]
    main_content = html[main_start:]

    # Find the end of main (before closing body scripts)
    main_end = main_content.rfind('</div>\n<script>')
    if main_end < 0:
        main_end = len(main_content)
    main_body = main_content[:main_end]
    suffix = main_content[main_end:]

    charts_to_insert = [
        (svg_gap_chart, '供给缺口图'),
        (svg_cost_curve, '成本曲线图'),
        (svg_country_bars, '七国产量图'),
    ]

    # Find H1/H2 headings ONLY in main_body (not sidebar)
    headings = re.findall(r'<(h[12])[^>]*>(.+?)</h[12]>', main_body)

    # Skip the cover page H1 (contains "深度研究")
    def _is_cover(h_text):
        return '深度研究' in h_text

    inserted = set()
    for chart_gen, label in charts_to_insert:
        for tag, text in headings:
            if _is_cover(text):
                continue
            if label == '供给缺口图' and ('供给' in text or '供需' in text):
                pass
            elif label == '成本曲线图' and ('成本' in text or 'C1' in text or '曲线' in text):
                pass
            elif label == '七国产量图' and ('七国' in text or '横向对比' in text):
                pass
            else:
                continue

            pattern = '<' + tag + '[^>]*>' + re.escape(text) + '</' + tag + '>'
            if re.search(pattern, main_body):
                chart_html = chart_gen()
                main_body = re.sub(pattern, lambda m: m.group(0) + '\n' + chart_html, main_body, count=1)
                inserted.add(label)
                print(f'  [{label}] inserted after: <{tag}>{text}</{tag}>')
                break

    missing = [l for g, l in charts_to_insert if l not in inserted]
    if missing:
        print(f'  WARNING: {len(missing)} charts not inserted: {missing}')
        # Fallback: insert missing charts after the report cover
        for chart_gen, label in charts_to_insert:
            if label in missing:
                cover_end = main_body.find('</div>', main_body.find('report-cover'))
                if cover_end > 0:
                    chart_html = chart_gen()
                    main_body = main_body[:cover_end+6] + '\n' + chart_html + main_body[cover_end+6:]
                    print(f'  [{label}] fallback: inserted after cover')
                    inserted.add(label)

    # Reassemble
    html = prefix + main_body + suffix

    with open(HTML_PATH, 'w', encoding='utf-8') as f:
        f.write(html)

    svg_count = html.count('<svg')
    print(f'  Charts: {svg_count} SVGs, {os.path.getsize(HTML_PATH):,} bytes')


if __name__ == '__main__':
    if not os.path.exists(HTML_PATH):
        print('ERROR: Build report first (build_report.py)')
        exit(1)
    insert_charts()
