#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将军 v3.2 生成可视化图表 - 简化版
"""

import json
import urllib.request
import matplotlib.pyplot as plt
from datetime import datetime

code = '300136'
market = 'sz'

# 获取 K 线数据
url = f"http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol={market}{code}&scale=240&ma=no&datalen=60"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
resp = urllib.request.urlopen(req, timeout=10)
kline = json.loads(resp.read().decode('utf-8'))

# 准备数据
dates = [k['day'] for k in kline]
opens = [float(k['open']) for k in kline]
closes = [float(k['close']) for k in kline]
highs = [float(k['high']) for k in kline]
lows = [float(k['low']) for k in kline]
volumes = [float(k['volume']) for k in kline]

# 创建图表
fig, axes = plt.subplots(2, 1, figsize=(14, 8))
fig.suptitle(f'300136 信维通信 - 将军 v3.2 分析\n{datetime.now().strftime("%Y-%m-%d")}', fontsize=16, fontweight='bold')

# 1. K 线图
ax1 = axes[0]
for i in range(len(kline)):
    color = 'red' if closes[i] > opens[i] else 'green'
    ax1.plot([i, i], [opens[i], closes[i]], color=color, linewidth=2)
    ax1.plot([i, i], [lows[i], highs[i]], color=color, linewidth=1)

ax1.set_ylabel('Price (CNY)', fontsize=12)
ax1.grid(True, alpha=0.3)
ax1.set_title('K-Line Chart', fontsize=12)

# 标注当前价
current_price = closes[-1]
ax1.axhline(y=current_price, color='blue', linestyle='--', linewidth=1, alpha=0.5, label=f'Current: {current_price:.2f}')
ax1.legend()

# 2. 成交量图
ax2 = axes[1]
vol_colors = ['red' if closes[i] > opens[i] else 'green' for i in range(len(volumes))]
ax2.bar(range(len(volumes)), volumes, color=vol_colors, alpha=0.7, width=0.8)
ax2.set_ylabel('Volume', fontsize=12)
ax2.set_xlabel('Trading Days', fontsize=12)
ax2.grid(True, alpha=0.3)

plt.tight_layout()

# 保存图片
save_path = f'{code}_general_kline.png'
plt.savefig(save_path, dpi=150, bbox_inches='tight')
plt.close()

print(f'[OK] Chart saved: {save_path}')
print(f'Current price: {current_price:.2f} CNY')
print(f'Data points: {len(kline)} days')
