#!/usr/bin/env python3
from high_speed_data_source import HighSpeedDataSource

ds = HighSpeedDataSource()

# 测试 K 线数据
print("=== K 线数据测试 ===")
for code in ['300136', '600498', '002471']:
    k = ds.get_sina_kline_fast(code, 60)
    if k:
        print(f"{code}: {len(k)} 条，最新收盘价 {k[-1]['close']}")
    else:
        print(f"{code}: K 线数据获取失败")

# 测试实时价格
print("\n=== 实时价格测试 ===")
for code in ['300136', '600498', '002471']:
    p = ds.get_tencent_price_fast(code)
    if p:
        print(f"{code}: {p['price']} 元 ({p['change_pct']:+.2f}%)")
    else:
        print(f"{code}: 价格获取失败")
