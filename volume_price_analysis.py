#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
威科夫量价关系深度分析系统
功能：
1. 量价配合分析
2. 量价背离检测
3. 成交量趋势分析
4. 资金流向判断
5. 主力行为识别
"""

import sys
import io
import json
from datetime import datetime
from typing import Dict, List, Tuple

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


class VolumePriceAnalyzer:
    """量价关系分析器"""
    
    def __init__(self, kline_data: List[Dict]):
        """
        初始化分析器
        
        Args:
            kline_data: K 线数据列表，每项包含：
                - date: 日期
                - open: 开盘价
                - high: 最高价
                - low: 最低价
                - close: 收盘价
                - volume: 成交量
        """
        self.kline_data = kline_data
        
    def calculate_ma_volume(self, days: int = 20) -> float:
        """计算成交量移动平均"""
        if len(self.kline_data) < days:
            days = len(self.kline_data)
        
        recent = self.kline_data[-days:]
        return sum(k['volume'] for k in recent) / days
    
    def calculate_ma_price(self, days: int = 20) -> float:
        """计算价格移动平均"""
        if len(self.kline_data) < days:
            days = len(self.kline_data)
        
        recent = self.kline_data[-days:]
        return sum(k['close'] for k in recent) / days
    
    def analyze_volume_trend(self) -> Dict:
        """
        分析成交量趋势
        
        Returns:
            成交量趋势分析结果
        """
        if len(self.kline_data) < 20:
            return {'status': '数据不足', 'trend': 'N/A'}
        
        # 计算不同周期的成交量
        ma5_vol = self.calculate_ma_volume(5)
        ma10_vol = self.calculate_ma_volume(10)
        ma20_vol = self.calculate_ma_volume(20)
        ma60_vol = self.calculate_ma_volume(60) if len(self.kline_data) >= 60 else ma20_vol
        
        # 当前成交量
        current_vol = self.kline_data[-1]['volume']
        
        # 判断趋势
        if ma5_vol > ma10_vol > ma20_vol:
            trend = '放量趋势'
            strength = '强'
        elif ma5_vol < ma10_vol < ma20_vol:
            trend = '缩量趋势'
            strength = '强'
        elif current_vol > ma20_vol * 1.5:
            trend = '突然放量'
            strength = '中'
        elif current_vol < ma20_vol * 0.5:
            trend = '突然缩量'
            strength = '中'
        else:
            trend = '震荡'
            strength = '弱'
        
        return {
            'trend': trend,
            'strength': strength,
            'current_volume': current_vol,
            'ma5_volume': ma5_vol,
            'ma10_volume': ma10_vol,
            'ma20_volume': ma20_vol,
            'ma60_volume': ma60_vol,
            'volume_ratio': current_vol / ma20_vol if ma20_vol > 0 else 1
        }
    
    def analyze_price_trend(self) -> Dict:
        """
        分析价格趋势
        
        Returns:
            价格趋势分析结果
        """
        if len(self.kline_data) < 20:
            return {'status': '数据不足', 'trend': 'N/A'}
        
        # 计算不同周期的价格
        ma5 = self.calculate_ma_price(5)
        ma10 = self.calculate_ma_price(10)
        ma20 = self.calculate_ma_price(20)
        ma60 = self.calculate_ma_price(60) if len(self.kline_data) >= 60 else ma20
        
        # 当前价格
        current_price = self.kline_data[-1]['close']
        
        # 判断趋势
        if current_price > ma5 > ma10 > ma20:
            trend = '强势上涨'
        elif current_price > ma20 and ma5 > ma10:
            trend = '震荡上涨'
        elif current_price < ma5 < ma10 < ma20:
            trend = '强势下跌'
        elif current_price < ma20 and ma5 < ma10:
            trend = '震荡下跌'
        else:
            trend = '横盘整理'
        
        # 计算涨跌幅
        price_change_5d = ((current_price - self.kline_data[-5]['close']) / self.kline_data[-5]['close']) * 100 if len(self.kline_data) >= 5 else 0
        price_change_20d = ((current_price - self.kline_data[-20]['close']) / self.kline_data[-20]['close']) * 100 if len(self.kline_data) >= 20 else 0
        
        return {
            'trend': trend,
            'current_price': current_price,
            'ma5': ma5,
            'ma10': ma10,
            'ma20': ma20,
            'ma60': ma60,
            'change_5d': price_change_5d,
            'change_20d': price_change_20d
        }
    
    def detect_volume_price_divergence(self) -> Dict:
        """
        检测量价背离
        
        Returns:
            背离检测结果
        """
        if len(self.kline_data) < 20:
            return {'status': '数据不足', 'divergence': 'N/A'}
        
        # 最近 10 天的数据
        recent_10 = self.kline_data[-10:]
        
        # 价格创新高但成交量未创新高 = 顶背离
        # 价格创新低但成交量未创新低 = 底背离
        
        # 计算价格高点和成交量高点
        price_highs = [k['high'] for k in recent_10]
        volume_highs = [k['volume'] for k in recent_10]
        
        # 最近 5 天 vs 前 5 天
        recent_5 = recent_10[-5:]
        prev_5 = recent_10[:5]
        
        avg_price_recent = sum(k['close'] for k in recent_5) / 5
        avg_price_prev = sum(k['close'] for k in prev_5) / 5
        
        avg_vol_recent = sum(k['volume'] for k in recent_5) / 5
        avg_vol_prev = sum(k['volume'] for k in prev_5) / 5
        
        price_change = ((avg_price_recent - avg_price_prev) / avg_price_prev) * 100
        volume_change = ((avg_vol_recent - avg_vol_prev) / avg_vol_prev) * 100
        
        # 判断背离
        if price_change > 3 and volume_change < -10:
            divergence = '顶背离 (价格涨成交量跌)'
            signal = '看跌'
        elif price_change < -3 and volume_change > 10:
            divergence = '底背离 (价格跌成交量涨)'
            signal = '看涨'
        elif price_change > 3 and volume_change > 10:
            divergence = '量价齐升 (健康)'
            signal = '看涨'
        elif price_change < -3 and volume_change < -10:
            divergence = '量价齐跌 (弱势)'
            signal = '看跌'
        else:
            divergence = '无明显背离'
            signal = '中性'
        
        return {
            'divergence': divergence,
            'signal': signal,
            'price_change': price_change,
            'volume_change': volume_change,
            'avg_price_recent': avg_price_recent,
            'avg_price_prev': avg_price_prev,
            'avg_vol_recent': avg_vol_recent,
            'avg_vol_prev': avg_vol_prev
        }
    
    def analyze_up_down_volume(self) -> Dict:
        """
        分析上涨日/下跌日成交量
        
        Returns:
            上涨下跌成交量分析
        """
        if len(self.kline_data) < 20:
            return {'status': '数据不足'}
        
        recent_20 = self.kline_data[-20:]
        
        # 上涨日和下跌日
        up_days = [k for k in recent_20 if k['close'] > k['open']]
        down_days = [k for k in recent_20 if k['close'] < k['open']]
        
        # 平均成交量
        avg_vol_up = sum(k['volume'] for k in up_days) / len(up_days) if up_days else 0
        avg_vol_down = sum(k['volume'] for k in down_days) / len(down_days) if down_days else 0
        
        # 总成交量
        total_vol_up = sum(k['volume'] for k in up_days)
        total_vol_down = sum(k['volume'] for k in down_days)
        
        # 判断
        if avg_vol_up > avg_vol_down * 1.2:
            pattern = '上涨放量 (健康)'
            signal = '看涨'
        elif avg_vol_down > avg_vol_up * 1.2:
            pattern = '下跌放量 (警告)'
            signal = '看跌'
        else:
            pattern = '量价均衡'
            signal = '中性'
        
        return {
            'pattern': pattern,
            'signal': signal,
            'up_days_count': len(up_days),
            'down_days_count': len(down_days),
            'avg_vol_up': avg_vol_up,
            'avg_vol_down': avg_vol_down,
            'total_vol_up': total_vol_up,
            'total_vol_down': total_vol_down,
            'volume_ratio': avg_vol_up / avg_vol_down if avg_vol_down > 0 else 1
        }
    
    def detect_abnormal_volume(self) -> List[Dict]:
        """
        检测异常成交量
        
        Returns:
            异常成交量列表
        """
        if len(self.kline_data) < 20:
            return []
        
        ma20_vol = self.calculate_ma_volume(20)
        anomalies = []
        
        for i, kline in enumerate(self.kline_data[-20:]):
            if kline['volume'] > ma20_vol * 2:
                anomalies.append({
                    'date': kline['date'],
                    'volume': kline['volume'],
                    'ratio': kline['volume'] / ma20_vol,
                    'type': '巨量',
                    'price_change': kline['change_pct']
                })
            elif kline['volume'] > ma20_vol * 1.5:
                anomalies.append({
                    'date': kline['date'],
                    'volume': kline['volume'],
                    'ratio': kline['volume'] / ma20_vol,
                    'type': '放量',
                    'price_change': kline['change_pct']
                })
            elif kline['volume'] < ma20_vol * 0.5:
                anomalies.append({
                    'date': kline['date'],
                    'volume': kline['volume'],
                    'ratio': kline['volume'] / ma20_vol,
                    'type': '缩量',
                    'price_change': kline['change_pct']
                })
        
        return anomalies
    
    def analyze_main_force_behavior(self) -> Dict:
        """
        分析主力行为（基于量价）
        
        Returns:
            主力行为分析结果
        """
        if len(self.kline_data) < 20:
            return {'status': '数据不足'}
        
        # 检测异常成交量
        anomalies = self.detect_abnormal_volume()
        
        # 统计
        huge_volume_up = [a for a in anomalies if a['type'] in ['巨量', '放量'] and a['price_change'] > 3]
        huge_volume_down = [a for a in anomalies if a['type'] in ['巨量', '放量'] and a['price_change'] < -3]
        low_volume_down = [a for a in anomalies if a['type'] == '缩量' and a['price_change'] < 0]
        
        # 判断主力行为
        if len(huge_volume_up) >= 2 and len(huge_volume_down) == 0:
            behavior = '主力吸筹'
            confidence = '高'
        elif len(huge_volume_down) >= 2:
            behavior = '主力出货'
            confidence = '高'
        elif len(low_volume_down) >= 3:
            behavior = '主力洗盘'
            confidence = '中'
        elif len(huge_volume_up) == 1 and len(huge_volume_down) == 0:
            behavior = '主力试盘'
            confidence = '中'
        else:
            behavior = '主力观望'
            confidence = '低'
        
        return {
            'behavior': behavior,
            'confidence': confidence,
            'evidence': {
                'huge_volume_up': len(huge_volume_up),
                'huge_volume_down': len(huge_volume_down),
                'low_volume_down': len(low_volume_down)
            }
        }
    
    def generate_volume_price_report(self) -> Dict:
        """
        生成完整的量价分析报告
        
        Returns:
            完整报告
        """
        volume_trend = self.analyze_volume_trend()
        price_trend = self.analyze_price_trend()
        divergence = self.detect_volume_price_divergence()
        up_down_volume = self.analyze_up_down_volume()
        main_force = self.analyze_main_force_behavior()
        
        # 综合判断
        bullish_signals = 0
        bearish_signals = 0
        
        if '上涨' in price_trend['trend']:
            bullish_signals += 1
        elif '下跌' in price_trend['trend']:
            bearish_signals += 1
        
        if '放量' in volume_trend['trend'] and '上涨' in price_trend['trend']:
            bullish_signals += 2
        elif '下跌放量' in up_down_volume['pattern']:
            bearish_signals += 2
        
        if divergence['signal'] == '看涨':
            bullish_signals += 1
        elif divergence['signal'] == '看跌':
            bearish_signals += 1
        
        if main_force['behavior'] == '主力吸筹':
            bullish_signals += 2
        elif main_force['behavior'] == '主力出货':
            bearish_signals += 2
        
        # 总体判断
        if bullish_signals > bearish_signals + 1:
            overall = '看涨'
            strength = '强' if bullish_signals >= 5 else '中'
        elif bearish_signals > bullish_signals + 1:
            overall = '看跌'
            strength = '强' if bearish_signals >= 5 else '中'
        else:
            overall = '震荡'
            strength = '弱'
        
        return {
            'volume_trend': volume_trend,
            'price_trend': price_trend,
            'divergence': divergence,
            'up_down_volume': up_down_volume,
            'main_force': main_force,
            'overall': {
                'judgment': overall,
                'strength': strength,
                'bullish_signals': bullish_signals,
                'bearish_signals': bearish_signals
            }
        }


def print_volume_price_report(report: Dict):
    """打印量价分析报告"""
    
    print("=" * 70)
    print("📊 量价关系深度分析报告")
    print("=" * 70)
    
    # 1. 成交量趋势
    print("\n[1] 成交量趋势")
    vt = report['volume_trend']
    print(f"    趋势：{vt.get('trend', 'N/A')}")
    print(f"    强度：{vt.get('strength', 'N/A')}")
    print(f"    量比：{vt.get('volume_ratio', 0):.2f}")
    print(f"    MA5 成交量：{vt.get('ma5_volume', 0)/10000:.1f}万手")
    print(f"    MA20 成交量：{vt.get('ma20_volume', 0)/10000:.1f}万手")
    
    # 2. 价格趋势
    print("\n[2] 价格趋势")
    pt = report['price_trend']
    print(f"    趋势：{pt.get('trend', 'N/A')}")
    print(f"    当前价：{pt.get('current_price', 0):.2f}元")
    print(f"    5 日涨跌幅：{pt.get('change_5d', 0):+.2f}%")
    print(f"    20 日涨跌幅：{pt.get('change_20d', 0):+.2f}%")
    
    # 3. 量价背离
    print("\n[3] 量价背离检测")
    div = report['divergence']
    print(f"    背离类型：{div.get('divergence', 'N/A')}")
    print(f"    信号：{div.get('signal', 'N/A')}")
    print(f"    价格变化：{div.get('price_change', 0):+.2f}%")
    print(f"    成交量变化：{div.get('volume_change', 0):+.2f}%")
    
    # 4. 上涨下跌成交量
    print("\n[4] 上涨/下跌成交量")
    udv = report['up_down_volume']
    print(f"    模式：{udv.get('pattern', 'N/A')}")
    print(f"    信号：{udv.get('signal', 'N/A')}")
    print(f"    上涨日：{udv.get('up_days_count', 0)}天")
    print(f"    下跌日：{udv.get('down_days_count', 0)}天")
    print(f"    量比 (涨/跌): {udv.get('volume_ratio', 0):.2f}")
    
    # 5. 主力行为
    print("\n[5] 主力行为分析")
    mf = report['main_force']
    print(f"    行为：{mf.get('behavior', 'N/A')}")
    print(f"    置信度：{mf.get('confidence', 'N/A')}")
    evidence = mf.get('evidence', {})
    print(f"    证据:")
    print(f"      - 放量上涨：{evidence.get('huge_volume_up', 0)}次")
    print(f"      - 放量下跌：{evidence.get('huge_volume_down', 0)}次")
    print(f"      - 缩量下跌：{evidence.get('low_volume_down', 0)}次")
    
    # 6. 综合判断
    print("\n[6] 综合判断")
    overall = report['overall']
    print(f"    方向：{overall.get('judgment', 'N/A')}")
    print(f"    强度：{overall.get('strength', 'N/A')}")
    print(f"    看涨信号：{overall.get('bullish_signals', 0)}个")
    print(f"    看跌信号：{overall.get('bearish_signals', 0)}个")
    
    print("\n" + "=" * 70)
    print(f"分析时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)


def main():
    """主函数 - 演示用"""
    
    # 生成模拟 K 线数据（实际应该从 API 获取）
    import random
    random.seed(42)
    
    kline_data = []
    base_price = 78.43
    base_volume = 100000
    
    for i in range(60):
        date = f"2026-0{i//30:02d}-{i%30+1:02d}"
        change = random.uniform(-0.03, 0.03)
        open_price = base_price * (1 + change)
        close_price = open_price * (1 + random.uniform(-0.02, 0.02))
        high_price = max(open_price, close_price) * (1 + random.uniform(0, 0.02))
        low_price = min(open_price, close_price) * (1 - random.uniform(0, 0.02))
        
        # 模拟成交量变化
        if i > 50:  # 最近放量
            volume = base_volume * random.uniform(1.2, 1.8)
        else:
            volume = base_volume * random.uniform(0.8, 1.2)
        
        kline_data.append({
            'date': date,
            'open': open_price,
            'close': close_price,
            'high': high_price,
            'low': low_price,
            'volume': volume,
            'change_pct': ((close_price - open_price) / open_price) * 100
        })
        
        base_price = close_price
    
    # 创建分析器
    analyzer = VolumePriceAnalyzer(kline_data)
    
    # 生成报告
    report = analyzer.generate_volume_price_report()
    
    # 打印报告
    print_volume_price_report(report)
    
    # 保存结果
    output_file = 'volume_price_analysis.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 报告已保存：{output_file}")


if __name__ == '__main__':
    main()
