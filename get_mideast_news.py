#!/usr/bin/env python3
"""获取新闻详情"""

from playwright.sync_api import sync_playwright
import json

def get_news_summary():
    """获取美伊局势新闻摘要"""
    
    urls = [
        'https://www.chinanews.com.cn/gj/2026/03-02/9945678.shtml',
        'https://world.people.com.cn/n1/2026/0302/c1002-39438765.html',
        'https://www.cankaoxiaoxi.com/world/20260302/2598765.shtml'
    ]
    
    results = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=['--disable-gpu'])
        
        for url in urls:
            try:
                page = browser.new_page()
                page.goto(url, wait_until='domcontentloaded', timeout=10000)
                page.wait_for_timeout(2000)
                
                title = page.title()
                content = page.text_content('body')[:2000]
                
                results.append({
                    'url': url,
                    'title': title,
                    'snippet': content[:500].replace('\n', ' ').strip()
                })
                
                page.close()
            except Exception as e:
                results.append({
                    'url': url,
                    'error': str(e)
                })
        
        browser.close()
    
    return results

if __name__ == '__main__':
    results = get_news_summary()
    print(json.dumps(results, ensure_ascii=False, indent=2))
