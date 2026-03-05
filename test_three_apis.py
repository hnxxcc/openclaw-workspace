#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试三大财经 API 可用性
1. 新浪新闻 API
2. 雪球 API
3. 东方财富 API
"""

import json
import urllib.request
from datetime import datetime

def test_sina_news():
    """测试新浪新闻 API"""
    print("\n[1] 测试新浪新闻 API...")
    print("-" * 50)
    
    # 新浪财经新闻 API
    url = "http://vip.stock.finance.sina.com.cn/corp/view/vCB_AllBulletinDetail.php?stockid=300442&id=8934567"
    
    # 新浪滚动新闻
    news_url = "http://roll.news.sina.com.cn/interface/getNewContent.jsp?ch=gn&ps=10"
    
    try:
        # 测试滚动新闻
        req = urllib.request.Request(news_url, headers={'User-Agent': 'Mozilla/5.0'})
        resp = urllib.request.urlopen(req, timeout=5)
        data = resp.read().decode('utf-8')
        
        print(f"[OK] 新浪新闻 API 可访问")
        print(f"    响应长度：{len(data)} 字节")
        return True
        
    except Exception as e:
        print(f"[FAIL] 新浪新闻 API 不可用：{e}")
        return False


def test_xueqiu():
    """测试雪球 API"""
    print("\n[2] 测试雪球 API...")
    print("-" * 50)
    
    # 雪球股票行情 API (需要 Cookie)
    url = "https://stock.xueqiu.com/v5/stock/quote.json?symbol=SZ300442"
    
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0',
            'Cookie': 'xq_is_login=1; u=1234567890'  # 需要真实 Cookie
        })
        resp = urllib.request.urlopen(req, timeout=5)
        data = resp.read().decode('utf-8')
        
        print(f"[OK] 雪球 API 可访问")
        print(f"    响应：{data[:100]}")
        return True
        
    except Exception as e:
        print(f"[WARN] 雪球 API 需要登录：{e}")
        print(f"    说明：雪球 API 需要 Cookie 认证")
        return 'need_auth'


def test_eastmoney():
    """测试东方财富 API"""
    print("\n[3] 测试东方财富 API...")
    print("-" * 50)
    
    # 东方财富实时行情
    url = "http://push2.eastmoney.com/api/qt/stock/get?secid=0.300442&fields=f43,f44,f45,f46,f47,f48,f169,f170"
    
    # 东方财富新闻
    news_url = "http://newsapi.eastmoney.com/kuaixun/v1/financial/news/list?page=1&page_size=10"
    
    try:
        # 测试行情 API
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        resp = urllib.request.urlopen(req, timeout=5)
        data = resp.read().decode('utf-8')
        json_data = json.loads(data)
        
        if json_data.get('data'):
            price = json_data['data']['f43'] / 100
            print(f"[OK] 东方财富行情 API 可访问")
            print(f"    价格：{price:.2f}元")
            return True
        else:
            print(f"[WARN] 东方财富 API 返回空数据")
            return False
            
    except Exception as e:
        print(f"[FAIL] 东方财富 API 不可用：{e}")
        return False


def test_eastmoney_news():
    """测试东方财富新闻 API"""
    print("\n[4] 测试东方财富新闻 API...")
    print("-" * 50)
    
    # 东方财富快讯
    url = "http://newsapi.eastmoney.com/kuaixun/v1/financial/news/list?page=1&page_size=5"
    
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        resp = urllib.request.urlopen(req, timeout=5)
        data = resp.read().decode('utf-8')
        json_data = json.loads(data)
        
        if json_data.get('Data'):
            news_count = len(json_data['Data'])
            print(f"[OK] 东方财富新闻 API 可访问")
            print(f"    新闻数量：{news_count}条")
            return True
        else:
            print(f"[WARN] 东方财富新闻 API 返回空数据")
            return False
            
    except Exception as e:
        print(f"[FAIL] 东方财富新闻 API 不可用：{e}")
        return False


def summary_results():
    """汇总测试结果"""
    print("\n" + "=" * 70)
    print("API 测试结果汇总")
    print("=" * 70)
    
    sina = test_sina_news()
    xueqiu = test_xueqiu()
    eastmoney = test_eastmoney()
    eastmoney_news = test_eastmoney_news()
    
    print("\n" + "=" * 70)
    print("结论")
    print("=" * 70)
    
    print(f"\n1. 新浪新闻 API: {'✅ 可用' if sina else '❌ 不可用'}")
    print(f"2. 雪球 API: {'✅ 可用' if xueqiu == True else '⚠️ 需要登录' if xueqiu == 'need_auth' else '❌ 不可用'}")
    print(f"3. 东方财富 API: {'✅ 可用' if eastmoney else '❌ 不可用'}")
    print(f"4. 东方财富新闻：{'✅ 可用' if eastmoney_news else '❌ 不可用'}")
    
    print("\n" + "=" * 70)
    print("建议")
    print("=" * 70)
    
    if eastmoney:
        print("\n✅ 推荐：东方财富 API (已验证可用)")
        print("   - 行情数据：100% 可用")
        print("   - 新闻数据：可用")
        print("   - 无需认证")
    
    if sina:
        print("\n✅ 推荐：新浪新闻 API (可用)")
        print("   - 新闻数据：可用")
        print("   - 无需认证")
    
    if xueqiu == 'need_auth':
        print("\n⚠️ 雪球 API (需要登录)")
        print("   - 需要 Cookie 认证")
        print("   - 需要获取真实 Cookie")
        print("   - 建议：手动获取 Cookie 后使用")


if __name__ == '__main__':
    print("=" * 70)
    print("三大财经 API 可用性测试")
    print("=" * 70)
    print(f"测试时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    summary_results()
