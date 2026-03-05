#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试量价分析集成
"""

from volume_price_analysis import VolumePriceAnalyzer
import random
import json

# 生成模拟 K 线
random.seed(42)
kline_data = []
base_price = 78.43
base_volume = 100000

for i in range(60):
    change = random.uniform(-0.03, 0.03)
    open_price = base_price * (1 + change)
    close_price = open_price * (1 + random.uniform(-0.02, 0.02))
    
    # 最近放量
    if i > 50:
        volume = base_volume * random.uniform(1.2, 1.8)
    else:
        volume = base_volume * random.uniform(0.8, 1.2)
    
    kline_data.append({
        'date': f'2026-0{i//30:02d}-{i%30+1:02d}',
        'open': open_price,
        'close': close_price,
        'high': max(open_price, close_price) * 1.02,
        'low': min(open_price, close_price) * 0.98,
        'volume': volume,
        'change_pct': ((close_price - open_price) / open_price) * 100
    })
    
    base_price = close_price

# 量价分析
analyzer = VolumePriceAnalyzer(kline_data)
report = analyzer.generate_volume_price_report()

print("=" * 70)
print("📊 量价深度分析 - 信维通信 (示例)")
print("=" * 70)

vp = report['volume_trend']
print(f"\n成交量趋势：{vp['trend']} ({vp['strength']})")
print(f"量比：{vp['volume_ratio']:.2f}")

pt = report['price_trend']
print(f"价格趋势：{pt['trend']}")
print(f"20 日涨跌：{pt['change_20d']:+.2f}%")

div = report['divergence']
print(f"量价背离：{div['divergence']}")

mf = report['main_force']
print(f"主力行为：{mf['behavior']} ({mf['confidence']})")

overall = report['overall']
print(f"\n综合判断：{overall['judgment']} ({overall['strength']})")
print(f"看涨信号：{overall['bullish_signals']}个")
print(f"看跌信号：{overall['bearish_signals']}个")

print("\n" + "=" * 70)

# 保存
with open('test_volume_price.json', 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

print("\n✅ 测试成功！报告已保存")
