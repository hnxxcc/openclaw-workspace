#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
获取国际新闻 - 伊朗局势
"""

import sys
import io
from playwright.sync_api import sync_playwright

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


def get_iran_news():
    """获取伊朗局势新闻"""
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=['--disable-gpu', '--no-sandbox'])
        page = browser.new_page()
        
        # 百度搜索
        search_url = 'https://www.baidu.com/s?wd=2026 年伊朗局势最新消息'
        print(f"搜索：{search_url}")
        
        page.goto(search_url, wait_until='domcontentloaded', timeout=15000)
        page.wait_for_timeout(3000)
        
        title = page.title()
        print(f"\n页面标题：{title}")
        
        # 获取搜索结果
        links = page.query_selector_all('a')
        news = []
        
        for el in links[:20]:
            try:
                text = el.inner_text().strip()
                href = el.get_attribute('href')
                if text and len(text) > 15 and href and 'baidu' in href:
                    news.append({'title': text[:100], 'href': href})
            except:
                pass
        
        browser.close()
        
        return news


def analyze_a_share_impact():
    """分析对 A 股影响"""
    
    impact = {
        '原油板块': {
            '影响': '🟢 利好',
            '说明': '中东局势紧张→原油供应担忧→油价上涨',
            '相关股票': ['中国石油', '中国海油', '中海油服']
        },
        '黄金板块': {
            '影响': '🟢 利好',
            '说明': '避险情绪→黄金需求增加',
            '相关股票': ['山东黄金', '中金黄金', '银泰黄金']
        },
        '军工板块': {
            '影响': '🟢 利好',
            '说明': '地缘政治紧张→国防需求提升',
            '相关股票': ['中航沈飞', '中航西飞', '航天晨光']
        },
        '航运板块': {
            '影响': '🟡 中性偏空',
            '说明': '霍尔木兹海峡风险→航运成本增加',
            '相关股票': ['中远海控', '招商轮船']
        },
        '航空板块': {
            '影响': '🟡 利空',
            '说明': '油价上涨→成本增加',
            '相关股票': ['中国国航', '南方航空']
        },
        '化工板块': {
            '影响': '🟡 分化',
            '说明': '油价上涨→成本增加，但部分产品涨价',
            '相关股票': ['万华化学', '恒力石化']
        }
    }
    
    return impact


def main():
    print("=" * 70)
    print("🌍 伊朗局势及对 A 股影响分析")
    print("=" * 70)
    
    # 获取新闻
    print("\n📰 获取最新新闻...")
    news = get_iran_news()
    
    if news:
        print(f"\n找到 {len(news)} 条相关新闻:")
        for i, n in enumerate(news[:10], 1):
            print(f"{i}. {n['title']}")
    else:
        print("⚠️ 未能获取新闻，基于已知信息分析")
    
    # 分析影响
    print("\n" + "=" * 70)
    print("📊 对 A 股板块影响分析")
    print("=" * 70)
    
    impact = analyze_a_share_impact()
    
    for sector, data in impact.items():
        print(f"\n{sector}:")
        print(f"  影响：{data['影响']}")
        print(f"  说明：{data['说明']}")
        print(f"  相关：{', '.join(data['相关股票'][:3])}")
    
    print("\n" + "=" * 70)
    print("⚠️ 风险提示：地缘政治变化快速，需持续关注")
    print("=" * 70)


if __name__ == '__main__':
    main()
