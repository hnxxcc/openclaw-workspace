#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票盘前预览 - 使用 Playwright 浏览器获取实时数据
"""

from playwright.sync_api import sync_playwright
import json
import re
from datetime import datetime

# 股票代码列表
STOCKS = {
    "信维通信": "300136",
    "烽火通信": "600498",
    "华工科技": "000988",
    "中国中免": "601888"
}

def get_stock_data(symbol):
    """使用 Playwright 获取股票实时数据"""
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--disable-gpu'])
            page = browser.new_page()
            
            # 访问东方财富页面
            url = f"https://quote.eastmoney.com/sz{symbol}.html" if symbol.startswith("3") or symbol.startswith("0") else f"https://quote.eastmoney.com/sh{symbol}.html"
            page.goto(url, wait_until="domcontentloaded", timeout=10000)
            page.wait_for_timeout(2000)
            
            # 提取数据（多选择器 fallback）
            data = {}
            
            # 尝试获取价格
            price_selectors = [
                "[class*='price']",
                "[class*='current']",
                ".bets-content",
                "span[class*='num']"
            ]
            
            for selector in price_selectors:
                try:
                    element = page.query_selector(selector)
                    if element:
                        text = element.inner_text()
                        # 提取数字
                        match = re.search(r'[\d.]+', text)
                        if match:
                            data['price'] = float(match.group())
                            break
                except:
                    continue
            
            # 获取涨跌幅
            change_selectors = [
                "[class*='change']",
                "[class*='percent']",
                "span[class*='up']",
                "span[class*='down']"
            ]
            
            for selector in change_selectors:
                try:
                    element = page.query_selector(selector)
                    if element:
                        text = element.inner_text()
                        match = re.search(r'[-+]?[\d.]+%?', text)
                        if match:
                            data['change'] = match.group()
                            break
                except:
                    continue
            
            browser.close()
            return data
            
    except Exception as e:
        return {"error": str(e)}

def main():
    print(f"=== 股票盘前预览 ===")
    print(f"时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    results = {}
    for name, code in STOCKS.items():
        print(f"正在获取 {name} ({code}) 数据...")
        data = get_stock_data(code)
        results[name] = data
        print(f"  价格：{data.get('price', 'N/A')}")
        print(f"  涨跌：{data.get('change', 'N/A')}")
        print()
    
    # 保存结果
    with open("stock_preview_result.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print("数据已保存到 stock_preview_result.json")
    return results

if __name__ == "__main__":
    main()
