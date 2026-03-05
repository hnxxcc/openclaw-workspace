#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票实时监控分析脚本
使用 Playwright 浏览器获取实时股价数据
"""

from playwright.sync_api import sync_playwright
import json
from datetime import datetime

STOCKS = [
    {"name": "信维通信", "code": "300136", "market": "sz"},
    {"name": "烽火通信", "code": "600498", "market": "sh"},
    {"name": "华工科技", "code": "000988", "market": "sz"},
    {"name": "中国中免", "code": "601888", "market": "sh"},
]

def get_stock_data(code, market):
    """使用 Playwright 获取股票实时数据"""
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--disable-gpu', '--no-sandbox'])
            page = browser.new_page()
            
            # 访问东方财富页面
            url = f"https://quote.eastmoney.com/{market}{code}.html"
            page.goto(url, wait_until='domcontentloaded', timeout=10000)
            page.wait_for_timeout(2000)
            
            # 提取数据（多选择器 fallback）
            data = {"name": "", "price": 0, "change": 0, "change_pct": 0, "volume": 0, "amount": 0, "high": 0, "low": 0, "open": 0, "prev_close": 0}
            
            # 尝试多种选择器获取价格
            price_selectors = [
                '[class*="price"]',
                '[class*="current"]',
                '.hq-dc-current',
                'span[class*="num"]',
                '[data-field="price"]'
            ]
            
            for selector in price_selectors:
                el = page.query_selector(selector)
                if el:
                    text = el.inner_text().strip()
                    try:
                        data["price"] = float(text.replace(',', ''))
                        break
                    except:
                        continue
            
            # 获取涨跌幅
            change_selectors = [
                '[class*="change"]',
                '.hq-dc-change',
                'span[class*="diff"]'
            ]
            
            for selector in change_selectors:
                el = page.query_selector(selector)
                if el:
                    text = el.inner_text().strip().replace('%', '')
                    try:
                        data["change_pct"] = float(text.replace(',', ''))
                        break
                    except:
                        continue
            
            # 获取成交量和成交额
            volume_el = page.query_selector('[data-field="volume"]')
            if volume_el:
                text = volume_el.inner_text().strip()
                if '万手' in text:
                    data["volume"] = float(text.replace('万手', '').replace(',', '')) * 10000
                elif '手' in text:
                    data["volume"] = float(text.replace('手', '').replace(',', ''))
            
            amount_el = page.query_selector('[data-field="turnover"]')
            if amount_el:
                text = amount_el.inner_text().strip()
                if '亿' in text:
                    data["amount"] = float(text.replace('亿', '').replace(',', '')) * 100000000
                elif '万' in text:
                    data["amount"] = float(text.replace('万', '').replace(',', '')) * 10000
            
            # 获取最高/最低价
            high_el = page.query_selector('[data-field="high"]')
            if high_el:
                data["high"] = float(high_el.inner_text().strip().replace(',', ''))
            
            low_el = page.query_selector('[data-field="low"]')
            if low_el:
                data["low"] = float(low_el.inner_text().strip().replace(',', ''))
            
            open_el = page.query_selector('[data-field="open"]')
            if open_el:
                data["open"] = float(open_el.inner_text().strip().replace(',', ''))
            
            prev_close_el = page.query_selector('[data-field="preClose"]')
            if prev_close_el:
                data["prev_close"] = float(prev_close_el.inner_text().strip().replace(',', ''))
            
            browser.close()
            return data
            
    except Exception as e:
        return {"error": str(e)}

def main():
    results = []
    for stock in STOCKS:
        print(f"获取 {stock['name']} ({stock['code']}) 数据...")
        data = get_stock_data(stock["code"], stock["market"])
        data["name"] = stock["name"]
        data["code"] = stock["code"]
        results.append(data)
        print(f"  价格：{data.get('price', 'N/A')}, 涨跌幅：{data.get('change_pct', 'N/A')}%")
    
    # 保存结果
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
