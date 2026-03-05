#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票数据获取 - Playwright 最终修复版
基于调试结果修复
"""

import sys
import io
import re
from playwright.sync_api import sync_playwright

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


def get_stock_price_v3(stock_code):
    """最终修复版"""
    
    market = 'sh' if stock_code.startswith('6') else 'sz'
    url = f'https://quote.eastmoney.com/{market}{stock_code}.html'
    
    print(f"\n🔍 获取 {stock_code} 数据...")
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--disable-gpu', '--no-sandbox'])
            page = browser.new_page()
            page.goto(url, wait_until='domcontentloaded', timeout=20000)
            page.wait_for_timeout(5000)
            
            # 获取标题验证
            title = page.title()
            print(f"标题：{title}")
            
            if stock_code not in title:
                print(f"⚠️ 警告：标题中未找到 {stock_code}")
                return {'error': 'Wrong page', 'code': stock_code}
            
            # 获取所有价格元素
            price_elements = page.query_selector_all('.nums.price_up, .nums.price_down')
            
            if not price_elements:
                # 尝试其他选择器
                price_elements = page.query_selector_all('[class*="price"]')
            
            print(f"找到 {len(price_elements)} 个价格元素")
            
            prices = []
            for el in price_elements[:5]:
                try:
                    text = el.inner_text().strip()
                    # 清理并解析
                    clean = re.sub(r'[^\d.-]', '', text)
                    if clean:
                        val = float(clean)
                        if 1 < val < 10000:
                            prices.append(val)
                            print(f"  - {val}")
                except:
                    pass
            
            browser.close()
            
            # 选择第一个价格为当前价
            if prices:
                current_price = prices[0]
                change_pct = prices[1] if len(prices) > 1 and prices[1] < 100 else None
                
                print(f"\n✅ 获取成功")
                print(f"当前价：{current_price} 元")
                if change_pct:
                    print(f"涨跌幅：{change_pct}%")
                
                return {
                    'success': True,
                    'code': stock_code,
                    'price': current_price,
                    'change_pct': f"{change_pct}%" if change_pct else None
                }
            else:
                print(f"\n❌ 未找到有效价格")
                return {'error': 'No price found', 'code': stock_code}
                
    except Exception as e:
        print(f"\n❌ 错误：{str(e)[:100]}")
        return {'error': str(e), 'code': stock_code}


def main():
    if len(sys.argv) < 2:
        print("用法：python get_stock_v3.py <代码>")
        sys.exit(1)
    
    code = sys.argv[1].strip()
    print(f"测试代码：{code}")
    
    result = get_stock_price_v3(code)
    
    import json
    print(f"\n结果：{json.dumps(result, ensure_ascii=False, indent=2)}")


if __name__ == '__main__':
    main()
