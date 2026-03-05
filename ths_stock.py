#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import requests
import sys
import io

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

stocks = [
    ('sh600498', '烽火通信'),
    ('sz300136', '信维通信'),
    ('sz300383', '光环新网'),
    ('sh601888', '中国中免')
]

print('股票实时行情 (2026-03-02)\n')

for code, name in stocks:
    try:
        url = f"http://hq.sinajs.cn/list={code}"
        resp = requests.get(url, timeout=3)
        resp.encoding = 'gbk'
        text = resp.text
        
        if text:
            data = text.split('"')[1].split(',')
            if len(data) >= 32:
                open_p = float(data[1])
                close = float(data[2])
                high = float(data[3])
                low = float(data[4])
                vol = int(data[8])
                amount = float(data[9])
                prev_close = float(data[3])
                change = ((close - prev_close) / prev_close * 100) if prev_close > 0 else 0
                
                print(f'{name} ({code[2:]})')
                print(f'  最新价:{close:.2f}元  涨跌:{change:+.2f}%')
                print(f'  成交量:{vol/100:.0f}手  成交额:{amount/10000:.1f}万')
                print(f'  最高:{high:.2f}  最低:{low:.2f}  今开:{open_p:.2f}')
                print()
    except Exception as e:
        print(f'{name} - 错误:{e}\n')
