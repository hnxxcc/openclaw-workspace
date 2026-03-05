#!/usr/bin/env python3
"""快速获取新闻搜索结果"""

from playwright.sync_api import sync_playwright
import sys

def search_news(query):
    """搜索新闻"""
    url = f'https://www.baidu.com/s?wd={query}'
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=['--disable-gpu'])
        page = browser.new_page()
        page.goto(url, wait_until='domcontentloaded', timeout=10000)
        page.wait_for_timeout(2000)
        
        print(f"搜索：{query}")
        print(f"页面标题：{page.title()}")
        print("\n搜索结果：")
        print("=" * 70)
        
        # 获取搜索结果
        links = page.query_selector_all('a')
        count = 0
        for link in links:
            try:
                href = link.get_attribute('href')
                text = link.inner_text().strip()
                if href and href.startswith('http') and len(text) > 10 and count < 15:
                    if any(kw in text.lower() for kw in ['伊朗', '美国', '中东', '局势', 'news', '财经']):
                        print(f"{count + 1}. {text[:80]}")
                        print(f"   {href}")
                        print()
                        count += 1
            except:
                pass
        
        browser.close()
        return count

if __name__ == '__main__':
    query = sys.argv[1] if len(sys.argv) > 1 else '美伊局势最新'
    search_news(query)
