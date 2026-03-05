#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票数据获取 - 东方财富 API 优化版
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
    """东方财富 API - 优化版"""
    try:
        symbol = f"{market}.{code}"
        # 使用更完整的字段
        url = f"https://push2.eastmoney.com/api/qt/stock/get?secid={symbol}&fields=f43,f44,f45,f46,f47,f48,f117,f118,f119,f120,f121,f122,f12,f13,f14,f57,f58,f59,f60,f61,f62,f15,f16,f17"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Referer": "https://quote.eastmoney.com/"
        }
        resp = requests.get(url, headers=headers, timeout=10)
        data = resp.json()
        
        if data.get("data"):
            d = data["data"]
            price = d.get("f43", 0) / 100 if d.get("f43") else 0
            prev_close = d.get("f121", 0) / 100 if d.get("f121") else 0
            change = d.get("f119", 0) / 100 if d.get("f119") else 0
            change_pct = d.get("f120", 0) / 100 if d.get("f120") else 0
            
            return {
                "name": d.get("f14", ""),
                "code": code,
                "price": price,
                "change": change,
                "change_pct": change_pct,
                "volume": d.get("f47", 0),  # 手
                "amount": d.get("f48", 0),  # 元
                "high": d.get("f44", 0) / 100 if d.get("f44") else 0,
                "low": d.get("f45", 0) / 100 if d.get("f45") else 0,
                "open": d.get("f46", 0) / 100 if d.get("f46") else 0,
                "prev_close": prev_close,
            }
    except Exception as e:
        print(f"  东方财富失败：{e}")
    return None

def main():
    results = []
    for stock in STOCKS:
        print(f"获取 {stock['name']} ({stock['code']}) 数据...")
        data = get_from_eastmoney(stock["code"], stock["market"])
        if data:
            results.append(data)
            print(f"  [OK] 价格：{data['price']:.2f}, 涨跌：{data['change']:.2f} ({data['change_pct']:.2f}%)")
            print(f"       高：{data['high']:.2f}, 低：{data['low']:.2f}, 开：{data['open']:.2f}")
            print(f"       成交量：{data['volume']/10000:.2f}万手，成交额：{data['amount']/100000000:.2f}亿")
        else:
            print(f"  [FAIL] 数据获取失败")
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
