#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票数据获取 - 精确定价版
使用更精确的选择器获取主价格
"""

import sys
import io
from playwright.sync_api import sync_playwright

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


def get_accurate_price(code):
    """获取准确的股票价格"""
    
    market = 'sh' if code.startswith('6') else 'sz'
    url = f'https://quote.eastmoney.com/{market}{code}.html'
    
    print(f"🔍 获取 {code} 准确价格...")
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--disable-gpu', '--no-sandbox'])
            page = browser.new_page()
            page.goto(url, wait_until='domcontentloaded', timeout=15000)
            page.wait_for_timeout(5000)
            
            # 方法 1: 获取标题中的价格 (最可靠)
            title = page.title()
            print(f"页面标题：{title}")
            
            # 方法 2: 获取第一个主要价格元素
            # 东方财富的主价格通常在 .hq-h1 或 .quote-header 中
            main_price = None
            
            # 尝试精确选择器
            precise_selectors = [
                '.hq-h1 .price',
                '.quote-header .price',
                'div.quote-price',
            ]
            
            for sel in precise_selectors:
                try:
                    el = page.query_selector(sel)
                    if el:
                        text = el.inner_text().strip()
                        print(f"选择器 '{sel}': {text}")
                        try:
                            price = float(text.replace(',', ''))
                            if 1 < price < 10000:
                                main_price = price
                                print(f"✅ 主价格：{price}")
                                break
                        except:
                            pass
                except:
                    pass
            
            # 方法 3: 如果精确选择器失败，获取第一个合理价格
            if not main_price:
                print("⚠️ 精确选择器失败，尝试获取第一个合理价格...")
                all_prices = page.query_selector_all('[class*="price"]')
                for el in all_prices[:10]:
                    try:
                        text = el.inner_text().strip()
                        price = float(text.replace(',', ''))
                        if 1 < price < 10000:
                            main_price = price
                            print(f"✅ 找到合理价格：{price}")
                            break
                    except:
                        pass
            
            browser.close()
            
            if main_price:
                return {'success': True, 'price': main_price, 'code': code}
            else:
                return {'success': False, 'error': 'No valid price', 'code': code}
                
    except Exception as e:
        return {'success': False, 'error': str(e), 'code': code}


def main():
    code = sys.argv[1] if len(sys.argv) > 2 else '300383'
    result = get_accurate_price(code)
    print(f"\n结果：{result}")


if __name__ == '__main__':
    main()
