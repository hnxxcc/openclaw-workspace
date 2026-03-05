#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Playwright 股票数据抓取 - 测试调试版
详细输出所有获取的数据，用于调试
"""

import sys
import io
from playwright.sync_api import sync_playwright

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


def test_stock_grab(code):
    """测试抓取股票数据"""
    
    market = 'sh' if code.startswith('6') else 'sz'
    url = f'https://quote.eastmoney.com/{market}{code}.html'
    
    print("=" * 70)
    print(f"🧪 Playwright 抓取测试 - {code}")
    print("=" * 70)
    print(f"URL: {url}")
    print()
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--disable-gpu', '--no-sandbox'])
            page = browser.new_page()
            
            # 1. 加载页面
            print("1️⃣ 加载页面...")
            page.goto(url, wait_until='domcontentloaded', timeout=15000)
            page.wait_for_timeout(5000)  # 等待 5 秒让动态内容加载
            print("✅ 页面加载完成")
            
            # 2. 获取页面标题
            print("\n2️⃣ 页面标题:")
            title = page.title()
            print(f"   {title}")
            
            # 3. 获取所有可能的价格元素
            print("\n3️⃣ 尝试获取价格...")
            
            # 所有可能的选择器
            selectors = [
                '.hq-h1 .price',
                '.quote-price',
                '.price',
                '[class*="price"]',
                'div.price',
                'span.price',
                'em.price',
                '.hq-price',
                '[data-price]',
            ]
            
            prices_found = []
            
            for i, sel in enumerate(selectors, 1):
                try:
                    els = page.query_selector_all(sel)
                    if els:
                        print(f"\n   选择器 {i}: '{sel}'")
                        print(f"   找到 {len(els)} 个元素")
                        for j, el in enumerate(els[:3], 1):  # 只显示前 3 个
                            text = el.inner_text().strip()
                            print(f"   元素 {j}: {text}")
                            
                            # 尝试解析为价格
                            try:
                                # 清理文本
                                clean_text = text.replace(',', '').replace('元', '').replace('￥', '').strip()
                                price = float(clean_text)
                                
                                # 验证是否为合理价格 (1-10000 元)
                                if 1 < price < 10000:
                                    prices_found.append({
                                        'selector': sel,
                                        'price': price,
                                        'raw': text
                                    })
                                    print(f"   ✅ 有效价格：{price}")
                            except:
                                pass
                except Exception as e:
                    print(f"   ❌ 选择器 '{sel}' 失败：{str(e)[:50]}")
            
            # 4. 获取涨跌幅
            print("\n4️⃣ 尝试获取涨跌幅...")
            
            change_selectors = [
                '.hq-ch .change',
                '[class*="change"]',
                '.quote-change',
                'font[color="red"]',
                'font[color="green"]',
            ]
            
            for sel in change_selectors:
                try:
                    els = page.query_selector_all(sel)
                    if els:
                        print(f"\n   选择器：'{sel}' - 找到 {len(els)} 个元素")
                        for el in els[:2]:
                            text = el.inner_text().strip()
                            print(f"   元素：{text}")
                except:
                    pass
            
            # 5. 获取页面所有文本（前 2000 字符）
            print("\n5️⃣ 页面文本摘要...")
            body_text = page.text_content('body')
            print(f"   总长度：{len(body_text)} 字符")
            
            # 查找价格相关文本
            import re
            price_pattern = r'\d+\.\d+\s*元'
            matches = re.findall(price_pattern, body_text[:5000])
            if matches:
                print(f"   找到价格格式：{matches[:10]}")
            
            # 6. 截图（可选）
            # print("\n6️⃣ 保存截图...")
            # page.screenshot(path=f'{code}_test.png')
            # print(f"   已保存到 {code}_test.png")
            
            browser.close()
            
            # 7. 总结
            print("\n" + "=" * 70)
            print("📊 测试结果总结")
            print("=" * 70)
            
            if prices_found:
                print(f"\n✅ 找到 {len(prices_found)} 个有效价格:")
                for p in prices_found:
                    print(f"   - {p['price']} 元 (选择器：{p['selector']})")
                
                # 检查价格一致性
                unique_prices = set(p['price'] for p in prices_found)
                if len(unique_prices) == 1:
                    print(f"\n✅ 所有价格一致：{list(unique_prices)[0]} 元")
                    return {'success': True, 'price': list(unique_prices)[0], 'code': code}
                else:
                    print(f"\n⚠️ 价格不一致：{unique_prices}")
                    return {'success': False, 'error': 'Price mismatch', 'prices': list(unique_prices)}
            else:
                print(f"\n❌ 未找到有效价格")
                return {'success': False, 'error': 'No valid price found'}
                
    except Exception as e:
        print(f"\n❌ 错误：{str(e)}")
        return {'success': False, 'error': str(e)}


def main():
    if len(sys.argv) < 2:
        code = '300383'  # 光环新网
    else:
        code = sys.argv[1]
    
    result = test_stock_grab(code)
    
    print("\n" + "=" * 70)
    print("最终结果:")
    import json
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print("=" * 70)


if __name__ == '__main__':
    main()
