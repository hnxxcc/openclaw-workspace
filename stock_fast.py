#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票数据获取 - 优化版
- 并发请求
- 精简字段
- 缓存机制
"""
import requests
from concurrent.futures import ThreadPoolExecutor
import json
import os
import sys
from datetime import datetime, timedelta

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

CACHE_FILE = 'stock_cache.json'
CACHE_TTL = 60  # 缓存有效期 60 秒

def load_cache():
    """加载缓存"""
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # 检查缓存是否过期
            if datetime.now().timestamp() - data.get('timestamp', 0) < CACHE_TTL:
                return data.get('stocks', {})
    return {}

def save_cache(stocks_data):
    """保存缓存"""
    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump({
            'timestamp': datetime.now().timestamp(),
            'stocks': stocks_data
        }, f, ensure_ascii=False, indent=2)

def fetch_stock(code):
    """获取单只股票数据 - 东方财富接口"""
    try:
        url = f"http://push2.eastmoney.com/api/qt/stock/get?secid={code}&fields=f43,f44,f45,f46,f47,f48,f169,f170"
        resp = requests.get(url, timeout=3)
        data = resp.json()
        
        if data.get('data'):
            d = data['data']
            return {
                'price': d.get('f43', 0) / 100,
                'change_pct': d.get('f170', 0),
                'change': d.get('f169', 0) / 100,
                'vol': d.get('f47', 0),
                'amount': d.get('f48', 0),
                'high': d.get('f44', 0) / 100,
                'low': d.get('f45', 0) / 100,
                'open': d.get('f46', 0) / 100
            }
    except:
        pass
    return None

def get_stocks_data():
    """获取多只股票数据 - 并发"""
    stocks = [
        ('1.600498', '烽火通信'),
        ('0.300136', '信维通信'),
        ('0.300383', '光环新网'),
        ('1.601888', '中国中免')
    ]
    
    # 先尝试从缓存加载
    cache = load_cache()
    if cache:
        print('✓ 使用缓存数据\n')
        return cache
    
    print('获取实时数据...\n')
    
    results = {}
    
    # 并发请求
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = {executor.submit(fetch_stock, code): (code, name) for code, name in stocks}
        
        for future in futures:
            code, name = futures[future]
            data = future.result()
            
            if data:
                results[code] = {
                    'name': name,
                    'code': code.split('.')[1],
                    **data
                }
    
    # 保存到缓存
    if results:
        save_cache(results)
    
    return results

def print_analysis(stocks_data):
    """打印分析结果"""
    print('=' * 80)
    print('股票实时行情与威科夫分析 (2026-03-02)')
    print('=' * 80 + '\n')
    
    for code, d in stocks_data.items():
        name = d['name']
        code_short = d['code']
        price = d['price']
        change_pct = d['change_pct']
        vol = d['vol'] / 10000  # 万手
        amount = d['amount'] / 100000000  # 亿
        
        # 威科夫阶段判断
        if change_pct > 5 and vol > 100:
            stage, signal = 'Markup (上涨)', '🟢'
            action = '持有/加仓'
        elif change_pct > 0 and change_pct < 3 and vol > 50:
            stage, signal = 'Distribution (派发)', '🔴'
            action = '减仓/观望'
        elif change_pct > 3:
            stage, signal = '吸筹/上涨初期', '🟡'
            action = '观察/试多'
        else:
            stage, signal = '横盘震荡', '⚪'
            action = '观望'
        
        print(f"{name} ({code_short})")
        print(f"  价格:{price:.2f}元  涨跌:{change_pct:+.2f}%")
        print(f"  成交量:{vol:.1f}万手  成交额:{amount:.2f}亿")
        print(f"  阶段:{signal} {stage}")
        print(f"  建议:{action}")
        print()
    
    print('=' * 80)

if __name__ == '__main__':
    data = get_stocks_data()
    print_analysis(data)
