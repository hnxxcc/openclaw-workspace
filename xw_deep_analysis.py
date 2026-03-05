#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
信维通信 (300136) 深度分析
2026-03-04 盘中分析
"""

import sys
import json
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

sys.stdout.reconfigure(encoding='utf-8')

ds = HighSpeedDataSource()
kline = ds.get_sina_kline_fast('300136', 60)
price = ds.get_tencent_price_fast('300136')

if not kline or not price:
    print("数据获取失败")
    sys.exit(1)

tech = TechnicalIndicators.calculate_all_indicators(kline)
detector = SignalDetector(kline)
detector.scan_all_signals()
stage = detector.determine_stage()
vp = VolumePriceAnalyzer(kline)
vp_report = vp.generate_volume_price_report()

highs = [k['high'] for k in kline[-20:]]
lows = [k['low'] for k in kline[-20:]]

result = {
    'name': '信维通信',
    'code': '300136',
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'price': price['price'],
    'change_pct': price['change_pct'],
    'stage': stage,
    'tech_score': tech['summary']['score'],
    'vp_judgment': vp_report.get('overall', {}).get('judgment', 'N/A'),
    'signals': detector.signals,
    'r1': max(highs),
    's1': min(lows),
    'ma5': tech['ma']['ma5'],
    'ma10': tech['ma']['ma10'],
    'ma20': tech['ma']['ma20'],
    'rsi': tech['rsi'].get('current', 50),
    'macd': tech['macd'].get('macd', 0),
    'kline': kline[-30:]
}

with open('xw_analysis_{}.json'.format(datetime.now().strftime('%Y%m%d_%H%M%S')), 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print("OK")
