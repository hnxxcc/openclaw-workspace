#!/usr/bin/env python3
from playwright.sync_api import sync_playwright
import json

code = '300136'
url = f'https://quote.eastmoney.com/sz{code}.html'

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=['--disable-gpu'])
    page = browser.new_page()
    
    try:
        page.goto(url, wait_until='domcontentloaded', timeout=10000)
        page.wait_for_timeout(3000)
        
        # 尝试多个选择器
        price = None
        for selector in [
            '.bnp-price', '.price', '[class*="price"]',
            '._price', '.hq-price', '[data-price]'
        ]:
            el = page.query_selector(selector)
            if el:
                text = el.inner_text().strip()
                try:
                    price = float(text)
                    break
                except:
                    pass
        
        #  fallback: 查找包含价格的数字
        if not price:
            content = page.content()
            import re
            matches = re.findall(r'(\d+\.\d+)', content)
            for m in matches:
                v = float(m)
                if 50 < v < 100:  # 信维通信价格范围
                    price = v
                    break
        
        result = {'code': code, 'price': price, 'source': 'eastmoney'}
        
        with open('xw_verify.json', 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        print(f"Price: {price}")
        
    except Exception as e:
        print(f"Error: {e}")
        with open('xw_verify.json', 'w', encoding='utf-8') as f:
            json.dump({'code': code, 'error': str(e)}, f, ensure_ascii=False, indent=2)
    
    browser.close()
