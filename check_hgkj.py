#!/usr/bin/env python3
import sys
from high_speed_data_source import HighSpeedDataSource

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

ds = HighSpeedDataSource()
code = '000988'
name = '华工科技'

print(f"=== {name} ({code}) 数据检查 ===")

# 获取 K 线
k = ds.get_sina_kline_fast(code, 60)
if k:
    print(f"\nK 线数据 (最后 5 条):")
    for item in k[-5:]:
        print(f"  {item['date']}: 收={item['close']:.2f} 高={item['high']:.2f} 低={item['low']:.2f} 涨={item['change_pct']:+.2f}%")
    
    print(f"\n最新 K 线：{k[-1]['date']} 收盘价={k[-1]['close']:.2f}元")
else:
    print("K 线获取失败")

# 获取实时价格
p = ds.get_tencent_price_fast(code)
if p:
    print(f"实时价格：{p['price']:.2f}元 ({p['change_pct']:+.2f}%)")
else:
    print("实时价格获取失败")
