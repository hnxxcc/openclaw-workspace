#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票数据获取 - 腾讯财经版
尝试不同的数据源
"""

import sys
import io
import re
import urllib.request
from playwright.sync_api import sync_playwright

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


def get_from_tencent(code):
    """从腾讯财经获取"""
    market = 'sh' if code.startswith('6') else 'sz'
    url = f'http://qt.gtimg.cn/q={market}{code}'
    
    print(f"腾讯财经：{url}")
    
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
        })
        resp = urllib.request.urlopen(req, timeout=10)
        text = resp.read().decode('gbk')
        
        # 解析：v_sh600498~51~烽火通信~600498~56.71~...
        parts = text.split('~')
        if len(parts) >= 6:
            name = parts[2]
            price = float(parts[3])
            change_pct = parts[32] if len(parts) > 32 else 'N/A'
            
            print(f"✅ 腾讯：{name} - {price}元 ({change_pct}%)")
            return {'success': True, 'source': 'tencent', 'price': price, 'change_pct': change_pct}
    except Exception as e:
        print(f"❌ 腾讯失败：{str(e)[:50]}")
    
    return None


def get_from_sina(code):
    """从新浪财经获取"""
    market = 'sh' if code.startswith('6') else 'sz'
    url = f'http://hq.sinajs.cn/list={market}{code}'
    
    print(f"新浪财经：{url}")
    
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
        })
        resp = urllib.request.urlopen(req, timeout=10)
        text = resp.read().decode('gbk')
        
        # 解析：var hq_str_sh600498="名称，开盘，收盘，当前价，..."
        if '"' in text:
            data = text.split('"')[1].split(',')
            if len(data) >= 4:
                name = data[0]
                current = float(data[3]) if data[3] else 0
                prev_close = float(data[2]) if data[2] else 0
                change = ((current - prev_close) / prev_close * 100) if prev_close else 0
                
                print(f"✅ 新浪：{name} - {current}元 ({change:+.2f}%)")
                return {'success': True, 'source': 'sina', 'price': current, 'change_pct': f"{change:+.2f}%"}
    except Exception as e:
        print(f"❌ 新浪失败：{str(e)[:50]}")
    
    return None


def main():
    if len(sys.argv) < 2:
        code = '300383'
    else:
        code = sys.argv[1]
    
    print(f"=" * 60)
    print(f"测试多数据源 - {code}")
    print(f"=" * 60)
    
    # 尝试腾讯
    tencent = get_from_tencent(code)
    if tencent:
        return tencent
    
    # 尝试新浪
    sina = get_from_sina(code)
    if sina:
        return sina
    
    print("\n❌ 所有数据源失败")
    return {'error': 'All sources failed'}


if __name__ == '__main__':
    import json
    result = main()
    print(f"\n最终：{json.dumps(result, ensure_ascii=False, indent=2)}")
