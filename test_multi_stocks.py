#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多股票数据源验证测试
测试对象：新浪 K 线 vs 腾讯价格
验证：数据一致性、准确性
"""

import json
import urllib.request
from datetime import datetime

test_stocks = [
    {'code': '300442', 'name': '润泽科技'},
    {'code': '300136', 'name': '信维通信'},
    {'code': '600498', 'name': '烽火通信'}
]

results = []

print("=" * 70)
print("多股票数据源验证测试")
print("=" * 70)
print(f"测试时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"测试股票：{len(test_stocks)}只")
print("=" * 70)

for stock in test_stocks:
    code = stock['code']
    name = stock['name']
    market = 'sh' if code.startswith('6') else 'sz'
    
    print(f"\n[{code}] {name}")
    print("-" * 50)
    
    result = {
        'code': code,
        'name': name,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'tests': []
    }
    
    # 1. 腾讯财经 (实时价格)
    try:
        url1 = f"http://qt.gtimg.cn/q={market}{code}"
        resp1 = urllib.request.urlopen(
            urllib.request.Request(url1, headers={'User-Agent': 'Mozilla/5.0'}), 
            timeout=5
        )
        parts = resp1.read().decode('gbk').split('~')
        tencent_price = float(parts[3])
        
        result['tests'].append({
            'source': 'tencent',
            'success': True,
            'price': tencent_price,
            'type': 'realtime'
        })
        print(f"  腾讯财经：{tencent_price:.2f}元 [OK]")
    except Exception as e:
        result['tests'].append({'source': 'tencent', 'success': False, 'error': str(e)})
        print(f"  腾讯财经：[FAIL] {e}")
        tencent_price = 0
    
    # 2. 新浪财经 (K 线最新价)
    try:
        url2 = f"http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol={market}{code}&scale=240&ma=no&datalen=1"
        resp2 = urllib.request.urlopen(
            urllib.request.Request(url2, headers={'User-Agent': 'Mozilla/5.0'}), 
            timeout=10
        )
        data2 = json.loads(resp2.read().decode('utf-8'))
        sina_price = float(data2[-1]['close']) if data2 else 0
        
        # 计算偏差
        deviation = ((sina_price - tencent_price) / tencent_price) * 100 if tencent_price and sina_price else 0
        is_accurate = abs(deviation) < 0.5  # 偏差<0.5% 视为准确
        
        result['tests'].append({
            'source': 'sina',
            'success': True,
            'price': sina_price,
            'type': 'kline',
            'deviation': deviation,
            'accurate': is_accurate
        })
        
        status = "[OK]" if is_accurate else "[WARN]"
        print(f"  新浪财经：{sina_price:.2f}元 {status} (偏差：{deviation:+.3f}%)")
    except Exception as e:
        result['tests'].append({'source': 'sina', 'success': False, 'error': str(e)})
        print(f"  新浪财经：[FAIL] {e}")
    
    results.append(result)
    print()

# 汇总报告
print("=" * 70)
print("测试汇总报告")
print("=" * 70)

total_tests = 0
success_tests = 0
accurate_tests = 0

for r in results:
    for test in r['tests']:
        total_tests += 1
        if test['success']:
            success_tests += 1
        if test.get('accurate', False):
            accurate_tests += 1

print(f"\n总测试数：{total_tests}")
print(f"成功数：{success_tests} ({success_tests/total_tests*100:.1f}%)")
print(f"准确数：{accurate_tests} ({accurate_tests/total_tests*100:.1f}%)")

# 分数据源统计
print("\n分数据源统计:")
source_stats = {}
for r in results:
    for test in r['tests']:
        source = test['source']
        if source not in source_stats:
            source_stats[source] = {'total': 0, 'success': 0, 'accurate': 0}
        source_stats[source]['total'] += 1
        if test['success']:
            source_stats[source]['success'] += 1
        if test.get('accurate', False):
            source_stats[source]['accurate'] += 1

for source, stats in source_stats.items():
    success_rate = stats['success'] / stats['total'] * 100
    accurate_rate = stats['accurate'] / stats['total'] * 100 if stats['total'] > 0 else 0
    print(f"  {source}: 成功率{success_rate:.0f}%, 准确率{accurate_rate:.0f}%")

# 结论
print("\n" + "=" * 70)
if accurate_tests == total_tests:
    print("结论：所有数据源测试通过，数据 100% 准确！")
    print("建议：可以继续使用当前数据源组合")
else:
    print("结论：部分数据源存在问题，需要修复")
    print("建议：优先使用通过率高的数据源")
print("=" * 70)

# 保存结果
with open('multi_stock_validation.json', 'w', encoding='utf-8') as f:
    json.dump({
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'total_stocks': len(test_stocks),
        'results': results,
        'summary': {
            'total_tests': total_tests,
            'success_tests': success_tests,
            'accurate_tests': accurate_tests,
            'source_stats': source_stats
        }
    }, f, ensure_ascii=False, indent=2)

print(f"\n[OK] 结果已保存：multi_stock_validation.json")
