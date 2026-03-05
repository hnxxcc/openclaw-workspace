#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
威科夫 v3.0 集成测试
"""

from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer
import random
import json

print("=" * 70)
print("🔍 威科夫 v3.0 集成测试")
print("=" * 70)

# 生成模拟 K 线
random.seed(42)
kline_data = []
base_price = 78.43
base_volume = 100000

for i in range(60):
    if i < 20:  # 吸筹
        change = random.uniform(-0.03, 0.02)
        volume = base_volume * random.uniform(0.8, 1.5)
    elif i < 30:  # SC
        change = random.uniform(-0.08, -0.05)
        volume = base_volume * random.uniform(2.5, 3.5)
    else:  # 拉升
        change = random.uniform(0.01, 0.04)
        volume = base_volume * random.uniform(1.2, 2.0)
    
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

print(f"\n✅ 生成 {len(kline_data)} 条 K 线")

# 1. 信号识别
print("\n[1] 信号识别...")
detector = SignalDetector(kline_data)
detector.scan_all_signals()
stage = detector.determine_stage()
print(f"✅ 阶段：{stage}")
print(f"✅ 信号数：{len(detector.signals)}")
if detector.signals:
    for s in detector.signals[-3:]:
        print(f"   - {s['type']} @ {s['price']:.2f}元")

# 2. 量价分析
print("\n[2] 量价分析...")
vp_analyzer = VolumePriceAnalyzer(kline_data)
vp_report = vp_analyzer.generate_volume_price_report()
overall = vp_report.get('overall', {})
print(f"✅ 综合判断：{overall.get('judgment', 'N/A')} ({overall.get('strength', 'N/A')})")
print(f"✅ 看涨信号：{overall.get('bullish_signals', 0)}个")
print(f"✅ 看跌信号：{overall.get('bearish_signals', 0)}个")

# 3. 关键位置
print("\n[3] 关键位置...")
current_price = kline_data[-1]['close']
recent_high = max(k['high'] for k in kline_data[-20:])
recent_low = min(k['low'] for k in kline_data[-20:])
print(f"✅ 当前价：{current_price:.2f}元")
print(f"✅ 阻力：{recent_high:.2f}元 / {recent_high*1.05:.2f}元")
print(f"✅ 支撑：{recent_low:.2f}元 / {recent_low*0.95:.2f}元")

# 4. 交易策略
print("\n[4] 交易策略...")
if 'Markup' in stage or '拉升' in stage:
    action = '持有/逢低买入'
    position = '70-100%'
elif 'Accumulation' in stage:
    action = '分批建仓'
    position = '30-50%'
else:
    action = '观望/等待'
    position = '20-40%'

print(f"✅ 操作：{action}")
print(f"✅ 仓位：{position}")
print(f"✅ 止损：{recent_low*0.95:.2f}元")
print(f"✅ 目标：{recent_high*1.05:.2f}元")

print("\n" + "=" * 70)
print("✅ 威科夫 v3.0 集成测试成功！")
print("=" * 70)

# 保存结果
result = {
    'stage': stage,
    'signals': detector.signals,
    'volume_price': overall,
    'levels': {
        'current': current_price,
        'resistance': recent_high,
        'support': recent_low
    },
    'strategy': {
        'action': action,
        'position': position
    }
}

with open('wyckoff_v3_test.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print("\n💾 结果已保存：wyckoff_v3_test.json")
