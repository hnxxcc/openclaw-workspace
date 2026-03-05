#!/usr/bin/env python3
"""获取行业板块数据"""

from playwright.sync_api import sync_playwright
import json

def get_sector_data():
    """获取行业板块涨跌幅"""
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=['--disable-gpu'])
        page = browser.new_page()
        
        # 东方财富行业板块
        page.goto('http://quote.eastmoney.com/center/gridlist.html#industry', wait_until='domcontentloaded', timeout=10000)
        page.wait_for_timeout(3000)
        
        sectors = []
        
        # 尝试获取板块数据
        rows = page.query_selector_all('.quotebody table tbody tr')
        for row in rows[:20]:
            try:
                cells = row.query_selector_all('td')
                if len(cells) >= 5:
                    name = cells[1].inner_text().strip()
                    change = cells[2].inner_text().strip()
                    volume = cells[5].inner_text().strip() if len(cells) > 5 else ''
                    if name and change:
                        sectors.append({
                            'name': name,
                            'change': change,
                            'volume': volume
                        })
            except:
                pass
        
        browser.close()
        
        return sectors

if __name__ == '__main__':
    sectors = get_sector_data()
    print(json.dumps(sectors, ensure_ascii=False, indent=2))
