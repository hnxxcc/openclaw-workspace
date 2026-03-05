#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
威科夫多周期分析系统
支持周线/日线/60 分钟/30 分钟等多周期共振分析
"""

import sys
import io
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


class MultiTimeframeAnalyzer:
    """多周期分析器"""
    
    def __init__(self, code: str):
        """
        初始化多周期分析器
        
        Args:
            code: 股票代码
        """
        self.code = code
        self.timeframes = {}
        
    def add_timeframe(self, name: str, kline_data: List[Dict]):
        """
        添加时间周期数据
        
        Args:
            name: 周期名称 (weekly/daily/hourly 等)
            kline_data: K 线数据
        """
        self.timeframes[name] = {
            'data': kline_data,
            'stage': None,
            'trend': None,
            'signals': []
        }
    
    def analyze_timeframe(self, name: str) -> Dict:
        """
        分析单个时间周期
        
        Args:
            name: 周期名称
        
        Returns:
            分析结果
        """
        if name not in self.timeframes:
            return {'error': f'周期 {name} 不存在'}
        
        kline_data = self.timeframes[name]['data']
        
        if len(kline_data) < 20:
            return {'error': '数据不足'}
        
        # 计算趋势
        recent = kline_data[-10:]
        
        # 价格趋势
        prices = [k['close'] for k in recent]
        if prices[-1] > prices[0] * 1.05:
            trend = '强势上涨'
        elif prices[-1] > prices[0]:
            trend = '震荡上涨'
        elif prices[-1] < prices[0] * 0.95:
            trend = '强势下跌'
        elif prices[-1] < prices[0]:
            trend = '震荡下跌'
        else:
            trend = '横盘整理'
        
        # 成交量趋势
        volumes = [k['volume'] for k in recent]
        avg_vol = sum(volumes) / len(volumes)
        prev_avg_vol = sum(k['volume'] for k in kline_data[-20:-10]) / 10
        
        if avg_vol > prev_avg_vol * 1.2:
            volume_trend = '放量'
        elif avg_vol < prev_avg_vol * 0.8:
            volume_trend = '缩量'
        else:
            volume_trend = '正常'
        
        # 关键位置
        high_20 = max(k['high'] for k in kline_data[-20:])
        low_20 = min(k['low'] for k in kline_data[-20:])
        current_price = kline_data[-1]['close']
        
        # 判断阶段 (简化)
        if current_price > high_20 * 0.98:
            stage = '突破期'
        elif current_price < low_20 * 1.02:
            stage = '底部期'
        else:
            stage = '整理期'
        
        result = {
            'trend': trend,
            'volume_trend': volume_trend,
            'stage': stage,
            'current_price': current_price,
            'high_20': high_20,
            'low_20': low_20,
            'change_10d': ((prices[-1] - prices[0]) / prices[0]) * 100
        }
        
        self.timeframes[name]['stage'] = stage
        self.timeframes[name]['trend'] = trend
        
        return result
    
    def analyze_all_timeframes(self) -> Dict:
        """分析所有时间周期"""
        results = {}
        
        for name in self.timeframes:
            results[name] = self.analyze_timeframe(name)
        
        return results
    
    def detect_resonance(self) -> Dict:
        """
        检测多周期共振
        
        Returns:
            共振分析结果
        """
        if len(self.timeframes) < 2:
            return {'error': '需要至少 2 个周期'}
        
        # 分析所有周期
        analysis = self.analyze_all_timeframes()
        
        # 统计趋势
        bullish_count = 0
        bearish_count = 0
        neutral_count = 0
        
        trends = {}
        
        for name, result in analysis.items():
            if 'error' in result:
                continue
            
            trend = result.get('trend', 'N/A')
            trends[name] = trend
            
            if '上涨' in trend:
                bullish_count += 1
            elif '下跌' in trend:
                bearish_count += 1
            else:
                neutral_count += 1
        
        # 判断共振
        total = bullish_count + bearish_count + neutral_count
        
        if bullish_count >= total * 0.7:
            resonance = '强烈看涨共振'
            strength = '强'
        elif bullish_count >= total * 0.5:
            resonance = '看涨共振'
            strength = '中'
        elif bearish_count >= total * 0.7:
            resonance = '强烈看跌共振'
            strength = '强'
        elif bearish_count >= total * 0.5:
            resonance = '看跌共振'
            strength = '中'
        else:
            resonance = '无明确共振'
            strength = '弱'
        
        return {
            'resonance': resonance,
            'strength': strength,
            'bullish_count': bullish_count,
            'bearish_count': bearish_count,
            'neutral_count': neutral_count,
            'trends': trends
        }
    
    def generate_strategy(self) -> Dict:
        """
        基于多周期分析生成策略
        
        Returns:
            交易策略
        """
        resonance = self.detect_resonance()
        
        if 'error' in resonance:
            return {'error': resonance['error']}
        
        # 基于共振强度制定策略
        if resonance['strength'] == '强' and '看涨' in resonance['resonance']:
            strategy = {
                'action': '积极买入',
                'position': '80-100%',
                'stop_loss': '关键支撑位',
                'target': '前高阻力位',
                'confidence': '高'
            }
        elif resonance['strength'] == '中' and '看涨' in resonance['resonance']:
            strategy = {
                'action': '逢低买入',
                'position': '50-70%',
                'stop_loss': '关键支撑位',
                'target': '前高阻力位',
                'confidence': '中'
            }
        elif resonance['strength'] == '强' and '看跌' in resonance['resonance']:
            strategy = {
                'action': '减仓/离场',
                'position': '0-20%',
                'stop_loss': '当前价',
                'target': 'N/A',
                'confidence': '高'
            }
        elif resonance['strength'] == '中' and '看跌' in resonance['resonance']:
            strategy = {
                'action': '逢高减仓',
                'position': '30-50%',
                'stop_loss': '关键支撑位',
                'target': 'N/A',
                'confidence': '中'
            }
        else:
            strategy = {
                'action': '观望/等待',
                'position': '20-40%',
                'stop_loss': '关键支撑位',
                'target': '关键阻力位',
                'confidence': '低'
            }
        
        strategy['resonance'] = resonance['resonance']
        strategy['resonance_strength'] = resonance['strength']
        
        return strategy
    
    def generate_full_report(self) -> Dict:
        """生成完整多周期分析报告"""
        analysis = self.analyze_all_timeframes()
        resonance = self.detect_resonance()
        strategy = self.generate_strategy()
        
        return {
            'code': self.code,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'timeframes': analysis,
            'resonance': resonance,
            'strategy': strategy
        }


def print_multi_timeframe_report(report: Dict):
    """打印多周期分析报告"""
    
    print("=" * 70)
    print("📊 威科夫多周期分析报告")
    print("=" * 70)
    
    print(f"\n股票代码：{report.get('code', 'N/A')}")
    print(f"分析时间：{report.get('timestamp', 'N/A')}")
    
    # 各周期分析
    print("\n[1] 各周期分析")
    timeframes = report.get('timeframes', {})
    
    for name, data in timeframes.items():
        if 'error' in data:
            continue
        
        print(f"\n  {name.upper()}:")
        print(f"    趋势：{data.get('trend', 'N/A')}")
        print(f"    阶段：{data.get('stage', 'N/A')}")
        print(f"    量能：{data.get('volume_trend', 'N/A')}")
        print(f"    当前价：{data.get('current_price', 0):.2f}元")
        print(f"    10 日涨跌：{data.get('change_10d', 0):+.2f}%")
    
    # 共振分析
    print("\n[2] 多周期共振")
    resonance = report.get('resonance', {})
    
    if 'error' not in resonance:
        print(f"    共振类型：{resonance.get('resonance', 'N/A')}")
        print(f"    共振强度：{resonance.get('strength', 'N/A')}")
        print(f"    看涨周期：{resonance.get('bullish_count', 0)}个")
        print(f"    看跌周期：{resonance.get('bearish_count', 0)}个")
        
        trends = resonance.get('trends', {})
        if trends:
            print(f"    各周期趋势:")
            for name, trend in trends.items():
                print(f"      {name}: {trend}")
    
    # 交易策略
    print("\n[3] 交易策略")
    strategy = report.get('strategy', {})
    
    if 'error' not in strategy:
        print(f"    操作：{strategy.get('action', 'N/A')}")
        print(f"    仓位：{strategy.get('position', 'N/A')}")
        print(f"    止损：{strategy.get('stop_loss', 'N/A')}")
        if strategy.get('target') and strategy['target'] != 'N/A':
            print(f"    目标：{strategy.get('target', 'N/A')}")
        print(f"    置信度：{strategy.get('confidence', 'N/A')}")
    
    print("\n" + "=" * 70)


def main():
    """主函数 - 演示"""
    import random
    random.seed(42)
    
    # 创建分析器
    analyzer = MultiTimeframeAnalyzer('300136')
    
    # 生成模拟多周期数据
    base_price = 78.43
    base_volume = 100000
    
    # 周线 (20 周)
    weekly_data = []
    for i in range(20):
        change = random.uniform(-0.05, 0.05)
        weekly_data.append({
            'date': f'2026-W{i+1:02d}',
            'open': base_price,
            'close': base_price * (1 + change),
            'high': base_price * (1 + abs(change) + 0.02),
            'low': base_price * (1 - abs(change) - 0.02),
            'volume': base_volume * random.uniform(0.8, 1.5),
            'change_pct': change * 100
        })
        base_price = weekly_data[-1]['close']
    
    # 日线 (60 日)
    base_price = 78.43
    daily_data = []
    for i in range(60):
        change = random.uniform(-0.03, 0.03)
        daily_data.append({
            'date': f'2026-{(i//30)+1:02d}-{i%30+1:02d}',
            'open': base_price,
            'close': base_price * (1 + change),
            'high': base_price * 1.02,
            'low': base_price * 0.98,
            'volume': base_volume * random.uniform(0.8, 1.5),
            'change_pct': change * 100
        })
        base_price = daily_data[-1]['close']
    
    # 60 分钟 (60 根)
    base_price = 78.43
    hourly_data = []
    for i in range(60):
        change = random.uniform(-0.02, 0.02)
        hourly_data.append({
            'date': f'2026-03-0{i//10+1} {i%10*2:02d}:00',
            'open': base_price,
            'close': base_price * (1 + change),
            'high': base_price * 1.01,
            'low': base_price * 0.99,
            'volume': base_volume * random.uniform(0.5, 1.2),
            'change_pct': change * 100
        })
        base_price = hourly_data[-1]['close']
    
    # 添加周期
    analyzer.add_timeframe('weekly', weekly_data)
    analyzer.add_timeframe('daily', daily_data)
    analyzer.add_timeframe('60min', hourly_data)
    
    # 生成报告
    report = analyzer.generate_full_report()
    
    # 打印报告
    print_multi_timeframe_report(report)
    
    # 保存结果
    with open('multi_timeframe_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print("\n💾 报告已保存：multi_timeframe_report.json")


if __name__ == '__main__':
    main()
