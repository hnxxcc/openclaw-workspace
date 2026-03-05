#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
双股对比分析 - 烽火通信 vs 信维通信
"""

import json
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

watchlist = [
    {'code': '600498', 'name': '烽火通信'},
    {'code': '300136', 'name': '信维通信'}
]

def analyze(code, name):
    ds = HighSpeedDataSource()
    kline = ds.get_sina_kline_fast(code, 60)
    price = ds.get_tencent_price_fast(code)
    
    if not kline or not price:
        return None
    
    tech = TechnicalIndicators.calculate_all_indicators(kline)
    detector = SignalDetector(kline)
    detector.scan_all_signals()
    stage = detector.determine_stage()
    vp = VolumePriceAnalyzer(kline)
    overall = vp.generate_volume_price_report().get('overall', {})
    
    current = price['price']
    r1 = max(k['high'] for k in kline[-20:])
    s1 = min(k['low'] for k in kline[-20:])
    
    score = tech['summary']['score']
    if 'Markup' in stage: score += 10
    if overall.get('judgment') == '看涨': score += 10
    elif overall.get('judgment') == '看跌': score -= 10
    score = min(100, max(0, score))
    
    action = '买入/持有' if score >= 70 else '观望' if score >= 50 else '卖出/观望'
    position = '70-100%' if score >= 70 else '30-50%' if score >= 50 else '0-20%'
    risk = '低' if score >= 70 else '中' if score >= 50 else '高'
    
    return {
        'name': name, 'code': code, 'price': current, 'change': price['change_pct'],
        'stage': stage, 'tech': tech['summary']['score'], 'vp': overall.get('judgment', 'N/A'),
        'score': score, 'action': action, 'position': position, 'risk': risk,
        'r1': r1, 's1': s1, 'signals': detector.signals[-5:], 'signal_count': len(detector.signals)
    }

# 生成分析
timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
results = []
for s in watchlist:
    r = analyze(s['code'], s['name'])
    if r: results.append(r)

# 生成 Markdown
md = []
md.append("# 双股对比分析报告 - 烽火通信 vs 信维通信\n")
md.append(f"**报告时间**: {timestamp}\n")
md.append("---\n")

md.append("## 📊 综合对比\n")
md.append("| 指标 | 烽火通信 | 信维通信 |")
md.append("|------|----------|----------|")
for r in results:
    if r['code'] == '600498':
        fw = r
    else:
        xw = r

md.append(f"| 代码 | {fw['code']} | {xw['code']} |")
md.append(f"| 名称 | {fw['name']} | {xw['name']} |")
md.append(f"| 现价 | {fw['price']:.2f}元 | {xw['price']:.2f}元 |")
md.append(f"| 涨跌幅 | {fw['change']:+.2f}% | {xw['change']:+.2f}% |")
md.append(f"| 综合评分 | {fw['score']}/100 | {xw['score']}/100 |")
md.append(f"| 威科夫阶段 | {fw['stage'].split()[0]} | {xw['stage'].split()[0]} |")
md.append(f"| 量价关系 | {fw['vp']} | {xw['vp']} |")
md.append(f"| 操作建议 | {fw['action']} | {xw['action']} |")
md.append(f"| 仓位建议 | {fw['position']} | {xw['position']} |")
md.append(f"| 风险等级 | {fw['risk']} | {xw['risk']} |")
md.append(f"| 阻力位 | {fw['r1']:.2f}元 | {xw['r1']:.2f}元 |")
md.append(f"| 支撑位 | {fw['s1']:.2f}元 | {xw['s1']:.2f}元 |")
md.append(f"| 信号数量 | {fw['signal_count']}个 | {xw['signal_count']}个 |")

md.append("\n---\n")

for r in results:
    md.append(f"## 📈 {r['code']} - {r['name']}\n")
    md.append(f"### 实时数据")
    md.append(f"- **当前价**: {r['price']:.2f}元")
    md.append(f"- **涨跌幅**: {r['change']:+.2f}%")
    md.append(f"- **阻力位**: {r['r1']:.2f}元")
    md.append(f"- **支撑位**: {r['s1']:.2f}元\n")
    
    md.append(f"### 威科夫分析")
    md.append(f"**阶段**: {r['stage']}")
    md.append(f"**信号数**: {r['signal_count']}个\n")
    if r['signals']:
        md.append("**最近信号**:")
        for sig in r['signals']:
            sig_type = sig.get('type', 'N/A')
            sig_name = sig.get('name', 'N/A')
            sig_date = sig.get('date', 'N/A')
            md.append(f"- {sig_type}: {sig_name} ({sig_date})")
        md.append("")
    
    md.append(f"### 交易策略")
    md.append(f"- **建议**: {r['action']}")
    md.append(f"- **仓位**: {r['position']}")
    md.append(f"- **风险**: {r['risk']}")
    md.append(f"- **评分**: {r['score']}/100\n")
    md.append("---\n")

md.append("\n## 💡 总结与建议\n")
better = max(results, key=lambda x: x['score'])
worse = min(results, key=lambda x: x['score'])
md.append(f"🟢 **更优标的**: {better['name']} ({better['score']}分)")
md.append(f"   - 建议：{better['action']}，仓位{better['position']}")
md.append(f"\n🔴 **较弱标的**: {worse['name']} ({worse['score']}分)")
md.append(f"   - 建议：{worse['action']}，仓位{worse['position']}")

# 保存
md_fn = f"dual_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
with open(md_fn, 'w', encoding='utf-8') as f:
    f.write('\n'.join(md))

json_fn = f"dual_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(json_fn, 'w', encoding='utf-8') as f:
    json.dump({'timestamp': timestamp, 'stocks': results}, f, ensure_ascii=False, indent=2)

with open('dual_summary.txt', 'w', encoding='utf-8') as f:
    f.write(f"双股分析完成\n")
    f.write(f"Markdown: {md_fn}\n")
    f.write(f"JSON: {json_fn}\n")
    for r in results:
        f.write(f"{r['name']}: {r['price']:.2f} ({r['change']:+.2f}%) | {r['score']}/100 | {r['action']}\n")
