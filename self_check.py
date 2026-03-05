#!/usr/bin/env python3
import sys
import json
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')

test_stocks = ['300136', '600498', '002471']
results = []

for code in test_stocks:
    try:
        # 腾讯接口
        import requests
        r = requests.get(f'http://qt.gtimg.cn/q=sz{code}', timeout=5)
        if r.status_code == 200 and 'v_sz' in r.text:
            parts = r.text.split('~')
            if len(parts) > 35:
                price = float(parts[3])
                yesterday = float(parts[4])
                change_pct = ((price - yesterday) / yesterday) * 100
                results.append({
                    'code': code,
                    'source': 'tencent',
                    'price': price,
                    'change_pct': round(change_pct, 2),
                    'status': 'OK'
                })
            else:
                results.append({'code': code, 'source': 'tencent', 'status': 'FAIL', 'reason': 'parse error'})
        else:
            results.append({'code': code, 'source': 'tencent', 'status': 'FAIL', 'reason': 'http error'})
    except Exception as e:
        results.append({'code': code, 'source': 'tencent', 'status': 'FAIL', 'reason': str(e)})

report = {
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'test_stocks': test_stocks,
    'results': results,
    'success_count': sum(1 for r in results if r['status'] == 'OK'),
    'fail_count': sum(1 for r in results if r['status'] == 'FAIL')
}

with open('self_check_result.json', 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

with open('self_check_output.txt', 'w', encoding='utf-8') as f:
    f.write(f"OK: {report['success_count']}/{len(test_stocks)}")
