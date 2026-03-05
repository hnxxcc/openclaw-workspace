#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票数据获取 - 严谨验证版
获取数据后必须验证合理性
"""

import sys
import io
import json
from playwright.sync_api import sync_playwright

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


def get_stock_data_strict(code):
    """获取股票数据 - 严格验证版"""
    
    market = 'sh' if code.startswith('6') else 'sz'
    url = f'https://quote.eastmoney.com/{market}{code}.html'
    
    print(f"\n🔍 获取 {code} 数据...")
    print(f"URL: {url}")
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--disable-gpu', '--no-sandbox'])
            page = browser.new_page()
            
            # 加载页面
            page.goto(url, wait_until='domcontentloaded', timeout=15000)
            page.wait_for_timeout(3000)  # 等待动态内容
            
            # 获取标题
            title = page.title()
            print(f"页面标题：{title}")
            
            # 获取多个数据点
            data = {
                'code': code,
                'title': title,
                'price': None,
                'change_pct': None,
                'change': None,
                'source': 'eastmoney'
            }
            
            # 尝试获取价格 - 使用更精确的选择器
            price_selectors = [
                '.hq-h1 .price',
                '.quote-price',
                '[class*="price"]',
                'div.price',
                'span.price'
            ]
            
            for sel in price_selectors:
                try:
                    el = page.query_selector(sel)
                    if el:
                        text = el.inner_text().strip()
                        print(f"选择器 '{sel}': {text}")
                        # 验证是否为合理价格
                        try:
                            price = float(text.replace(',', ''))
                            if 1 < price < 10000:  # 合理价格范围
                                data['price'] = price
                                print(f"✅ 价格验证通过：{price}")
                                break
                        except:
                            pass
                except Exception as e:
                    print(f"选择器 '{sel}' 失败：{str(e)[:50]}")
            
            # 获取涨跌幅
            change_selectors = [
                '.hq-ch .change',
                '[class*="change"]',
                'font[color="red"]',
                'font[color="green"]'
            ]
            
            for sel in change_selectors:
                try:
                    el = page.query_selector(sel)
                    if el:
                        text = el.inner_text().strip()
                        if '%' in text:
                            data['change_pct'] = text
                            print(f"涨跌幅：{text}")
                            break
                except:
                    pass
            
            # 截图保存（调试用）
            # page.screenshot(path=f'{code}_debug.png')
            
            browser.close()
            
            # 最终验证
            if data['price']:
                print(f"\n✅ 数据获取成功")
                return data
            else:
                print(f"\n⚠️ 未能获取有效价格")
                return {'error': 'Price not found', 'code': code, 'title': title}
                
    except Exception as e:
        print(f"\n❌ 错误：{str(e)[:100]}")
        return {'error': str(e), 'code': code}


def main():
    if len(sys.argv) < 2:
        code = '300383'
    else:
        code = sys.argv[1]
    
    print("=" * 70)
    print("📊 股票数据获取 - 严谨验证版")
    print("=" * 70)
    
    data = get_stock_data_strict(code)
    
    print("\n" + "=" * 70)
    print("最终结果:")
    print(json.dumps(data, ensure_ascii=False, indent=2))
    print("=" * 70)


if __name__ == '__main__':
    main()
