#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import requests
import sys
import io

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

stocks = [
    ('1.600498', '烽火通信'),
    ('0.300136', '信维通信'),
    ('0.300383', '光环新网'),
    ('1.601888', '中国中免')
]

print('股票实时行情 (2026-03-02)\n')

for code, name in stocks:
    try:
        url = f"http://push2.eastmoney.com/api/qt/stock/get?secid={code}&fields=f43,f44,f45,f46,f47,f48,f50,f51,f52,f53,f54,f55,f56,f57,f58,f169,f170"
        resp = requests.get(url, timeout=5)
        data = resp.json()
        
        if data.get('data'):
            d = data['data']
            price = d.get('f43', 0) / 100
            change_pct = d.get('f170', 0)
            change = d.get('f169', 0) / 100
            vol = d.get('f47', 0)
            amount = d.get('f48', 0)
            high = d.get('f44', 0) / 100
            low = d.get('f45', 0) / 100
            open_p = d.get('f46', 0) / 100
            prev_close = d.get('f60', 0) / 100 if d.get('f60') else 0
            
            print(f"{name} ({code.split('.')[1]})")
            print(f"  最新价:{price:.2f}元  涨跌:{change_pct:.2f}% ({change:+.2f}元)")
            print(f"  成交量:{vol/10000:.1f}万手  成交额:{amount/100000000:.2f}亿")
            print(f"  最高:{high:.2f}  最低:{low:.2f}  今开:{open_p:.2f}  昨收:{prev_close:.2f}")
            print()
    except Exception as e:
        print(f"{name} - 错误:{e}\n")
