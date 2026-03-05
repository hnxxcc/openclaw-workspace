#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速股票数据获取 - 优化版
使用多个数据源，快速失败，返回可用数据
"""

import sys
import json
import urllib.request
import io
from datetime import datetime

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def get_stock_data_fast(code):
    """快速获取股票数据，多数据源 fallback"""
    
    # 确定市场
    if code.startswith('6'):
        market = 'sh'
    else:
        market = 'sz'
    
    symbol = f"{market}{code}"
    
    # 数据源 1: 新浪
    try:
        req = urllib.request.Request(
            f'http://hq.sinajs.cn/list={symbol}',
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        )
        resp = urllib.request.urlopen(req, timeout=3)
        data = resp.read().decode('gbk')
        if data:
            parts = data.split('"')[1].split(',')
            if len(parts) >= 32:
                return {
                    'source': 'sina',
                    'name': parts[0],
                    'price': float(parts[3]),
                    'change': float(parts[3]) - float(parts[2]),
                    'change_pct': ((float(parts[3]) / float(parts[2])) - 1) * 100,
                    'open': float(parts[1]),
                    'high': float(parts[4]),
                    'low': float(parts[5]),
                    'volume': float(parts[8]),
                    'amount': float(parts[9]),
                    'pre_close': float(parts[2]),
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
    except Exception as e:
        pass
    
    # 数据源 2: 腾讯
    try:
        req = urllib.request.Request(
            f'http://gtimg.cn/realquote/s{symbol}.js',
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        resp = urllib.request.urlopen(req, timeout=3)
        data = resp.read().decode('gbk')
        # 解析腾讯格式
        if 'v_s' in data:
            parts = data.split('~')
            if len(parts) >= 50:
                return {
                    'source': 'tencent',
                    'name': parts[1],
                    'price': float(parts[3]),
                    'change': float(parts[3]) - float(parts[4]),
                    'change_pct': float(parts[32]) if parts[32] else 0,
                    'open': float(parts[5]),
                    'high': float(parts[33]),
                    'low': float(parts[34]),
                    'volume': float(parts[36]),
                    'amount': float(parts[37]) / 10000,
                    'pre_close': float(parts[4]),
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
    except Exception as e:
        pass
    
    return {'error': 'All data sources failed', 'code': code}


def print_fast_analysis(data):
    """快速打印分析"""
    if 'error' in data:
        print(f"[ERROR] Data fetch failed: {data['error']}")
        return
    
    print("=" * 60)
    print(f"{data['name']} - Real-time ({data['timestamp']})")
    print("=" * 60)
    sign = '+' if data['change'] >= 0 else ''
    print(f"Price: {data['price']:.2f} CNY [{sign}{data['change']:.2f} ({sign}{data['change_pct']:.2f}%)]")
    print(f"Open: {data['open']:.2f}  High: {data['high']:.2f}  Low: {data['low']:.2f}")
    print(f"Volume: {data['volume']/10000:.1f}k  Amount: {data['amount']:.1f}k")
    print("=" * 60)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python stock_fast_get.py <code>")
        sys.exit(1)
    
    code = sys.argv[1]
    data = get_stock_data_fast(code)
    print_fast_analysis(data)
    
    # 输出 JSON 供其他脚本使用
    print("\nJSON:")
    print(json.dumps(data, ensure_ascii=False, indent=2))
