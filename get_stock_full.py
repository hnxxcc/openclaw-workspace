#!/usr/bin/env python3
"""获取股票详细数据用于分析"""

from playwright.sync_api import sync_playwright
import json
from datetime import datetime

def get_stock_full_data(code):
    """获取股票完整数据"""
    market = 'sh' if code.startswith('6') else 'sz'
    url = f'https://quote.eastmoney.com/{market}{code}.html'
    
    result = {
        'code': code,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--disable-gpu'])
            page = browser.new_page()
            page.goto(url, wait_until='domcontentloaded', timeout=10000)
            page.wait_for_timeout(2000)
            
            # 获取价格
            price_selectors = ['.price', '.hq-h1 em', '[class*="price"]', 'font[color="red"]', 'font[color="green"]']
            for sel in price_selectors:
                try:
                    el = page.query_selector(sel)
                    if el:
                        text = el.inner_text().strip()
                        try:
                            result['price'] = float(text.replace(',', ''))
                            break
                        except:
                            pass
                except:
                    pass
            
            # 获取涨跌幅
            change_selectors = ['.change', '.hq-ch', '[class*="change"]', 'font[color="red"]', 'font[color="green"]']
            for sel in change_selectors:
                try:
                    el = page.query_selector(sel)
                    if el:
                        text = el.inner_text().strip()
                        if '%' in text:
                            result['change_pct'] = text
                            break
                except:
                    pass
            
            # 获取成交量和成交额
            try:
                body_text = page.text_content('body')
                if '成交量' in body_text:
                    # 简单提取
                    result['has_volume'] = True
            except:
                pass
            
            # 获取最高最低价
            try:
                high_low = page.query_selector_all('.hq-quote-item')
                for item in high_low:
                    try:
                        label = item.inner_text()
                        if '最高' in label or '最高价' in label:
                            result['high'] = label
                        if '最低' in label or '最低价' in label:
                            result['low'] = label
                    except:
                        pass
            except:
                pass
            
            browser.close()
            
    except Exception as e:
        result['error'] = str(e)
    
    return result

if __name__ == '__main__':
    import sys
    codes = sys.argv[1:] if len(sys.argv) > 1 else ['600498', '300136']
    
    results = []
    for code in codes:
        print(f"Fetching {code}...")
        data = get_stock_full_data(code)
        results.append(data)
        print(json.dumps(data, ensure_ascii=False, indent=2))
