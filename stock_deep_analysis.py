#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import requests
import json
import sys
import io

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

stocks = [
    ('1.600498', '烽火通信', 51.55),
    ('0.300136', '信维通信', 76.59),
    ('0.300383', '光环新网', 17.45),
    ('1.601888', '中国中免', 80.58)
]

print('股票深度分析数据 (2026-03-02)\n')
print('=' * 80)

for code, name, current in stocks:
    try:
        # 获取历史 K 线 (日线)
        url = f"http://push2his.eastmoney.com/api/qt/stock/kline/get?secid={code}&klt=101&fqt=1&beg=20260101&end=20260302&fields=f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13,f14,f15,f16,f17,f18,f19,f20,f21,f22,f23,f24,f25"
        resp = requests.get(url, timeout=10)
        data = resp.json()
        
        if data.get('data') and data['data'].get('klines'):
            klines = data['data']['klines']
            recent = klines[-20:] if len(klines) >= 20 else klines
            
            print(f"\n{name} ({code.split('.')[1]}) - 当前价:{current}元")
            print('-' * 60)
            
            # 分析近期走势
            prices = []
            volumes = []
            for k in recent:
                fields = k.split(',')
                date = fields[0]
                close = float(fields[2])
                vol = float(fields[8])
                prices.append(close)
                volumes.append(vol)
            
            # 计算趋势
            if len(prices) >= 5:
                ma5 = sum(prices[-5:]) / 5
                ma10 = sum(prices[-10:]) / 10 if len(prices) >= 10 else ma5
                
                trend = '上涨' if prices[-1] > prices[0] else '下跌'
                vs_ma5 = '站上' if current > ma5 else '跌破'
                vs_ma10 = '站上' if current > ma10 else '跌破'
                
                print(f"  20 日趋势：{trend} ({((prices[-1]/prices[0])-1)*100:+.1f}%)")
                print(f"  MA5: {ma5:.2f}元 - {vs_ma5}")
                print(f"  MA10: {ma10:.2f}元 - {vs_ma10}")
                
                # 成交量分析
                avg_vol = sum(volumes[-10:]) / 10
                today_vol = volumes[-1]
                vol_ratio = today_vol / avg_vol if avg_vol > 0 else 1
                
                print(f"  成交量：{vol_ratio:.2f}倍均量 ({'放量' if vol_ratio > 1.5 else '缩量' if vol_ratio < 0.7 else '平稳'})")
                
                # 威科夫阶段判断
                if current > ma5 and current > ma10 and vol_ratio > 1.5:
                    wyckoff = 'Markup (上涨)'
                    signal = '🟢'
                elif current < ma5 and current < ma10 and vol_ratio > 1.5:
                    wyckoff = 'Markdown (下跌)'
                    signal = '🔴'
                elif abs(current - ma5) / ma5 < 0.05:
                    wyckoff = '吸筹/派发 (横盘)'
                    signal = '🟡'
                else:
                    wyckoff = '过渡阶段'
                    signal = '⚪'
                
                print(f"  威科夫阶段：{signal} {wyckoff}")
            
            print()
    except Exception as e:
        print(f"{name} - 错误:{e}\n")

print('=' * 80)
