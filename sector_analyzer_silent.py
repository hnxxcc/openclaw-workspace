#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
板块对比分析系统 (静默版)
直接保存 JSON 结果
"""

import json
import urllib.request
from datetime import datetime
from typing import List, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed

class SectorAnalyzer:
    """板块分析器"""
    
    def __init__(self):
        self.sectors = {
            '光通信': ['300442', '300136', '000988', '002281', '600498'],
            'IDC/云计算': ['300442', '300383', '002281'],
            '航天军工': ['003009', '600765', '000768'],
            '天线射频': ['300136', '002463', '300322']
        }
        
        self.stock_names = {
            '300442': '润泽科技', '300136': '信维通信', '600498': '烽火通信',
            '300383': '光环新网', '000988': '华工科技', '002281': '光迅科技',
            '003009': '中天火箭', '002463': '沪电股份', '300322': '硕贝德'
        }
    
    def fetch_stock_data(self, code: str) -> Dict:
        """获取股票数据"""
        market = 'sh' if code.startswith('6') else 'sz'
        try:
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
                    'volume': float(parts[36]) if parts[36] else 0
                }
        except:
            pass
        return None
    
    def analyze_sector(self, sector_name: str) -> Dict:
        """分析板块"""
        if sector_name not in self.sectors:
            return {'error': f'Unknown sector: {sector_name}'}
        
        codes = self.sectors[sector_name]
        stocks_data = []
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(self.fetch_stock_data, code) for code in codes]
            for future in as_completed(futures):
                try:
                    data = future.result()
                    if data:
                        stocks_data.append(data)
                except:
                    pass
        
        if not stocks_data:
            return {'error': 'No data'}
        
        total = len(stocks_data)
        up = len([s for s in stocks_data if s['change_pct'] > 0])
        down = len([s for s in stocks_data if s['change_pct'] < 0])
        avg_change = sum(s['change_pct'] for s in stocks_data) / total
        total_volume = sum(s['volume'] for s in stocks_data)
        
        heat_score = 50 + (up / total) * 30 + min(avg_change, 5) * 2 + min(total_volume / 1000000, 10)
        heat_score = min(100, max(0, heat_score))
        
        sorted_stocks = sorted(stocks_data, key=lambda x: x['change_pct'], reverse=True)
        leader = sorted_stocks[0] if sorted_stocks else None
        
        return {
            'sector': sector_name,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_stocks': total,
            'up_stocks': up,
            'down_stocks': down,
            'up_ratio': (up / total) * 100,
            'avg_change': avg_change,
            'total_volume': total_volume,
            'heat_score': heat_score,
            'heat_level': 'Hot' if heat_score >= 70 else 'Normal' if heat_score >= 40 else 'Cold',
            'leader': leader,
            'stocks': sorted_stocks
        }
    
    def compare_sectors(self, sector_names: List[str]) -> Dict:
        """对比多个板块"""
        results = [self.analyze_sector(s) for s in sector_names if 'error' not in self.analyze_sector(s)]
        results.sort(key=lambda x: x['heat_score'], reverse=True)
        
        return {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'sectors': results,
            'hottest': results[0] if results else None,
            'coldest': results[-1] if results else None
        }


if __name__ == '__main__':
    analyzer = SectorAnalyzer()
    
    # 分析光通信板块
    sector = analyzer.analyze_sector('光通信')
    
    # 对比多个板块
    comparison = analyzer.compare_sectors(['光通信', 'IDC/云计算', '航天军工'])
    
    # 保存结果
    with open('sector_analysis.json', 'w', encoding='utf-8') as f:
        json.dump({
            'sector': sector,
            'comparison': comparison
        }, f, ensure_ascii=False, indent=2)
    
    print('[OK] Sector analysis saved')
