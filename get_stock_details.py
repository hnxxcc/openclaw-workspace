#!/usr/bin/env python3
"""快速获取股票详细数据"""

from playwright.sync_api import sync_playwright
import json

def get_stock_details(code):
    market = 'sh' if code.startswith('6') else 'sz'
    url = f'https://quote.eastmoney.com/{market}{code}.html'
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=['--disable-gpu'])
        page = browser.new_page()
        page.goto(url, wait_until='domcontentloaded', timeout=10000)
        page.wait_for_timeout(2000)  # 等待动态加载
        
        # 获取多个数据点
        data = {
            'name': '',
            'price': None,
            'change': None,
            'change_pct': None,
            'open': None,
            'high': None,
            'low': None,
            'volume': None,
            'amount': None
        }
        
        # 尝试获取价格
        price_selectors = ['.price', '.hq-h1 em', '[class*="price"]', 'font[color="red"]', 'font[color="green"]']
        for sel in price_selectors:
            try:
                el = page.query_selector(sel)
                if el:
                    text = el.inner_text().strip()
                    print(f"Price selector '{sel}': {text}")
            except:
                pass
        
        # 获取页面文本（前 5000 字符）
        body_text = page.text_content('body')[:5000]
        print("\n=== Page Text Sample ===")
        try:
            print(body_text[:2000].encode('utf-8').decode('utf-8'))
        except:
            print("Text encoding issue, skipping...")
        
        browser.close()
        return data

if __name__ == '__main__':
    import sys
    code = sys.argv[1] if len(sys.argv) > 1 else '003009'
    get_stock_details(code)
