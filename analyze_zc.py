#!/usr/bin/env python3
import sys
import json
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

code = '002471'
name = '中超控股'

ds = HighSpeedDataSource()
kline = ds.get_sina_kline_fast(code, 60)
price = ds.get_tencent_price_fast(code)

if not kline or not price:
    with open('zc_output.txt', 'w', encoding='utf-8') as f:
        f.write("FAIL")
    sys.exit(0)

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

result = {
    'name': name, 'code': code,
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'price': price['price'], 'change_pct': price['change_pct'],
    'open': price.get('open', 0), 'high': price.get('high', max(highs)),
    'low': price.get('low', min(lows)), 'volume': price.get('volume', 0),
    'stage': stage, 'tech_score': tech['summary']['score'],
    'vp_judgment': vp_report.get('overall', {}).get('judgment', 'N/A'),
    'signals': detector.signals, 'score': score, 'action': action, 'position': position,
    'r1': max(highs), 's1': min(lows),
    'ma5': tech['ma']['ma5'], 'ma10': tech['ma']['ma10'], 'ma20': tech['ma']['ma20'],
    'rsi': tech['rsi'].get('current', 50),
    'kline': kline[-30:]
}

fn = f"zc_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(fn, 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

with open('zc_output.txt', 'w', encoding='utf-8') as f:
    f.write(f"OK:{fn}")
