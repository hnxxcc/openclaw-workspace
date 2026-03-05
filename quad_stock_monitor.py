#!/usr/bin/env python3
import sys
import json
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

watchlist = [
    {'code': '300136', 'name': '信维通信'},
    {'code': '600498', 'name': '烽火通信'},
    {'code': '000988', 'name': '华工科技'},
    {'code': '601888', 'name': '中国中免'}
]

ds = HighSpeedDataSource()
results = []

for s in watchlist:
    code = s['code']
    name = s['name']
    
    kline = ds.get_sina_kline_fast(code, 60)
    price = ds.get_tencent_price_fast(code)
    
    if not kline or not price:
        results.append({'name': name, 'code': code, 'status': 'FAIL'})
        continue
    
    tech = TechnicalIndicators.calculate_all_indicators(kline)
    detector = SignalDetector(kline)
    detector.scan_all_signals()
    stage = detector.determine_stage()
    vp = VolumePriceAnalyzer(kline)
    vp_report = vp.generate_volume_price_report()
    
    highs = [k['high'] for k in kline[-20:]]
    lows = [k['low'] for k in kline[-20:]]
    
    score = tech['summary']['score']
    if 'Markup' in stage: score += 10
    if 'Accumulation' in stage: score += 5
    if 'Distribution' in stage: score -= 15
    if 'Markdown' in stage: score -= 20
    if vp_report.get('overall', {}).get('judgment') == '看涨': score += 10
    elif vp_report.get('overall', {}).get('judgment') == '看跌': score -= 10
    score = min(100, max(0, score))
    
    action = '买入/持有' if score >= 70 else '观望' if score >= 50 else '卖出/观望'
    position = '70-100%' if score >= 70 else '30-50%' if score >= 50 else '0-20%'
    
    results.append({
        'name': name, 'code': code,
        'price': price['price'], 'change_pct': price['change_pct'],
        'volume': price.get('volume', 0),
        'stage': stage, 'tech_score': tech['summary']['score'],
        'vp_judgment': vp_report.get('overall', {}).get('judgment', 'N/A'),
        'score': score, 'action': action, 'position': position,
        'r1': max(highs), 's1': min(lows),
        'ma5': tech['ma']['ma5'], 'rsi': tech['rsi'].get('current', 50),
        'signals': len(detector.signals)
    })

timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
report = {'timestamp': timestamp, 'stocks': results}

fn = f"quad_monitor_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(fn, 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

output_lines = [f"⏰ 四股监控报告 ({timestamp})", "=" * 70]
for r in results:
    if r.get('status') == 'FAIL':
        output_lines.append(f"❌ {r['name']}: 数据获取失败")
    else:
        emoji = "🟢" if r['score'] >= 70 else "🟡" if r['score'] >= 50 else "🔴"
        output_lines.append(f"{emoji} {r['name']}: {r['price']:.2f}元 ({r['change_pct']:+.2f}%) | {r['score']}/100 | {r['stage'].split()[0]} | {r['action']}")
output_lines.extend(["=" * 70, f"数据文件：{fn}"])

with open('quad_monitor_latest.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(output_lines))

with open('quad_output.txt', 'w', encoding='utf-8') as f:
    f.write("OK")
