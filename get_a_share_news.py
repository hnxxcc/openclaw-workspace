#!/usr/bin/env python3
"""获取 A 股利好消息"""

from playwright.sync_api import sync_playwright
import json
from datetime import datetime

def get_a_share_news():
    """获取 A 股利好新闻"""
    
    urls = [
        'https://finance.eastmoney.com/',
        'https://www.10jqka.com.cn/stock/notice/'
    ]
    
    results = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'news': [],
        'sectors': [],
        'stocks': []
    }
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=['--disable-gpu'])
        
        # 东方财富财经新闻
        try:
            page = browser.new_page()
            page.goto('https://finance.eastmoney.com/', wait_until='domcontentloaded', timeout=10000)
            page.wait_for_timeout(2000)
            
            # 获取新闻标题
            links = page.query_selector_all('a')
            for link in links[:50]:
                try:
                    text = link.inner_text().strip()
                    href = link.get_attribute('href')
                    if text and len(text) > 10 and len(text) < 100:
                        if any(kw in text for kw in ['利好', '上涨', '突破', '创新高', '政策', '支持', '利好']):
                            results['news'].append({'title': text, 'url': href})
                except:
                    pass
            
            page.close()
        except Exception as e:
            print(f"Error fetching eastmoney: {e}")
        
        browser.close()
    
    return results

if __name__ == '__main__':
    results = get_a_share_news()
    print(json.dumps(results, ensure_ascii=False, indent=2))
