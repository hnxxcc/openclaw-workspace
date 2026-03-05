#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将军 v3.2 生成信维通信可视化图表
"""

import json
import urllib.request
from wyckoff_visualizer import WyckoffVisualizer
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector

code = '300136'
market = 'sz'

# 1. 获取 K 线数据
url = f"http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol={market}{code}&scale=240&ma=no&datalen=60"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
resp = urllib.request.urlopen(req, timeout=10)
kline = json.loads(resp.read().decode('utf-8'))

# 格式化数据
kline_data = []
for k in kline:
    kline_data.append({
        'date': k['day'],
        'open': float(k['open']),
        'close': float(k['close']),
        'high': float(k['high']),
        'low': float(k['low']),
        'volume': float(k['volume']),
        'change_pct': ((float(k['close']) - float(k['open'])) / float(k['open'])) * 100
    })

# 2. 计算技术指标
tech = TechnicalIndicators.calculate_all_indicators(kline_data)

# 3. 识别信号
detector = SignalDetector(kline_data)
detector.scan_all_signals()
signals = detector.signals[-5:]  # 最近 5 个信号

# 4. 关键位置
recent_high = max(k['high'] for k in kline_data[-20:])
recent_low = min(k['low'] for k in kline_data[-20:])
key_levels = {
    'resistance_1': recent_high,
    'support_1': recent_low
}

# 5. 创建可视化器
visualizer = WyckoffVisualizer(kline_data, signals, tech, key_levels)

# 6. 生成图表
print("Generating K-line chart with signals...")
chart1 = visualizer.plot_kline_with_signals(
    title=f'{code} 信维通信 - 将军 v3.2 分析',
    save_path=f'{code}_general_chart.png',
    figsize=(14, 10)
)

print("Generating multi-indicator chart...")
chart2 = visualizer.plot_multi_indicator(
    save_path=f'{code}_multi_indicator.png',
    figsize=(14, 12)
)

print(f'[OK] Charts saved:')
print(f'  {chart1}')
print(f'  {chart2}')
