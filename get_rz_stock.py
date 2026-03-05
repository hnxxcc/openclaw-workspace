#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
获取润泽科技 (300442) 股票数据
"""

import urllib.request
import json
import sys
import io
from datetime import datetime

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def fetch_rz_data():
    """从多个源获取润泽科技数据"""
    stock_code = 'sz300442'
    stock_name = '润泽科技'
    
    results = []
    
    # 尝试腾讯财经
    try:
        url = f"http://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param={stock_code},real"
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        })
        response = urllib.request.urlopen(req, timeout=10)
        data = response.read().decode('utf-8')
        json_data = json.loads(data)
        
        if 'data' in json_data and stock_code in json_data['data']:
            stock_data = json_data['data'][stock_code]
            if 'qt' in stock_data and stock_code in stock_data['qt']:
                qt = stock_data['qt'][stock_code]
                results.append({
                    '源': '腾讯财经',
                    '名称': qt[0] if len(qt) > 0 else 'N/A',
                    '当前价': float(qt[1]) if len(qt) > 1 and qt[1] else 0,
                    '涨跌额': float(qt[2]) if len(qt) > 2 and qt[2] else 0,
                    '涨跌幅': float(qt[3]) if len(qt) > 3 and qt[3] else 0,
                })
    except Exception as e:
        results.append({'源': '腾讯财经', '错误': str(e)})
    
    # 尝试新浪财经
    try:
        url = f"http://hq.sinajs.cn/list={stock_code}"
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0',
        })
        response = urllib.request.urlopen(req, timeout=5)
        data = response.read().decode('gbk')
        
        if '=' in data:
            values = data.split('=')[1].strip('"').split(',')
            results.append({
                '源': '新浪财经',
                '名称': values[0] if len(values) > 0 else 'N/A',
                '当前价': float(values[3]) if len(values) > 3 and values[3] else 0,
                '昨收': float(values[2]) if len(values) > 2 and values[2] else 0,
                '今开': float(values[1]) if len(values) > 1 and values[1] else 0,
                '最高': float(values[4]) if len(values) > 4 and values[4] else 0,
                '最低': float(values[5]) if len(values) > 5 and values[5] else 0,
            })
    except Exception as e:
        results.append({'源': '新浪财经', '错误': str(e)})
    
    # 输出结果
    print("=" * 60)
    print(f"润泽科技 (300442) - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 60)
    
    for result in results:
        print(f"\n{result['源']}:")
        for key, value in result.items():
            if key != '源':
                print(f"  {key}: {value}")
    
    return results

if __name__ == '__main__':
    fetch_rz_data()
