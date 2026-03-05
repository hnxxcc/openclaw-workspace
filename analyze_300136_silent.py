#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
静默分析 - 直接保存 JSON
"""

import json
from datetime import datetime
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

# 加载真实数据
with open('300136_sina_kline.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

kline_data = data['kline']
current = data['current']
code = data['code']

# 信号识别
detector = SignalDetector(kline_data)
detector.scan_all_signals()
stage = detector.determine_stage()

# 量价分析
vp_analyzer = VolumePriceAnalyzer(kline_data)
vp_report = vp_analyzer.generate_volume_price_report()
overall = vp_report.get('overall', {})

# 关键位置
recent_high = max(k['high'] for k in kline_data[-20:])
recent_low = min(k['low'] for k in kline_data[-20:])
half_year_high = max(k['high'] for k in kline_data)
half_year_low = min(k['low'] for k in kline_data)

# 策略
if 'Markup' in stage or '拉升' in stage:
    action = '持有/逢低买入'
    position = '70-100%'
elif 'Accumulation' in stage or '吸筹' in stage:
    action = '分批建仓'
    position = '30-50%'
elif 'Distribution' in stage or '派发' in stage:
    action = '减仓/观望'
    position = '0-20%'
else:
    action = '观望/等待'
    position = '20-40%'

# 评分
score = 5
if 'Markup' in stage: score += 2
elif 'Accumulation' in stage: score += 1
elif 'Distribution' in stage: score -= 2
if overall.get('judgment') == '看涨': score += 2
elif overall.get('judgment') == '看跌': score -= 2
if len(detector.signals) >= 3: score += 1
if any(s['type'] == 'SOS' for s in detector.signals): score += 1

final_score = max(0, min(10, score))
rating = '强烈推荐' if final_score >= 8 else '推荐' if final_score >= 6 else '中性' if final_score >= 4 else '谨慎'

# 结果
result = {
    'stock': {'code': code, 'name': current['name']},
    'price': {
        'current': current['price'],
        'change_pct': current['change_pct'],
        'high_today': current['high'],
        'low_today': current['low'],
        'half_year_high': half_year_high,
        'half_year_low': half_year_low
    },
    'wyckoff': {
        'stage': stage,
        'signals': len(detector.signals),
        'signal_types': list(set(s['type'] for s in detector.signals))
    },
    'volume_price': overall,
    'key_levels': {
        'resistance_1': recent_high,
        'resistance_2': recent_high * 1.05,
        'support_1': recent_low,
        'support_2': recent_low * 0.95
    },
    'strategy': {
        'action': action,
        'position': position,
        'stop_loss': recent_low * 0.95,
        'target': recent_high * 1.05
    },
    'score': {'total': final_score, 'rating': rating},
    'data_source': '新浪财经 API (真实数据)',
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
}

with open(f'{code}_威科夫 v3 分析_真实数据.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
