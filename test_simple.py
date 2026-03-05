#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版数据源测试
"""

import json
import urllib.request
from datetime import datetime

code = '300442'
market = 'sz'

print("=" * 70)
print(f"数据源验证测试 - {code} 润泽科技")
print("=" * 70)
print(f"测试时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# 1. 腾讯财经 (基准)
print("\n[1] 腾讯财经 (基准)")
url1 = f"http://qt.gtimg.cn/q={market}{code}"
try:
    resp1 = urllib.request.urlopen(urllib.request.Request(url1, headers={'User-Agent':'Mozilla/5.0'}), timeout=5)
    parts = resp1.read().decode('gbk').split('~')
    tencent_price = float(parts[3])
    print(f"[OK] 价格：{tencent_price:.2f}元")
except Exception as e:
    print(f"[FAIL] {e}")
    tencent_price = 0

# 2. 新浪财经
print("\n[2] 新浪财经")
url2 = f"http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol={market}{code}&scale=240&ma=no&datalen=5"
try:
    resp2 = urllib.request.urlopen(urllib.request.Request(url2, headers={'User-Agent':'Mozilla/5.0'}), timeout=10)
    data2 = json.loads(resp2.read().decode('utf-8'))
    sina_price = float(data2[-1]['close']) if data2 else 0
    deviation = ((sina_price - tencent_price) / tencent_price) * 100 if tencent_price and sina_price else 0
    print(f"[OK] 最新价：{sina_price:.2f}元")
    print(f"[OK] 偏差：{deviation:+.3f}% {'✅ 准确' if abs(deviation)<0.5 else '⚠️ 偏差大'}")
except Exception as e:
    print(f"[FAIL] {e}")

# 3. 网易财经
print("\n[3] 网易财经")
url3 = f"http://api.money.126.net/data/feed/{market}{code},money.api.del?callback=callback"
try:
    resp3 = urllib.request.urlopen(urllib.request.Request(url3, headers={'User-Agent':'Mozilla/5.0'}), timeout=10)
    text3 = resp3.read().decode('utf-8')
    if text3.startswith('callback('):
        text3 = text3[9:-1]
    data3 = json.loads(text3)
    if data3 and 'data' in data3:
        prices = [float(k['close']) for k in data3['data'].values() if k.get('close')]
        netease_price = prices[-1] if prices else 0
        deviation = ((netease_price - tencent_price) / tencent_price) * 100 if tencent_price and netease_price else 0
        print(f"[OK] 最新价：{netease_price:.2f}元")
        print(f"[OK] 偏差：{deviation:+.3f}% {'✅ 准确' if abs(deviation)<0.5 else '⚠️ 偏差大'}")
except Exception as e:
    print(f"[FAIL] {e}")

# 4. 东方财富
print("\n[4] 东方财富")
secid = f"0.{code}"
url4 = f"http://push2.eastmoney.com/api/qt/stock/get?secid={secid}&fields=f43,f44,f45,f46,f47,f48,f169,f170"
try:
    resp4 = urllib.request.urlopen(urllib.request.Request(url4, headers={'User-Agent':'Mozilla/5.0'}), timeout=5)
    data4 = json.loads(resp4.read().decode('utf-8'))
    em_price = data4['data']['f43'] / 100 if data4.get('data') else 0
    deviation = ((em_price - tencent_price) / tencent_price) * 100 if tencent_price and em_price else 0
    print(f"[OK] 价格：{em_price:.2f}元")
    print(f"[OK] 偏差：{deviation:+.3f}% {'✅ 准确' if abs(deviation)<0.5 else '⚠️ 偏差大'}")
except Exception as e:
    print(f"[FAIL] {e}")

print("\n" + "=" * 70)
print("[OK] 测试完成")
print("=" * 70)
