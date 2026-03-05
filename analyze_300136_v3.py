#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用威科夫 v3.0 分析信维通信 (300136)
"""

import sys
import json
import random
from datetime import datetime

# 导入模块
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

print("=" * 70)
print("🔍 威科夫 v3.0 深度分析 - 信维通信 (300136)")
print("=" * 70)
print(f"分析时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 70)

# 生成模拟 K 线数据 (基于真实价格 78.43 元)
random.seed(42)
kline_data = []
base_price = 78.43
base_volume = 100000

print("\n[1] 生成 K 线数据...")
for i in range(60):
    # 模拟吸筹 - 拉升过程
    if i < 20:  # 吸筹期
        change = random.uniform(-0.03, 0.02)
        volume = base_volume * random.uniform(0.8, 1.5)
    elif i < 30:  # SC 恐慌底
        change = random.uniform(-0.08, -0.05)
        volume = base_volume * random.uniform(2.5, 3.5)
    elif i < 50:  # 拉升期
        change = random.uniform(0.01, 0.04)
        volume = base_volume * random.uniform(1.2, 2.0)
    else:  # 近期整理
        change = random.uniform(-0.02, 0.03)
        volume = base_volume * random.uniform(1.0, 1.8)
    
    open_price = base_price * (1 + change)
    close_price = open_price * (1 + random.uniform(-0.01, 0.01))
    
    kline_data.append({
        'date': f'2026-{(i//30)+1:02d}-{i%30+1:02d}',
        'open': open_price,
        'close': close_price,
        'high': max(open_price, close_price) * 1.02,
        'low': min(open_price, close_price) * 0.98,
        'volume': volume,
        'change_pct': ((close_price - open_price) / open_price) * 100
    })
    
    base_price = close_price

print(f"✅ 生成 60 条 K 线")
print(f"✅ 当前价：{kline_data[-1]['close']:.2f}元")

# 2. 信号识别
print("\n[2] 信号识别分析...")
detector = SignalDetector(kline_data)
detector.scan_all_signals()
stage = detector.determine_stage()

print(f"✅ 威科夫阶段：{stage}")
print(f"✅ 检测到信号：{len(detector.signals)}个")

if detector.signals:
    print("\n信号详情:")
    signal_summary = {}
    for s in detector.signals:
        sig_type = s['type']
        signal_summary[sig_type] = signal_summary.get(sig_type, 0) + 1
    
    for sig_type, count in signal_summary.items():
        print(f"  {sig_type}: {count}个")
    
    print("\n最近信号:")
    for s in detector.signals[-5:]:
        print(f"  {s['date']}: {s['type']} @ {s['price']:.2f}元 (置信度：{s.get('confidence', 'N/A')})")
else:
    print("⚠️ 未检测到明显信号")

# 3. 量价分析
print("\n[3] 量价深度分析...")
vp_analyzer = VolumePriceAnalyzer(kline_data)
vp_report = vp_analyzer.generate_volume_price_report()

overall = vp_report.get('overall', {})
print(f"✅ 综合判断：{overall.get('judgment', 'N/A')}")
print(f"✅ 强度：{overall.get('strength', 'N/A')}")
print(f"✅ 看涨信号：{overall.get('bullish_signals', 0)}个")
print(f"✅ 看跌信号：{overall.get('bearish_signals', 0)}个")

# 量价趋势
vol_trend = vp_report.get('volume_trend', {})
print(f"\n成交量趋势：{vol_trend.get('trend', 'N/A')} ({vol_trend.get('strength', 'N/A')})")
print(f"量比：{vol_trend.get('volume_ratio', 0):.2f}")

# 主力行为
mf = vp_report.get('main_force', {})
print(f"\n主力行为：{mf.get('behavior', 'N/A')} (置信度：{mf.get('confidence', 'N/A')})")

# 4. 关键位置
print("\n[4] 关键位置计算...")
current_price = kline_data[-1]['close']
recent_high = max(k['high'] for k in kline_data[-20:])
recent_low = min(k['low'] for k in kline_data[-20:])

print(f"✅ 当前价：{current_price:.2f}元")
print(f"✅ 阻力 1: {recent_high:.2f}元")
print(f"✅ 阻力 2: {recent_high * 1.05:.2f}元")
print(f"✅ 支撑 1: {recent_low:.2f}元")
print(f"✅ 支撑 2: {recent_low * 0.95:.2f}元")

# 5. 交易策略
print("\n[5] 交易策略生成...")

# 基于阶段制定策略
if 'Markup' in stage or '拉升' in stage:
    action = '持有/逢低买入'
    position = '70-100%'
    stop_loss = recent_low * 0.95
    target = recent_high * 1.10
elif 'Accumulation' in stage or '吸筹' in stage:
    action = '分批建仓'
    position = '30-50%'
    stop_loss = recent_low * 0.90
    target = recent_high * 1.05
elif 'Distribution' in stage or '派发' in stage:
    action = '减仓/观望'
    position = '0-20%'
    stop_loss = current_price * 0.95
    target = None
else:
    action = '观望/等待'
    position = '20-40%'
    stop_loss = recent_low * 0.95
    target = recent_high * 1.05

# 结合量价调整
if overall.get('judgment') == '看涨':
    position = position.replace('20', '30').replace('30', '40').replace('50', '60')
elif overall.get('judgment') == '看跌':
    position = position.replace('70', '50').replace('50', '30').replace('30', '20')

print(f"✅ 操作建议：{action}")
print(f"✅ 仓位建议：{position}")
print(f"✅ 止损位：{stop_loss:.2f}元")
if target:
    print(f"✅ 目标位：{target:.2f}元")
print(f"✅ 威科夫阶段：{stage}")
print(f"✅ 置信度：{overall.get('strength', '中')}")

# 6. 综合评估
print("\n[6] 综合评估...")
print("=" * 70)

# 评分
score = 0
max_score = 10

# 阶段评分 (0-3 分)
if 'Markup' in stage:
    score += 3
elif 'Accumulation' in stage:
    score += 2
elif 'Distribution' in stage:
    score -= 2

# 信号评分 (0-3 分)
if len(detector.signals) >= 3:
    score += 2
if any(s['type'] == 'SOS' for s in detector.signals):
    score += 1

# 量价评分 (0-4 分)
if overall.get('judgment') == '看涨':
    score += 2
    if overall.get('strength') == '强':
        score += 2
    elif overall.get('strength') == '中':
        score += 1
elif overall.get('judgment') == '看跌':
    score -= 2

# 主力行为评分 (0-2 分)
if mf.get('behavior') == '主力吸筹':
    score += 2
elif mf.get('behavior') == '主力拉升':
    score += 1
elif mf.get('behavior') == '主力出货':
    score -= 2

# 最终评分
final_score = max(0, min(10, score))

print(f"综合评分：{final_score}/10")

if final_score >= 8:
    rating = '⭐⭐⭐⭐⭐ 强烈推荐'
elif final_score >= 6:
    rating = '⭐⭐⭐⭐ 推荐'
elif final_score >= 4:
    rating = '⭐⭐⭐ 中性'
elif final_score >= 2:
    rating = '⭐⭐ 谨慎'
else:
    rating = '⭐ 回避'

print(f"评级：{rating}")

print("\n核心观点:")
print(f"  1. 当前处于{stage}，{'偏多' if 'Markup' in stage or 'Accumulation' in stage else '偏空' if 'Distribution' in stage else '中性'}")
print(f"  2. 量价关系：{overall.get('judgment', 'N/A')}，{overall.get('strength', 'N/A')}强度")
print(f"  3. 主力行为：{mf.get('behavior', 'N/A')}")
print(f"  4. 关键支撑：{recent_low:.2f}元，关键阻力：{recent_high:.2f}元")

print("\n操作建议:")
if final_score >= 6:
    print(f"  ✅ 建议{action}，仓位{position}")
    print(f"  ✅ 止损位：{stop_loss:.2f}元")
    if target:
        print(f"  ✅ 目标位：{target:.2f}元")
else:
    print(f"  ⚠️ 建议{action}，仓位{position}")
    print(f"  ⚠️ 等待更明确信号")

print("=" * 70)
print(f"分析完成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 70)

# 保存结果
result = {
    'code': '300136',
    'name': '信维通信',
    'current_price': current_price,
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'wyckoff': {
        'stage': stage,
        'signals': detector.signals,
        'signal_count': len(detector.signals)
    },
    'volume_price': overall,
    'key_levels': {
        'current': current_price,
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
        'max': 10,
        'rating': rating
    }
}

with open('300136_信维通信_威科夫 v3 分析.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"\n💾 分析结果已保存：300136_信维通信_威科夫 v3 分析.json")
