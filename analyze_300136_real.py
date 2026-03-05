#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基于真实 K 线数据的威科夫 v3.0 分析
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

print("=" * 70)
print("威科夫 v3.0 深度分析 - 信维通信 (300136)")
print("=" * 70)
print(f"分析时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"数据来源：新浪财经 API (真实数据)")
print("=" * 70)

# 1. 基础数据
print("\n[1] 基础数据")
print(f"    股票：{current['name']} ({current['code']})")
print(f"    当前价：{current['price']:.2f}元 ({current['change_pct']:+.2f}%)")
print(f"    最高：{current['high']:.2f}元，最低：{current['low']:.2f}元")
print(f"    成交量：{current['volume']/10000:.1f}万手")
print(f"    K 线数量：{len(kline_data)}条")
print(f"    日期范围：{kline_data[0]['date']} 至 {kline_data[-1]['date']}")

# 计算半年最高/最低
all_highs = [k['high'] for k in kline_data]
all_lows = [k['low'] for k in kline_data]
half_year_high = max(all_highs)
half_year_low = min(all_lows)

print(f"\n    半年最高：{half_year_high:.2f}元")
print(f"    半年最低：{half_year_low:.2f}元")
print(f"    半年涨幅：{((current['price'] - half_year_low) / half_year_low) * 100:+.2f}%")

# 2. 信号识别
print("\n[2] 信号识别")
detector = SignalDetector(kline_data)
detector.scan_all_signals()
stage = detector.determine_stage()

print(f"    威科夫阶段：{stage}")
print(f"    检测信号：{len(detector.signals)}个")

if detector.signals:
    signal_summary = {}
    for s in detector.signals:
        sig_type = s['type']
        signal_summary[sig_type] = signal_summary.get(sig_type, 0) + 1
    
    print(f"\n    信号统计:")
    for sig_type, count in signal_summary.items():
        print(f"      {sig_type}: {count}个")
    
    print(f"\n    最近信号:")
    for s in detector.signals[-5:]:
        print(f"      {s['date']}: {s['type']} @ {s['price']:.2f}元")

# 3. 量价分析
print("\n[3] 量价分析")
vp_analyzer = VolumePriceAnalyzer(kline_data)
vp_report = vp_analyzer.generate_volume_price_report()
overall = vp_report.get('overall', {})

print(f"    综合判断：{overall.get('judgment', 'N/A')}")
print(f"    强度：{overall.get('strength', 'N/A')}")
print(f"    看涨信号：{overall.get('bullish_signals', 0)}个")
print(f"    看跌信号：{overall.get('bearish_signals', 0)}个")

# 4. 关键位置
print("\n[4] 关键位置")
recent_high = max(k['high'] for k in kline_data[-20:])
recent_low = min(k['low'] for k in kline_data[-20:])

print(f"    当前价：{current['price']:.2f}元")
print(f"    阻力 1: {recent_high:.2f}元")
print(f"    阻力 2: {recent_high * 1.05:.2f}元")
print(f"    支撑 1: {recent_low:.2f}元")
print(f"    支撑 2: {recent_low * 0.95:.2f}元")
print(f"    半年高点：{half_year_high:.2f}元")
print(f"    半年低点：{half_year_low:.2f}元")

# 5. 交易策略
print("\n[5] 交易策略")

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

stop_loss = recent_low * 0.95
target = recent_high * 1.05

print(f"    操作：{action}")
print(f"    仓位：{position}")
print(f"    止损：{stop_loss:.2f}元")
print(f"    目标：{target:.2f}元")

# 6. 综合评分
print("\n[6] 综合评估")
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
if any(s['type'] == 'Spring' for s in detector.signals): score += 1

final_score = max(0, min(10, score))
rating = '强烈推荐' if final_score >= 8 else '推荐' if final_score >= 6 else '中性' if final_score >= 4 else '谨慎'

print(f"综合评分：{final_score}/10 - {rating}")

print("\n核心观点:")
print(f"  1. 当前处于{stage}")
print(f"  2. 量价关系：{overall.get('judgment', 'N/A')}")
print(f"  3. 关键位置：支撑{recent_low:.2f}元 / 阻力{recent_high:.2f}元")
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
        'high_today': current['high'],
        'low_today': current['low'],
        'half_year_high': half_year_high,
        'half_year_low': half_year_low
    },
    'wyckoff': {
        'stage': stage,
        'signals': len(detector.signals),
        'signal_details': detector.signals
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
    'score': {
        'total': final_score,
        'rating': rating
    },
    'data_source': '新浪财经 API (真实数据)',
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
}

with open('300136_威科夫 v3 分析_真实数据.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"\n[OK] 分析结果已保存：300136_威科夫 v3 分析_真实数据.json")
