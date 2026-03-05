#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Playwright 调试脚本 - 查看页面结构
"""

import sys
from playwright.sync_api import sync_playwright

code = sys.argv[1] if len(sys.argv) > 1 else '300383'
market = 'sh' if code.startswith('6') else 'sz'
url = f'https://quote.eastmoney.com/{market}{code}.html'

print(f"调试 {code}: {url}\n")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=['--disable-gpu', '--no-sandbox'])
    page = browser.new_page()
    page.goto(url, wait_until='domcontentloaded', timeout=20000)
    page.wait_for_timeout(5000)
    
    # 获取页面 HTML 前 5000 字符
    html = page.content()[:5000]
    
    # 查找价格相关 HTML
    import re
    
    # 查找包含数字的 div/span
    patterns = [
        r'class="[^"]*price[^"]*"[^>]*>([\d.]+)',
        r'class="hq-h1"[^>]*>(.*?)</div>',
        r'数据 ([\d.]+) 元',
    ]
    
    print("查找价格元素:\n")
    
    # 获取所有价格相关的 class
    price_classes = page.query_selector_all('[class*="price"]')
    print(f"找到 {len(price_classes)} 个包含 'price' 的元素")
    
    for i, el in enumerate(price_classes[:10], 1):
        try:
            text = el.inner_text().strip()
            tag = el.evaluate('el => el.tagName')
            cls = el.get_attribute('class')[:50] if el.get_attribute('class') else 'N/A'
            print(f"{i}. <{tag}> class='{cls}...' text='{text}'")
        except:
            pass
    
    # 获取 hq-h1 区域
    print("\n\nhq-h1 区域内容:")
    hq_h1 = page.query_selector('.hq-h1')
    if hq_h1:
        print(f"找到 .hq-h1 元素")
        print(f"文本：{hq_h1.inner_text()[:500]}")
    else:
        print("未找到 .hq-h1 元素")
    
    # 查找所有数字
    print("\n\n页面中的数字 (前 20 个):")
    all_text = page.text_content('body')[:3000]
    numbers = re.findall(r'\d+\.\d+', all_text)
    for num in numbers[:20]:
        try:
            val = float(num)
            if 1 < val < 1000:
                print(f"  {val}")
        except:
            pass
    
    browser.close()
