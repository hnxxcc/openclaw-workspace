#!/usr/bin/env python3
"""
股票数据快速抓取 - Playwright 版
"""

import sys
import json
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

def get_stock_price(code):
    """使用 Playwright 快速获取股票价格"""
    
    market = 'sh' if code.startswith('6') else 'sz'
    url = f'https://quote.eastmoney.com/{market}{code}.html'
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--disable-gpu', '--no-sandbox'])
            page = browser.new_page()
            
            # 快速加载，不等待网络空闲
            page.goto(url, wait_until='domcontentloaded', timeout=10000)
            
            # 尝试多个选择器获取价格
            price_selectors = [
                '.price', 
                '.hq-h1 em', 
                '[class*="price"]',
                'font[color="red"]',
                'font[color="green"]'
            ]
            
            price = None
            for selector in price_selectors:
                try:
                    element = page.query_selector(selector)
                    if element:
                        text = element.inner_text()
                        try:
                            price = float(text.replace(',', ''))
                            break
                        except:
                            pass
                except:
                    continue
            
            # 获取标题（包含股票名称）
            title = page.title().split('(')[0] if page.title() else 'Unknown'
            
            browser.close()
            
            if price:
                return {'name': title, 'price': price, 'code': code, 'source': 'eastmoney'}
            else:
                return {'error': 'Price not found', 'code': code}
                
    except PlaywrightTimeout:
        return {'error': 'Timeout', 'code': code}
    except Exception as e:
        return {'error': str(e), 'code': code}


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python stock_browser.py <code>")
        sys.exit(1)
    
    code = sys.argv[1]
    result = get_stock_price(code)
    print(json.dumps(result, ensure_ascii=False, indent=2))
