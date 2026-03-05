#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
静默测试 - 直接保存 JSON 结果
"""

import json
import urllib.request
from datetime import datetime

code = '300442'
market = 'sz'

result = {
    'code': code,
    'name': '润泽科技',
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'tests': []
}

# 1. 腾讯财经 (基准)
try:
    url1 = f"http://qt.gtimg.cn/q={market}{code}"
    resp1 = urllib.request.urlopen(urllib.request.Request(url1, headers={'User-Agent':'Mozilla/5.0'}), timeout=5)
    parts = resp1.read().decode('gbk').split('~')
    tencent_price = float(parts[3])
    result['tests'].append({'source':'tencent', 'success':True, 'price':tencent_price, 'is_benchmark':True})
except Exception as e:
    result['tests'].append({'source':'tencent', 'success':False, 'error':str(e)})
    tencent_price = 0

# 2. 新浪财经
try:
    url2 = f"http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol={market}{code}&scale=240&ma=no&datalen=5"
    resp2 = urllib.request.urlopen(urllib.request.Request(url2, headers={'User-Agent':'Mozilla/5.0'}), timeout=10)
    data2 = json.loads(resp2.read().decode('utf-8'))
    sina_price = float(data2[-1]['close']) if data2 else 0
    deviation = ((sina_price - tencent_price) / tencent_price) * 100 if tencent_price and sina_price else 0
    result['tests'].append({
        'source':'sina', 
        'success':True, 
        'price':sina_price, 
        'deviation':deviation,
        'accurate':abs(deviation)<0.5
    })
except Exception as e:
    result['tests'].append({'source':'sina', 'success':False, 'error':str(e)})

# 3. 网易财经
try:
    url3 = f"http://api.money.126.net/data/feed/{market}{code},money.api.del?callback=callback"
    resp3 = urllib.request.urlopen(urllib.request.Request(url3, headers={'User-Agent':'Mozilla/5.0'}), timeout=10)
    text3 = resp3.read().decode('utf-8')
    if text3.startswith('callback('):
        text3 = text3[9:-1]
    data3 = json.loads(text3)
    if data3 and 'data' in data3:
        prices = [float(k['close']) for k in data3['data'].values() if k.get('close')]
        netease_price = prices[-1] if prices else 0
        deviation = ((netease_price - tencent_price) / tencent_price) * 100 if tencent_price and netease_price else 0
        result['tests'].append({
            'source':'netease', 
            'success':True, 
            'price':netease_price, 
            'deviation':deviation,
            'accurate':abs(deviation)<0.5
        })
    else:
        result['tests'].append({'source':'netease', 'success':False, 'error':'No data'})
except Exception as e:
    result['tests'].append({'source':'netease', 'success':False, 'error':str(e)})

# 4. 东方财富
try:
    secid = f"0.{code}"
    url4 = f"http://push2.eastmoney.com/api/qt/stock/get?secid={secid}&fields=f43,f44,f45,f46,f47,f48,f169,f170"
    resp4 = urllib.request.urlopen(urllib.request.Request(url4, headers={'User-Agent':'Mozilla/5.0'}), timeout=5)
    data4 = json.loads(resp4.read().decode('utf-8'))
    em_price = data4['data']['f43'] / 100 if data4.get('data') else 0
    deviation = ((em_price - tencent_price) / tencent_price) * 100 if tencent_price and em_price else 0
    result['tests'].append({
        'source':'eastmoney', 
        'success':True, 
        'price':em_price, 
        'deviation':deviation,
        'accurate':abs(deviation)<0.5
    })
except Exception as e:
    result['tests'].append({'source':'eastmoney', 'success':False, 'error':str(e)})

# 保存结果
with open(f'{code}_validation.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f'[OK] {code} validation saved')
