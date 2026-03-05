#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
实时威科夫深度分析 - 烽火通信 & 信维通信
2026-03-04 盘中分析
"""

import sys
import json
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

def analyze_stock(code, name):
    ds = HighSpeedDataSource()
    kline = ds.get_sina_kline_fast(code, 60)
    if not kline:
        return None
    price = ds.get_tencent_price_fast(code)
    if not price:
        return None
    tech = TechnicalIndicators.calculate_all_indicators(kline)
    detector = SignalDetector(kline)
    detector.scan_all_signals()
    stage = detector.determine_stage()
    vp = VolumePriceAnalyzer(kline)
    vp_report = vp.generate_volume_price_report()
    highs = [k['high'] for k in kline[-20:]]
    lows = [k['low'] for k in kline[-20:]]
    r1 = max(highs)
    r2 = r1 * 1.05
    s1 = min(lows)
    s2 = s1 * 0.95
    score = tech['summary']['score']
    if 'Markup' in stage: score += 10
    if 'Accumulation' in stage: score += 5
    if 'Distribution' in stage: score -= 15
    if 'Markdown' in stage: score -= 20
    if vp_report.get('overall', {}).get('judgment') == '看涨': score += 10
    elif vp_report.get('overall', {}).get('judgment') == '看跌': score -= 10
    score = min(100, max(0, score))
    return {
        'name': name, 'code': code,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'price': price['price'], 'change_pct': price['change_pct'],
        'change_amt': price.get('change', 0), 'open': price.get('open', 0),
        'high': price.get('high', max(highs)), 'low': price.get('low', min(lows)),
        'volume': price.get('volume', 0), 'amount': price.get('amount', 0),
        'stage': stage, 'tech_score': tech['summary']['score'],
        'vp_judgment': vp_report.get('overall', {}).get('judgment', 'N/A'),
        'vp_trend': vp_report.get('overall', {}).get('trend', 'N/A'),
        'signals': detector.signals, 'score': score,
        'r1': r1, 'r2': r2, 's1': s1, 's2': s2,
        'ma5': tech['ma']['ma5'], 'ma10': tech['ma']['ma10'],
        'ma20': tech['ma']['ma20'], 'rsi': tech['rsi'].get('current', 50),
        'macd': tech['macd'].get('macd', 0), 'kline': kline[-30:]
    }

watchlist = [{'code': '600498', 'name': '烽火通信'}, {'code': '300136', 'name': '信维通信'}]
results = []
output_lines = []

for s in watchlist:
    r = analyze_stock(s['code'], s['name'])
    if r:
        results.append(r)
        output_lines.append(f"OK: {s['name']} score={r['score']}")
    else:
        output_lines.append(f"FAIL: {s['name']}")

fn = f"wyckoff_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(fn, 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

with open('analysis_output.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(output_lines))
    f.write(f"\nSaved to: {fn}")
