#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票数据获取 - 多数据源 Fallback 方案
使用 API 接口获取实时股价数据
"""

import requests
import json
from datetime import datetime

STOCKS = [
    {"name": "信维通信", "code": "300136", "market": "sz"},
    {"name": "烽火通信", "code": "600498", "market": "sh"},
    {"name": "华工科技", "code": "000988", "market": "sz"},
    {"name": "中国中免", "code": "601888", "market": "sh"},
]

def get_from_eastmoney(code, market):
    """东方财富 API"""
    try:
        symbol = f"{market}{code}"
        url = f"https://push2.eastmoney.com/api/qt/stock/get?secid={symbol}&fields=f43,f44,f45,f46,f47,f48,f117,f118,f119,f120,f121,f122,f12,f13,f14"
        resp = requests.get(url, timeout=5)
        data = resp.json()
        if data.get("data"):
            d = data["data"]
            return {
                "name": d.get("f14", ""),
                "price": d.get("f43", 0) / 100,
                "change": d.get("f119", 0) / 100,
                "change_pct": d.get("f120", 0) / 100,
                "volume": d.get("f47", 0),
                "amount": d.get("f48", 0),
                "high": d.get("f44", 0) / 100,
                "low": d.get("f45", 0) / 100,
                "open": d.get("f46", 0) / 100,
                "prev_close": d.get("f121", 0) / 100,
            }
    except Exception as e:
        print(f"  东方财富失败：{e}")
    return None

def get_from_tencent(code, market):
    """腾讯财经 API"""
    try:
        symbol = f"{market}{code}"
        url = f"http://qt.gtimg.cn/q={symbol}"
        resp = requests.get(url, timeout=5)
        resp.encoding = 'gbk'
        lines = resp.text.strip().split('\n')
        if lines:
            parts = lines[0].split('~')
            if len(parts) > 50:
                return {
                    "name": parts[1],
                    "price": float(parts[3]),
                    "change": float(parts[4]),
                    "change_pct": float(parts[5]),
                    "high": float(parts[33]),
                    "low": float(parts[34]),
                    "open": float(parts[36]),
                    "prev_close": float(parts[37]),
                    "volume": float(parts[43]) * 100,
                    "amount": float(parts[46]) * 10000,
                }
    except Exception as e:
        print(f"  腾讯财经失败：{e}")
    return None

def get_from_sina(code, market):
    """新浪财经 API"""
    try:
        symbol = f"{market}{code}"
        url = f"http://hq.sinajs.cn/list={symbol}"
        resp = requests.get(url, timeout=5)
        resp.encoding = 'gbk'
        text = resp.text
        if '=' in text:
            parts = text.split('=')[1].strip('"').split(',')
            if len(parts) > 30:
                return {
                    "name": parts[0],
                    "price": float(parts[3]),
                    "change": float(parts[3]) - float(parts[2]),
                    "change_pct": float(parts[3]) / float(parts[2]) * 100 - 100 if float(parts[2]) else 0,
                    "high": float(parts[4]),
                    "low": float(parts[5]),
                    "open": float(parts[1]),
                    "prev_close": float(parts[2]),
                    "volume": float(parts[8]),
                    "amount": float(parts[9]),
                }
    except Exception as e:
        print(f"  新浪财经失败：{e}")
    return None

def get_stock_data(code, market):
    """多数据源 fallback 获取股票数据"""
    sources = [
        ("东方财富", lambda: get_from_eastmoney(code, market)),
        ("腾讯财经", lambda: get_from_tencent(code, market)),
        ("新浪财经", lambda: get_from_sina(code, market)),
    ]
    
    for name, func in sources:
        print(f"  尝试 {name}...", end=" ")
        data = func()
        if data:
            print("成功 [OK]")
            return data
        print("失败 [FAIL]")
    
    return None

def main():
    results = []
    for stock in STOCKS:
        print(f"\n获取 {stock['name']} ({stock['code']}) 数据...")
        data = get_stock_data(stock["code"], stock["market"])
        if data:
            data["code"] = stock["code"]
            results.append(data)
            print(f"  [OK] 价格：{data['price']:.2f}, 涨跌幅：{data['change_pct']:.2f}%")
        else:
            print(f"  [FAIL] 所有数据源失败")
            results.append({"name": stock["name"], "code": stock["code"], "error": "数据获取失败"})
    
    output = {
        "timestamp": datetime.now().isoformat(),
        "stocks": results
    }
    
    with open("stock_realtime_data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    print(f"\n数据已保存到 stock_realtime_data.json")
    return output

if __name__ == "__main__":
    main()
