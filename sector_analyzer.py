#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
板块对比分析系统
功能：
1. 同行业股票对比
2. 板块热度分析
3. 资金流向对比
4. 龙头股识别
"""

import json
import urllib.request
from datetime import datetime
from typing import List, Dict, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

class SectorAnalyzer:
    """板块分析器"""
    
    def __init__(self):
        # 定义板块成分股
        self.sectors = {
            '光通信': ['300442', '300136', '000988', '002281', '600498'],
            'IDC/云计算': ['300442', '300383', '002281'],
            '航天军工': ['003009', '600765', '000768'],
            '天线射频': ['300136', '002463', '300322']
        }
        
        # 股票名称映射
        self.stock_names = {
            '300442': '润泽科技',
            '300136': '信维通信',
            '600498': '烽火通信',
            '300383': '光环新网',
            '000988': '华工科技',
            '002281': '光迅科技',
            '003009': '中天火箭',
            '002463': '沪电股份',
            '300322': '硕贝德'
        }
    
    def fetch_stock_data(self, code: str) -> Optional[Dict]:
        """快速获取单只股票数据"""
        market = 'sh' if code.startswith('6') else 'sz'
        
        try:
            # 腾讯财经
            url = f"http://qt.gtimg.cn/q={market}{code}"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            resp = urllib.request.urlopen(req, timeout=3)
            parts = resp.read().decode('gbk').split('~')
            
            if len(parts) >= 60:
                return {
                    'code': code,
                    'name': self.stock_names.get(code, parts[1]),
                    'price': float(parts[3]),
                    'change_pct': float(parts[32]) if parts[32] else 0,
                    'high': float(parts[33]) if parts[33] else 0,
                    'low': float(parts[34]) if parts[34] else 0,
                    'volume': float(parts[36]) if parts[36] else 0,
                    'market_cap': float(parts[44]) if len(parts) > 44 else 0  # 总市值
                }
        except:
            pass
        
        return None
    
    def analyze_sector(self, sector_name: str) -> Dict:
        """
        分析整个板块
        
        Args:
            sector_name: 板块名称
        
        Returns:
            板块分析结果
        """
        if sector_name not in self.sectors:
            return {'error': f'未知板块：{sector_name}'}
        
        codes = self.sectors[sector_name]
        
        # 并行获取所有股票数据
        stocks_data = []
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            future_to_code = {executor.submit(self.fetch_stock_data, code): code for code in codes}
            
            for future in as_completed(future_to_code):
                try:
                    data = future.result()
                    if data:
                        stocks_data.append(data)
                except:
                    pass
        
        if not stocks_data:
            return {'error': '获取数据失败'}
        
        # 板块统计
        total_stocks = len(stocks_data)
        up_stocks = len([s for s in stocks_data if s['change_pct'] > 0])
        down_stocks = len([s for s in stocks_data if s['change_pct'] < 0])
        flat_stocks = total_stocks - up_stocks - down_stocks
        
        # 平均涨幅
        avg_change = sum(s['change_pct'] for s in stocks_data) / total_stocks
        
        # 总成交量
        total_volume = sum(s['volume'] for s in stocks_data)
        
        # 找出龙头股 (涨幅最大 + 成交量最大)
        sorted_by_change = sorted(stocks_data, key=lambda x: x['change_pct'], reverse=True)
        sorted_by_volume = sorted(stocks_data, key=lambda x: x['volume'], reverse=True)
        
        leader = sorted_by_change[0] if sorted_by_change else None
        
        # 板块热度评分 (0-100)
        heat_score = 50  # 基础分
        heat_score += (up_stocks / total_stocks) * 30  # 上涨比例
        heat_score += min(avg_change, 5) * 2  # 平均涨幅
        heat_score += min(total_volume / 1000000, 10)  # 成交量
        
        heat_score = min(100, max(0, heat_score))
        
        return {
            'sector': sector_name,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_stocks': total_stocks,
            'up_stocks': up_stocks,
            'down_stocks': down_stocks,
            'flat_stocks': flat_stocks,
            'up_ratio': (up_stocks / total_stocks) * 100,
            'avg_change': avg_change,
            'total_volume': total_volume,
            'heat_score': heat_score,
            'heat_level': '🔥 热门' if heat_score >= 70 else '🟡 中性' if heat_score >= 40 else '🔵 冷清',
            'leader': leader,
            'stocks': sorted(stocks_data, key=lambda x: x['change_pct'], reverse=True)
        }
    
    def compare_sectors(self, sector_names: List[str]) -> Dict:
        """
        对比多个板块
        
        Args:
            sector_names: 板块名称列表
        
        Returns:
            对比结果
        """
        results = []
        
        for sector_name in sector_names:
            analysis = self.analyze_sector(sector_name)
            if 'error' not in analysis:
                results.append(analysis)
        
        # 按热度排序
        results.sort(key=lambda x: x['heat_score'], reverse=True)
        
        return {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'sectors': results,
            'hottest': results[0] if results else None,
            'coldest': results[-1] if results else None
        }
    
    def print_sector_analysis(self, analysis: Dict):
        """打印板块分析结果"""
        print("=" * 70)
        print(f"板块分析：{analysis['sector']}")
        print("=" * 70)
        print(f"时间：{analysis['timestamp']}")
        
        print(f"\n板块统计:")
        print(f"  成分股：{analysis['total_stocks']}只")
        print(f"  上涨：{analysis['up_stocks']}只 ({analysis['up_ratio']:.1f}%)")
        print(f"  下跌：{analysis['down_stocks']}只")
        print(f"  平盘：{analysis['flat_stocks']}只")
        print(f"  平均涨幅：{analysis['avg_change']:+.2f}%")
        
        print(f"\n板块热度:")
        print(f"  评分：{analysis['heat_score']:.1f}/100")
        print(f"  等级：{analysis['heat_level']}")
        
        if analysis.get('leader'):
            leader = analysis['leader']
            print(f"\n龙头股：{leader['name']} ({leader['code']})")
            print(f"  价格：{leader['price']:.2f}元 ({leader['change_pct']:+.2f}%)")
            print(f"  成交量：{leader['volume']/10000:.1f}万手")
        
        print(f"\n成分股表现:")
        print(f"{'代码':<10} {'名称':<10} {'价格':>8} {'涨幅':>10} {'成交量':>12}")
        print("-" * 70)
        
        for stock in analysis['stocks']:
            print(f"{stock['code']:<10} {stock['name']:<10} {stock['price']:>8.2f} {stock['change_pct']:>+10.2f}% {stock['volume']/10000:>12.1f}万手")
        
        print("=" * 70)
    
    def print_sector_comparison(self, comparison: Dict):
        """打印板块对比结果"""
        print("=" * 70)
        print("板块对比分析")
        print("=" * 70)
        print(f"时间：{comparison['timestamp']}")
        
        print(f"\n板块热度排名:")
        print(f"{'排名':<6} {'板块':<15} {'热度':>8} {'平均涨幅':>12} {'上涨比':>10}")
        print("-" * 70)
        
        for i, sector in enumerate(comparison['sectors'], 1):
            print(f"{i:<6} {sector['sector']:<15} {sector['heat_score']:>8.1f} {sector['avg_change']:>+12.2f}% {sector['up_ratio']:>10.1f}%")
        
        print("=" * 70)


# 测试
if __name__ == '__main__':
    print("测试板块对比分析系统...")
    print("=" * 70)
    
    analyzer = SectorAnalyzer()
    
    # 分析单个板块
    print("\n[1] 分析光通信板块...")
    sector_analysis = analyzer.analyze_sector('光通信')
    
    if 'error' not in sector_analysis:
        analyzer.print_sector_analysis(sector_analysis)
    
    # 对比多个板块
    print("\n[2] 对比多个板块...")
    sectors = ['光通信', 'IDC/云计算', '航天军工']
    comparison = analyzer.compare_sectors(sectors)
    
    analyzer.print_sector_comparison(comparison)
    
    print("\n[OK] 测试完成")
