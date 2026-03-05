#!/usr/bin/env python3
import sys
import json
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource

sys.stdout.reconfigure(encoding='utf-8')

code = '300136'
ds = HighSpeedDataSource()
kline = ds.get_sina_kline_fast(code, 60)

if not kline:
    print("获取失败")
    sys.exit(1)

print("=== 信维通信 (300136) K 线走势 ===")
print(f"数据条数：{len(kline)}")
print(f"\n最近 15 个交易日:")
print("-" * 70)
print(f"{'日期':<12} {'开盘':<8} {'收盘':<8} {'最高':<8} {'最低':<8} {'涨跌幅':<10} {'成交量':<12}")
print("-" * 70)

for k in kline[-15:]:
    print(f"{k['date']:<12} {k['open']:<8.2f} {k['close']:<8.2f} {k['high']:<8.2f} {k['low']:<8.2f} {k['change_pct']:>7.2f}% {k['volume']/10000:<10.1f}万")

print("-" * 70)
print(f"\n关键价位:")
print(f"最高价：{max(k['high'] for k in kline)} 元")
print(f"最低价：{min(k['low'] for k in kline)} 元")
print(f"当前价：{kline[-1]['close']} 元")
print(f"20 日最高：{max(k['high'] for k in kline[-20:])} 元")
print(f"20 日最低：{min(k['low'] for k in kline[-20:])} 元")
