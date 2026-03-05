#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票数据获取 - Playwright 修复版
修复问题：
1. 参数传递错误
2. 选择器匹配多个价格
3. 数据验证不足
"""

import sys
import io
import re
from playwright.sync_api import sync_playwright

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


def get_stock_price_fixed(stock_code):
    """修复版股票数据获取"""
    
    # 确定市场
    if stock_code.startswith('6'):
        market = 'sh'
    elif stock_code.startswith('0') or stock_code.startswith('3'):
        market = 'sz'
    else:
        return {'error': f'Invalid code: {stock_code}'}
    
    url = f'https://quote.eastmoney.com/{market}{stock_code}.html'
    
    print(f"\n{'='*70}")
    print(f"🔍 获取股票数据 - {stock_code}")
    print(f"{'='*70}")
    print(f"URL: {url}")
    print(f"市场：{market}")
    
    try:
        with sync_playwright() as p:
            # 启动浏览器
            browser = p.chromium.launch(
                headless=True,
                args=[
                    '--disable-gpu',
                    '--no-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-blink-features=AutomationControlled'
                ]
            )
            
            # 创建新页面
            page = browser.new_page()
            
            # 设置用户代理
            page.set_extra_http_headers({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            
            # 加载页面
            print(f"\n1️⃣ 加载页面...")
            response = page.goto(url, wait_until='domcontentloaded', timeout=20000)
            print(f"   状态码：{response.status if response else 'N/A'}")
            
            # 等待动态内容
            print(f"\n2️⃣ 等待动态内容...")
            page.wait_for_timeout(5000)
            
            # 获取页面标题
            print(f"\n3️⃣ 页面标题:")
            title = page.title()
            print(f"   {title}")
            
            # 验证标题是否匹配
            if stock_code not in title:
                print(f"   ⚠️ 警告：标题中未找到股票代码 {stock_code}")
            
            # 获取主价格区域
            print(f"\n4️⃣ 获取价格数据...")
            
            # 方法 1: 从标题提取价格（最可靠）
            # 格式：股票名称 (代码)_当前价_涨跌幅_其他
            title_price_match = re.search(r'[（(]' + stock_code + r'[)）]_([\d.]+)', title)
            if title_price_match:
                title_price = float(title_price_match.group(1))
                print(f"   从标题提取：{title_price} 元")
            
            # 方法 2: 获取主要价格元素
            # 东方财富的主价格选择器
            main_selectors = [
                '.hq-h1 .price',
                '.quote-header .price',
                'div.quote-price',
                '.b900583e',  # 东方财富价格 class hash
            ]
            
            prices_found = []
            
            for selector in main_selectors:
                try:
                    element = page.query_selector(selector)
                    if element:
                        text = element.inner_text().strip()
                        # 清理文本
                        clean_text = re.sub(r'[^\d.]', '', text)
                        if clean_text:
                            try:
                                price = float(clean_text)
                                if 1 < price < 10000:  # 合理价格范围
                                    prices_found.append({
                                        'selector': selector,
                                        'price': price,
                                        'text': text
                                    })
                                    print(f"   选择器 '{selector}': {price} 元")
                            except ValueError:
                                pass
                except Exception as e:
                    print(f"   选择器 '{selector}' 失败：{str(e)[:50]}")
            
            # 方法 3: 获取涨跌幅
            print(f"\n5️⃣ 获取涨跌幅...")
            change_selectors = [
                '.hq-h1 .change',
                '.quote-change',
                'font[color="red"]',
                'font[color="green"]',
            ]
            
            change_pct = None
            for selector in change_selectors:
                try:
                    element = page.query_selector(selector)
                    if element:
                        text = element.inner_text().strip()
                        # 提取百分比
                        change_match = re.search(r'([+-]?[\d.]+)%', text)
                        if change_match:
                            change_pct = change_match.group(1)
                            print(f"   涨跌幅：{change_pct}%")
                            break
                except:
                    pass
            
            # 关闭浏览器
            browser.close()
            
            # 数据验证和选择
            print(f"\n6️⃣ 数据验证...")
            
            final_price = None
            
            # 优先使用标题提取的价格
            if 'title_price_match' in dir() and title_price_match:
                final_price = title_price
                print(f"   ✅ 使用标题价格：{final_price} 元")
            # 否则使用第一个主选择器价格
            elif prices_found:
                final_price = prices_found[0]['price']
                print(f"   ✅ 使用选择器价格：{final_price} 元")
            
            # 最终验证
            if final_price:
                print(f"\n{'='*70}")
                print(f"✅ 数据获取成功")
                print(f"{'='*70}")
                print(f"股票代码：{stock_code}")
                print(f"股票名称：{title.split('(')[0] if '(' in title else 'Unknown'}")
                print(f"当前价格：{final_price} 元")
                if change_pct:
                    print(f"涨跌幅：{change_pct}%")
                print(f"{'='*70}")
                
                return {
                    'success': True,
                    'code': stock_code,
                    'name': title.split('(')[0] if '(' in title else 'Unknown',
                    'price': final_price,
                    'change_pct': change_pct,
                    'source': 'eastmoney'
                }
            else:
                print(f"\n❌ 未能获取有效价格")
                return {
                    'success': False,
                    'error': 'No valid price found',
                    'code': stock_code
                }
                
    except Exception as e:
        print(f"\n❌ 错误：{str(e)}")
        return {
            'success': False,
            'error': str(e),
            'code': stock_code
        }


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("用法：python get_stock_fixed.py <股票代码>")
        print("示例：python get_stock_fixed.py 300383")
        sys.exit(1)
    
    # 获取股票代码 - 确保正确传递
    stock_code = sys.argv[1].strip()
    
    print(f"\n{'='*70}")
    print(f"📊 Playwright 股票数据获取 - 修复版")
    print(f"{'='*70}")
    print(f"输入代码：{stock_code}")
    
    # 调用函数
    result = get_stock_price_fixed(stock_code)
    
    # 输出结果
    print(f"\n最终结果:")
    import json
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
