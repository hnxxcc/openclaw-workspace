#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据源持续测试和优化系统
功能：
1. 自动测试所有数据源
2. 验证数据准确性
3. 记录测试结果
4. 生成优化建议
"""

import json
import urllib.request
from datetime import datetime
from typing import Dict, List

class DataSourceTester:
    """数据源测试器"""
    
    def __init__(self):
        self.test_stocks = [
            {'code': '300442', 'name': '润泽科技'},
            {'code': '300136', 'name': '信维通信'},
            {'code': '600498', 'name': '烽火通信'},
            {'code': '300383', 'name': '光环新网'},
            {'code': '000988', 'name': '华工科技'},
            {'code': '002281', 'name': '光迅科技'},
            {'code': '003009', 'name': '中天火箭'},
        ]
        self.results = []
        
    def test_sina_kline(self, code: str, market: str) -> Dict:
        """测试新浪 K 线数据"""
        url = f"http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol={market}{code}&scale=240&ma=no&datalen=1"
        
        result = {'source': 'sina', 'type': 'kline', 'success': False, 'price': 0, 'error': None}
        
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            resp = urllib.request.urlopen(req, timeout=10)
            data = json.loads(resp.read().decode('utf-8'))
            
            if data:
                result['success'] = True
                result['price'] = float(data[-1]['close'])
        except Exception as e:
            result['error'] = str(e)
        
        return result
    
    def test_tencent_price(self, code: str, market: str) -> Dict:
        """测试腾讯实时价格"""
        url = f"http://qt.gtimg.cn/q={market}{code}"
        
        result = {'source': 'tencent', 'type': 'realtime', 'success': False, 'price': 0, 'error': None}
        
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            resp = urllib.request.urlopen(req, timeout=5)
            parts = resp.read().decode('gbk').split('~')
            
            if len(parts) >= 4:
                result['success'] = True
                result['price'] = float(parts[3])
        except Exception as e:
            result['error'] = str(e)
        
        return result
    
    def validate_accuracy(self, sina_price: float, tencent_price: float) -> Dict:
        """验证数据准确性"""
        if sina_price > 0 and tencent_price > 0:
            deviation = ((sina_price - tencent_price) / tencent_price) * 100
            return {
                'deviation': deviation,
                'accurate': abs(deviation) < 0.5  # 偏差<0.5% 视为准确
            }
        return {'deviation': 0, 'accurate': False}
    
    def test_all_stocks(self) -> List[Dict]:
        """测试所有股票"""
        print("=" * 70)
        print("数据源持续测试系统")
        print("=" * 70)
        print(f"测试时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"测试股票：{len(self.test_stocks)}只")
        print("=" * 70)
        
        all_results = []
        
        for stock in self.test_stocks:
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
            
            # 测试腾讯
            tencent_result = self.test_tencent_price(code, market)
            result['tests'].append(tencent_result)
            
            if tencent_result['success']:
                print(f"  腾讯财经：{tencent_result['price']:.2f}元 [OK]")
            else:
                print(f"  腾讯财经：[FAIL] {tencent_result['error']}")
            
            # 测试新浪
            sina_result = self.test_sina_kline(code, market)
            result['tests'].append(sina_result)
            
            if sina_result['success']:
                # 验证准确性
                validation = self.validate_accuracy(sina_result['price'], tencent_result['price'])
                sina_result['deviation'] = validation['deviation']
                sina_result['accurate'] = validation['accurate']
                
                status = "[OK]" if validation['accurate'] else "[WARN]"
                print(f"  新浪财经：{sina_result['price']:.2f}元 {status} (偏差：{validation['deviation']:+.3f}%)")
            else:
                print(f"  新浪财经：[FAIL] {sina_result['error']}")
            
            all_results.append(result)
            print()
        
        self.results = all_results
        return all_results
    
    def generate_report(self) -> Dict:
        """生成测试报告"""
        if not self.results:
            return {}
        
        total_tests = 0
        success_tests = 0
        accurate_tests = 0
        
        source_stats = {}
        
        for r in self.results:
            for test in r['tests']:
                total_tests += 1
                if test['success']:
                    success_tests += 1
                if test.get('accurate', False):
                    accurate_tests += 1
                
                # 统计数据源
                source = test['source']
                if source not in source_stats:
                    source_stats[source] = {'total': 0, 'success': 0, 'accurate': 0}
                source_stats[source]['total'] += 1
                if test['success']:
                    source_stats[source]['success'] += 1
                if test.get('accurate', False):
                    source_stats[source]['accurate'] += 1
        
        report = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_stocks': len(self.test_stocks),
            'total_tests': total_tests,
            'success_tests': success_tests,
            'accurate_tests': accurate_tests,
            'success_rate': (success_tests / total_tests * 100) if total_tests > 0 else 0,
            'accurate_rate': (accurate_tests / total_tests * 100) if total_tests > 0 else 0,
            'source_stats': source_stats,
            'results': self.results
        }
        
        return report
    
    def print_summary(self, report: Dict):
        """打印汇总报告"""
        print("=" * 70)
        print("测试汇总报告")
        print("=" * 70)
        
        print(f"\n总测试数：{report['total_tests']}")
        print(f"成功数：{report['success_tests']} ({report['success_rate']:.1f}%)")
        print(f"准确数：{report['accurate_tests']} ({report['accurate_rate']:.1f}%)")
        
        print("\n分数据源统计:")
        for source, stats in report['source_stats'].items():
            success_rate = stats['success'] / stats['total'] * 100 if stats['total'] > 0 else 0
            accurate_rate = stats['accurate'] / stats['total'] * 100 if stats['total'] > 0 else 0
            print(f"  {source}: 成功率{success_rate:.0f}%, 准确率{accurate_rate:.0f}%")
        
        print("\n" + "=" * 70)
        if report['accurate_rate'] >= 99:
            print("结论：所有数据源测试通过，数据 100% 准确！")
            print("建议：可以继续使用当前数据源组合")
        elif report['accurate_rate'] >= 95:
            print("结论：大部分数据源准确， minor 问题")
            print("建议：关注准确率较低的数据源")
        else:
            print("结论：部分数据源存在问题，需要修复")
            print("建议：优先使用通过率高的数据源")
        print("=" * 70)
    
    def save_report(self, report: Dict):
        """保存报告"""
        with open('data_source_test_report.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"\n[OK] 报告已保存：data_source_test_report.json")
    
    def run_full_test(self):
        """运行完整测试流程"""
        # 测试
        self.test_all_stocks()
        
        # 生成报告
        report = self.generate_report()
        
        # 打印汇总
        self.print_summary(report)
        
        # 保存报告
        self.save_report(report)
        
        return report


if __name__ == '__main__':
    tester = DataSourceTester()
    report = tester.run_full_test()
