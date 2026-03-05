#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
静默分析润泽科技 - 直接保存 JSON
"""

import json
import urllib.request
from datetime import datetime
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

code = '300442'

# 获取 K 线
url = f"http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol=sz{code}&scale=240&ma=no&datalen=60"
kline_data = []
try:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    resp = urllib.request.urlopen(req, timeout=10)
    raw_kline = json.loads(resp.read().decode('utf-8'))
    # 转换格式，添加 change_pct
    for k in raw_kline:
        kline_data.append({
            'date': k['day'],
            'open': float(k['open']),
            'close': float(k['close']),
            'high': float(k['high']),
            'low': float(k['low']),
            'volume': float(k['volume']),
            'change_pct': ((float(k['close']) - float(k['open'])) / float(k['open'])) * 100
        })
except Exception as e:
    print(f"K 线获取失败：{e}")
    pass

# 获取实时价格
url2 = f"http://qt.gtimg.cn/q=sz{code}"
current = {'name': '润泽科技', 'code': code, 'price': 0, 'change_pct': 0}
try:
    req2 = urllib.request.Request(url2, headers={'User-Agent': 'Mozilla/5.0'})
    resp2 = urllib.request.urlopen(req2, timeout=5)
    parts = resp2.read().decode('gbk').split('~')
    current = {
        'name': parts[1],
        'code': parts[2],
        'price': float(parts[3]),
        'change_pct': float(parts[32]) if parts[32] else 0
    }
except:
    pass

# 分析
if kline_data:
    detector = SignalDetector(kline_data)
    detector.scan_all_signals()
    stage = detector.determine_stage()
    vp = VolumePriceAnalyzer(kline_data)
    overall = vp.generate_volume_price_report().get('overall', {})
    recent_high = max(k['high'] for k in kline_data[-20:])
    recent_low = min(k['low'] for k in kline_data[-20:])
    half_year_high = max(k['high'] for k in kline_data)
    half_year_low = min(k['low'] for k in kline_data)
else:
    stage = 'Unknown'
    detector = type('obj', (object,), {'signals': []})()
    overall = {}
    recent_high = recent_low = half_year_high = half_year_low = 0

# 策略
action = '持有/逢低买入' if 'Markup' in stage else '分批建仓' if 'Accumulation' in stage else '观望/等待'
position = '70-100%' if 'Markup' in stage else '30-50%' if 'Accumulation' in stage else '20-40%'

# 评分
score = 5 + (2 if 'Markup' in stage else 1 if 'Accumulation' in stage else 0)
score += 2 if overall.get('judgment') == '看涨' else -2 if overall.get('judgment') == '看跌' else 0
score += 1 if len(detector.signals) >= 3 else 0
final_score = max(0, min(10, score))
rating = '强烈推荐' if final_score >= 8 else '推荐' if final_score >= 6 else '中性' if final_score >= 4 else '谨慎'

# 结果
result = {
    'stock': {'code': code, 'name': current['name']},
    'price': {
        'current': current['price'],
        'change_pct': current['change_pct'],
        'half_year_high': half_year_high,
        'half_year_low': half_year_low
    },
    'wyckoff': {
        'stage': stage,
        'signals': len(detector.signals),
        'signal_types': list(set(s['type'] for s in detector.signals)) if detector.signals else []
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

with open(f'{code}_威科夫 v3 分析.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
