#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据源准确性验证测试
测试对象：新浪、腾讯、网易、东方财富
验证内容：数据准确性、完整性、响应速度
"""

import json
import urllib.request
import time
from datetime import datetime
from typing import Dict, List

class DataSourceValidator:
    """数据源验证器"""
    
    def __init__(self, code: str, test_name: str = ''):
        self.code = code
        self.market = 'sh' if code.startswith('6') else 'sz'
        self.test_name = test_name
        self.results = []
        
    def get_known_price(self) -> float:
        """获取已知准确价格（用于验证）"""
        # 这里使用腾讯财经作为基准（已验证准确）
        url = f"http://qt.gtimg.cn/q={self.market}{self.code}"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            resp = urllib.request.urlopen(req, timeout=5)
            parts = resp.read().decode('gbk').split('~')
            if len(parts) >= 4:
                return float(parts[3])
        except:
            pass
        return 0.0
    
    def test_sina(self) -> Dict:
        """测试新浪财经"""
        start_time = time.time()
        url = f"http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol={self.market}{self.code}&scale=240&ma=no&datalen=5"
        
        result = {
            'source': 'sina',
            'type': 'kline',
            'success': False,
            'response_time': 0,
            'data_count': 0,
            'last_price': 0,
            'error': None
        }
        
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            resp = urllib.request.urlopen(req, timeout=10)
            data = json.loads(resp.read().decode('utf-8'))
            
            result['success'] = True
            result['response_time'] = time.time() - start_time
            result['data_count'] = len(data)
            if data:
                result['last_price'] = float(data[-1]['close'])
            
        except Exception as e:
            result['error'] = str(e)
            result['response_time'] = time.time() - start_time
        
        return result
    
    def test_tencent(self) -> Dict:
        """测试腾讯财经"""
        start_time = time.time()
        url = f"http://qt.gtimg.cn/q={self.market}{self.code}"
        
        result = {
            'source': 'tencent',
            'type': 'realtime',
            'success': False,
            'response_time': 0,
            'price': 0,
            'error': None
        }
        
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            resp = urllib.request.urlopen(req, timeout=5)
            parts = resp.read().decode('gbk').split('~')
            
            if len(parts) >= 4:
                result['success'] = True
                result['price'] = float(parts[3])
                result['response_time'] = time.time() - start_time
            
        except Exception as e:
            result['error'] = str(e)
            result['response_time'] = time.time() - start_time
        
        return result
    
    def test_netease(self) -> Dict:
        """测试网易财经"""
        start_time = time.time()
        url = f"http://api.money.126.net/data/feed/{self.market}{self.code},money.api.del?start=20250101&end=20260303&callback=callback"
        
        result = {
            'source': 'netease',
            'type': 'kline',
            'success': False,
            'response_time': 0,
            'data_count': 0,
            'last_price': 0,
            'error': None
        }
        
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            resp = urllib.request.urlopen(req, timeout=10)
            text = resp.read().decode('utf-8')
            
            if text.startswith('callback('):
                text = text[9:-1]
            
            data = json.loads(text)
            
            if data and 'data' in data:
                prices = []
                for date, k in data['data'].items():
                    if k.get('close'):
                        prices.append(float(k['close']))
                
                result['success'] = True
                result['response_time'] = time.time() - start_time
                result['data_count'] = len(prices)
                if prices:
                    result['last_price'] = prices[-1]
            
        except Exception as e:
            result['error'] = str(e)
            result['response_time'] = time.time() - start_time
        
        return result
    
    def test_eastmoney(self) -> Dict:
        """测试东方财富"""
        start_time = time.time()
        secid = f"1.{self.code}" if self.code.startswith('6') else f"0.{self.code}"
        url = f"http://push2.eastmoney.com/api/qt/stock/get?secid={secid}&fields=f43,f44,f45,f46,f47,f48,f169,f170"
        
        result = {
            'source': 'eastmoney',
            'type': 'realtime',
            'success': False,
            'response_time': 0,
            'price': 0,
            'error': None
        }
        
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            resp = urllib.request.urlopen(req, timeout=5)
            data = json.loads(resp.read().decode('utf-8'))
            
            if data.get('data'):
                d = data['data']
                result['success'] = True
                result['price'] = d.get('f43', 0) / 100
                result['response_time'] = time.time() - start_time
            
        except Exception as e:
            result['error'] = str(e)
            result['response_time'] = time.time() - start_time
        
        return result
    
    def validate_accuracy(self) -> Dict:
        """验证数据准确性"""
        # 获取基准价格
        benchmark_price = self.get_known_price()
        
        # 测试所有数据源
        sina_result = self.test_sina()
        tencent_result = self.test_tencent()
        netease_result = self.test_netease()
        eastmoney_result = self.test_eastmoney()
        
        # 验证准确性
        validation = {
            'code': self.code,
            'benchmark_price': benchmark_price,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'tests': [sina_result, tencent_result, netease_result, eastmoney_result],
            'accuracy': {}
        }
        
        # 计算偏差
        if benchmark_price > 0:
            for test in validation['tests']:
                if test['success']:
                    if test['type'] == 'realtime':
                        price = test['price']
                    else:
                        price = test['last_price']
                    
                    deviation = ((price - benchmark_price) / benchmark_price) * 100
                    validation['accuracy'][test['source']] = {
                        'price': price,
                        'deviation': deviation,
                        'accurate': abs(deviation) < 0.5  # 偏差<0.5% 视为准确
                    }
        
        return validation
    
    def run_full_test(self) -> Dict:
        """运行完整测试"""
        print("=" * 70)
        print(f"数据源验证测试 - {self.code} {self.test_name}")
        print("=" * 70)
        
        validation = self.validate_accuracy()
        
        print(f"\n基准价格：{validation['benchmark_price']:.2f}元")
        print(f"测试时间：{validation['timestamp']}")
        
        print("\n测试结果:")
        for test in validation['tests']:
            status = "✅" if test['success'] else "❌"
            print(f"\n  {status} {test['source']} ({test['type']})")
            print(f"     响应时间：{test['response_time']:.3f}秒")
            if test['success']:
                if test['type'] == 'realtime':
                    print(f"     价格：{test['price']:.2f}元")
                else:
                    print(f"     数据条数：{test['data_count']}")
                    print(f"     最新价：{test['last_price']:.2f}元")
            else:
                print(f"     错误：{test['error']}")
        
        print("\n准确性验证:")
        for source, acc in validation['accuracy'].items():
            status = "✅" if acc['accurate'] else "⚠️"
            print(f"  {status} {source}: {acc['price']:.2f}元 (偏差：{acc['deviation']:+.3f}%)")
        
        # 保存结果
        with open(f'{self.code}_validation.json', 'w', encoding='utf-8') as f:
            json.dump(validation, f, ensure_ascii=False, indent=2)
        
        print(f"\n[OK] 结果已保存：{self.code}_validation.json")
        print("=" * 70)
        
        return validation


def test_all_stocks():
    """测试所有股票"""
    test_cases = [
        {'code': '300442', 'name': '润泽科技'},
        {'code': '300136', 'name': '信维通信'},
        {'code': '600498', 'name': '烽火通信'}
    ]
    
    all_results = []
    
    for test in test_cases:
        validator = DataSourceValidator(test['code'], test['name'])
        result = validator.run_full_test()
        all_results.append(result)
        print()
    
    # 汇总报告
    print("=" * 70)
    print("数据源验证汇总报告")
    print("=" * 70)
    
    total_tests = 0
    success_tests = 0
    accurate_tests = 0
    
    for result in all_results:
        for test in result['tests']:
            total_tests += 1
            if test['success']:
                success_tests += 1
            if result['accuracy'].get(test['source'], {}).get('accurate', False):
                accurate_tests += 1
    
    print(f"\n总测试数：{total_tests}")
    print(f"成功数：{success_tests} ({success_tests/total_tests*100:.1f}%)")
    print(f"准确数：{accurate_tests} ({accurate_tests/total_tests*100:.1f}%)")
    
    print("\n各数据源表现:")
    source_stats = {}
    for result in all_results:
        for test in result['tests']:
            source = test['source']
            if source not in source_stats:
                source_stats[source] = {'total': 0, 'success': 0, 'accurate': 0}
            source_stats[source]['total'] += 1
            if test['success']:
                source_stats[source]['success'] += 1
            if result['accuracy'].get(source, {}).get('accurate', False):
                source_stats[source]['accurate'] += 1
    
    for source, stats in source_stats.items():
        success_rate = stats['success']/stats['total']*100
        accurate_rate = stats['accurate']/stats['total']*100
        print(f"  {source}: 成功率{success_rate:.0f}%, 准确率{accurate_rate:.0f}%")
    
    print("=" * 70)
    
    # 保存汇总
    with open('validation_summary.json', 'w', encoding='utf-8') as f:
        json.dump({
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_tests': total_tests,
            'success_tests': success_tests,
            'accurate_tests': accurate_tests,
            'source_stats': source_stats
        }, f, ensure_ascii=False, indent=2)
    
    print(f"\n[OK] 汇总已保存：validation_summary.json")


if __name__ == '__main__':
    test_all_stocks()
