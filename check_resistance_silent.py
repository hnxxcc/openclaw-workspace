#!/usr/bin/env python3
import json, urllib.request

code = '300136'
url = f"http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol=sz{code}&scale=240&ma=no&datalen=60"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
resp = urllib.request.urlopen(req, timeout=10)
kline = json.loads(resp.read().decode('utf-8'))

high_20 = max(float(k['high']) for k in kline[-20:])
high_60 = max(float(k['high']) for k in kline)
current = float(kline[-1]['close'])

result = {
    'current': current,
    'high_20d': high_20,
    'high_60d': high_60,
    'r1': high_20 * 1.05,
    'r2': high_20 * 1.10
}

with open('resistance_check.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print('OK')
