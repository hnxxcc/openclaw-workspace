#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查阻力位数据来源
"""

import json
import urllib.request

code = '300136'
market = 'sz'

# 获取 K 线数据
url = f"http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol={market}{code}&scale=240&ma=no&datalen=60"

req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
resp = urllib.request.urlopen(req, timeout=10)
kline = json.loads(resp.read().decode('utf-8'))

print(f"检查 {code} 阻力位数据")
print("=" * 70)

# 计算不同周期的最高点
high_20 = max(k['high'] for k in kline[-20:])
high_60 = max(k['high'] for k in kline)
current = kline[-1]['close']

print(f"\n当前价：{current:.2f}元")
print(f"\n阻力位计算:")
print(f"  近 20 日最高：{high_20:.2f}元")
print(f"  近 60 日最高：{high_60:.2f}元")
print(f"  阻力 1 (20 日高*1.05): {high_20*1.05:.2f}元")
print(f"  阻力 2 (20 日高*1.10): {high_20*1.10:.2f}元")

print(f"\n详细数据:")
print(f"  半年最高：{high_60:.2f}元")
print(f"  半年最低：{min(k['low'] for k in kline):.2f}元")

# 找出最近 20 日的最高点日期
for i, k in enumerate(kline[-20:], start=len(kline)-20):
    if k['high'] == high_20:
        print(f"\n  20 日高点日期：{k['day']} ({k['high']:.2f}元)")
        break

print("=" * 70)
