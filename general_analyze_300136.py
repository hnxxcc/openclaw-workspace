#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将军 v3.2 分析信维通信 (300136)
"""

import json
import urllib.request
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer
from sector_analyzer import SectorAnalyzer

code = '300136'
name = '信维通信'

# 1. 数据获取
ds = HighSpeedDataSource()
kline = ds.get_sina_kline_fast(code, 60)
price = ds.get_tencent_price_fast(code)

if not kline or not price:
    print('[FAIL] Data fetch failed')
    exit(1)

# 2. 技术指标
tech = TechnicalIndicators.calculate_all_indicators(kline)

# 3. 威科夫信号
detector = SignalDetector(kline)
detector.scan_all_signals()
stage = detector.determine_stage()

# 4. 量价分析
vp = VolumePriceAnalyzer(kline)
overall = vp.generate_volume_price_report().get('overall', {})

# 5. 板块对比
sector = SectorAnalyzer()
sector_analysis = sector.analyze_sector('天线射频')

# 6. 关键位置
current_price = price['price']
recent_high = max(k['high'] for k in kline[-20:])
recent_low = min(k['low'] for k in kline[-20:])
half_year_high = max(k['high'] for k in kline)
half_year_low = min(k['low'] for k in kline)

# 7. 综合评分
score = tech['summary']['score']
if 'Markup' in stage: score += 10
elif 'Distribution' in stage: score -= 10
if overall.get('judgment') == '看涨': score += 10
elif overall.get('judgment') == '看跌': score -= 10
if sector_analysis['heat_score'] >= 70: score += 5

final_score = min(100, max(0, score))
rating = '强烈推荐' if final_score >= 80 else '推荐' if final_score >= 60 else '中性' if final_score >= 40 else '谨慎'

# 8. 策略
if final_score >= 80:
    action, position = '强烈买入', '80-100%'
elif final_score >= 60:
    action, position = '买入/持有', '60-80%'
elif final_score >= 40:
    action, position = '观望', '30-50%'
else:
    action, position = '卖出/观望', '0-20%'

# 9. 结果
result = {
    'stock': {'code': code, 'name': name},
    'price': {
        'current': current_price,
        'change_pct': price['change_pct'],
        'half_year_high': half_year_high,
        'half_year_low': half_year_low,
        'half_year_change': ((current_price - half_year_low) / half_year_low) * 100
    },
    'technical': tech['summary'],
    'wyckoff': {'stage': stage, 'signals': len(detector.signals)},
    'volume_price': overall,
    'sector': {'name': '天线射频', 'heat': sector_analysis['heat_score'], 'leader': sector_analysis['leader']['name'] if sector_analysis.get('leader') else 'N/A'},
    'key_levels': {'r1': recent_high, 'r2': recent_high*1.05, 's1': recent_low, 's2': recent_low*0.95},
    'strategy': {'action': action, 'position': position, 'stop': recent_low*0.95, 'target': recent_high*1.10},
    'score': {'total': final_score, 'rating': rating},
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
}

with open(f'{code}_将军分析.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f'[OK] {code} analysis saved')
