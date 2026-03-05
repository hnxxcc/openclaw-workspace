#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速获取股票预览数据 - 使用多数据源 fallback
"""

import sys
sys.path.insert(0, 'C:\\Users\\73483\\.openclaw\\workspace')

from stock_multi_source import StockDataSource
import json
from datetime import datetime

# 股票代码
STOCKS = {
    "信维通信": "300136",
    "烽火通信": "600498",
    "华工科技": "000988",
    "中国中免": "601888"
}

def main():
    print(f"=== 股票盘前预览 ===")
    print(f"时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    ds = StockDataSource()
    results = {}
    
    for name, code in STOCKS.items():
        print(f"正在获取 {name} ({code}) 数据...")
        try:
            data = ds.get_stock_data(code)
            if data:
                results[name] = {
                    "code": code,
                    "price": data.get("price", "N/A"),
                    "change": data.get("change", "N/A"),
                    "changePercent": data.get("changePercent", "N/A"),
                    "volume": data.get("volume", "N/A"),
                    "amount": data.get("amount", "N/A"),
                    "high": data.get("high", "N/A"),
                    "low": data.get("low", "N/A"),
                    "open": data.get("open", "N/A"),
                    "preClose": data.get("preClose", "N/A"),
                    "source": data.get("source", "unknown")
                }
                print(f"  ✓ 价格：{data.get('price', 'N/A')}")
                print(f"  ✓ 涨跌：{data.get('changePercent', 'N/A')}")
                print(f"  ✓ 数据源：{data.get('source', 'unknown')}")
            else:
                results[name] = {"error": "获取失败"}
                print(f"  ✗ 获取失败")
        except Exception as e:
            results[name] = {"error": str(e)}
            print(f"  ✗ 错误：{e}")
        print()
    
    # 保存结果
    with open("preview_data.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"数据已保存到 preview_data.json")
    return results

if __name__ == "__main__":
    main()
