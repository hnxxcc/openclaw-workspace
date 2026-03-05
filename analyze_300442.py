#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
威科夫 v3.0 分析润泽科技 (300442) - 真实数据
"""

import json
import urllib.request
from datetime import datetime
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

# 股票代码
code = '300442'
name = '润泽科技'

print("=" * 70)
print(f"威科夫 v3.0 深度分析 - {name} ({code})")
print("=" * 70)
print(f"数据来源：新浪财经 API (真实数据)")
print("=" * 70)

# 1. 获取 K 线数据
print("\n[1] 获取 K 线数据...")
market = 'sz'
url = f"http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol={market}{code}&scale=240&ma=no&datalen=60"

try:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    resp = urllib.request.urlopen(req, timeout=10)
    kline_data = json.loads(resp.read().decode('utf-8'))
    print(f"[OK] 成功获取 {len(kline_data)} 条 K 线")
    print(f"[OK] 日期范围：{kline_data[0]['day']} 至 {kline_data[-1]['day']}")
except Exception as e:
    print(f"[FAIL] 获取 K 线失败：{e}")
    kline_data = []

# 2. 获取实时价格
print("\n[2] 获取实时价格...")
url2 = f"http://qt.gtimg.cn/q={market}{code}"

try:
    req2 = urllib.request.Request(url2, headers={'User-Agent': 'Mozilla/5.0'})
    resp2 = urllib.request.urlopen(req2, timeout=5)
    text = resp2.read().decode('gbk')
    parts = text.split('~')
    current = {
        'name': parts[1],
        'code': parts[2],
        'price': float(parts[3]),
        'change_pct': float(parts[32]) if parts[32] else 0,
        'high': float(parts[33]) if parts[33] else 0,
        'low': float(parts[34]) if parts[34] else 0,
        'volume': float(parts[36]) if parts[36] else 0
    }
    print(f"[OK] {current['name']} - {current['price']:.2f}元 ({current['change_pct']:+.2f}%)")
except Exception as e:
    print(f"[FAIL] 获取价格失败：{e}")
    current = {'name': name, 'code': code, 'price': 0, 'change_pct': 0}

# 3. 信号识别
print("\n[3] 信号识别...")
if kline_data:
    detector = SignalDetector(kline_data)
    detector.scan_all_signals()
    stage = detector.determine_stage()
    print(f"[OK] 威科夫阶段：{stage}")
    print(f"[OK] 检测信号：{len(detector.signals)}个")
    
    if detector.signals:
        signal_types = list(set(s['type'] for s in detector.signals))
        print(f"[OK] 信号类型：{', '.join(signal_types)}")
else:
    stage = 'Unknown'
    detector = type('obj', (object,), {'signals': []})()

# 4. 量价分析
print("\n[4] 量价分析...")
if kline_data:
    vp_analyzer = VolumePriceAnalyzer(kline_data)
    vp_report = vp_analyzer.generate_volume_price_report()
    overall = vp_report.get('overall', {})
    print(f"[OK] 综合判断：{overall.get('judgment', 'N/A')}")
    print(f"[OK] 强度：{overall.get('strength', 'N/A')}")
else:
    overall = {'judgment': 'N/A', 'strength': 'N/A', 'bullish_signals': 0, 'bearish_signals': 0}

# 5. 关键位置
print("\n[5] 关键位置...")
if kline_data:
    recent_high = max(k['high'] for k in kline_data[-20:])
    recent_low = min(k['low'] for k in kline_data[-20:])
    half_year_high = max(k['high'] for k in kline_data)
    half_year_low = min(k['low'] for k in kline_data)
    print(f"[OK] 当前价：{current['price']:.2f}元")
    print(f"[OK] 阻力 1: {recent_high:.2f}元")
    print(f"[OK] 支撑 1: {recent_low:.2f}元")
    print(f"[OK] 半年最高：{half_year_high:.2f}元")
    print(f"[OK] 半年最低：{half_year_low:.2f}元")
else:
    recent_high = recent_low = half_year_high = half_year_low = 0

# 6. 交易策略
print("\n[6] 交易策略...")
if 'Markup' in stage or '拉升' in stage:
    action = '持有/逢低买入'
    position = '70-100%'
elif 'Accumulation' in stage or '吸筹' in stage:
    action = '分批建仓'
    position = '30-50%'
else:
    action = '观望/等待'
    position = '20-40%'

stop_loss = recent_low * 0.95 if recent_low else 0
target = recent_high * 1.05 if recent_high else 0

print(f"[OK] 操作：{action}")
print(f"[OK] 仓位：{position}")
print(f"[OK] 止损：{stop_loss:.2f}元")
print(f"[OK] 目标：{target:.2f}元")

# 7. 综合评分
print("\n[7] 综合评估...")
print("=" * 70)

score = 5
if 'Markup' in stage: score += 2
elif 'Accumulation' in stage: score += 1
elif 'Distribution' in stage: score -= 2

if overall.get('judgment') == '看涨':
    score += 2
    if overall.get('strength') == '强': score += 2
    elif overall.get('strength') == '中': score += 1
elif overall.get('judgment') == '看跌': score -= 2

if len(detector.signals) >= 3: score += 1
if any(s['type'] == 'SOS' for s in detector.signals): score += 1

final_score = max(0, min(10, score))
rating = '强烈推荐' if final_score >= 8 else '推荐' if final_score >= 6 else '中性' if final_score >= 4 else '谨慎'

print(f"综合评分：{final_score}/10 - {rating}")

print("\n核心观点:")
print(f"  1. 当前处于{stage}")
print(f"  2. 量价关系：{overall.get('judgment', 'N/A')}")
print(f"  3. 关键位置：支撑{recent_low:.2f}元 / 阻力{recent_high:.2f}元")
if kline_data:
    print(f"  4. 半年表现：{((current['price'] - half_year_low) / half_year_low) * 100:+.2f}%")

print("\n操作建议:")
print(f"  建议：{action}，仓位{position}")
print(f"  止损：{stop_loss:.2f}元")
print(f"  目标：{target:.2f}元")

print("=" * 70)

# 保存结果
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
        'stop_loss': stop_loss,
        'target': target
    },
    'score': {'total': final_score, 'rating': rating},
    'data_source': '新浪财经 API (真实数据)',
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
}

with open(f'{code}_威科夫 v3 分析.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"\n[OK] 分析结果已保存：{code}_威科夫 v3 分析.json")
