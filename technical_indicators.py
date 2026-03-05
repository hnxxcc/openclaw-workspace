#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
技术指标计算模块
包含：MACD、RSI、KDJ、均线系统
"""

import numpy as np
from typing import List, Dict, Optional

class TechnicalIndicators:
    """技术指标计算器"""
    
    @staticmethod
    def calculate_ma(prices: List[float], period: int) -> List[float]:
        """
        计算移动平均线 (MA)
        
        Args:
            prices: 价格列表
            period: 周期 (如 5/10/20/60)
        
        Returns:
            MA 值列表
        """
        if len(prices) < period:
            return []
        
        ma = []
        for i in range(period - 1, len(prices)):
            avg = sum(prices[i-period+1:i+1]) / period
            ma.append(avg)
        
        return ma
    
    @staticmethod
    def calculate_ema(prices: List[float], period: int) -> List[float]:
        """
        计算指数移动平均线 (EMA)
        
        Args:
            prices: 价格列表
            period: 周期
        
        Returns:
            EMA 值列表
        """
        if len(prices) < period:
            return []
        
        multiplier = 2 / (period + 1)
        ema = [sum(prices[:period]) / period]  # 第一个 EMA 用 SMA
        
        for price in prices[period:]:
            ema.append((price - ema[-1]) * multiplier + ema[-1])
        
        return ema
    
    @staticmethod
    def calculate_macd(kline_data: List[Dict]) -> Dict:
        """
        计算 MACD 指标
        
        Args:
            kline_data: K 线数据
        
        Returns:
            MACD 指标字典
        """
        if len(kline_data) < 60:
            return {'macd': [], 'signal': [], 'histogram': [], 'error': '数据不足'}
        
        closes = [k['close'] for k in kline_data]
        
        # 计算 EMA
        ema12 = TechnicalIndicators.calculate_ema(closes, 12)
        ema26 = TechnicalIndicators.calculate_ema(closes, 26)
        
        # 对齐数据
        min_len = min(len(ema12), len(ema26))
        ema12 = ema12[-min_len:]
        ema26 = ema26[-min_len:]
        
        # MACD 线 = EMA12 - EMA26
        macd_line = [ema12[i] - ema26[i] for i in range(min_len)]
        
        # Signal 线 = MACD 的 9 日 EMA
        signal_line = TechnicalIndicators.calculate_ema(macd_line, 9)
        
        # Histogram = MACD - Signal
        min_len2 = min(len(macd_line), len(signal_line))
        histogram = [macd_line[i] - signal_line[i] for i in range(min_len2)]
        
        return {
            'macd': macd_line,
            'signal': signal_line,
            'histogram': histogram,
            'current': {
                'macd': macd_line[-1] if macd_line else 0,
                'signal': signal_line[-1] if signal_line else 0,
                'histogram': histogram[-1] if histogram else 0
            }
        }
    
    @staticmethod
    def calculate_rsi(kline_data: List[Dict], period: int = 14) -> Dict:
        """
        计算 RSI 指标 (相对强弱指标)
        
        Args:
            kline_data: K 线数据
            period: 周期，默认 14
        
        Returns:
            RSI 指标字典
        """
        if len(kline_data) < period + 1:
            return {'rsi': [], 'error': '数据不足'}
        
        closes = [k['close'] for k in kline_data]
        
        gains = []
        losses = []
        
        for i in range(1, len(closes)):
            change = closes[i] - closes[i-1]
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(change))
        
        # 计算 RSI
        rsi = []
        for i in range(period, len(gains) + 1):
            avg_gain = sum(gains[i-period:i]) / period
            avg_loss = sum(losses[i-period:i]) / period
            
            if avg_loss == 0:
                rsi.append(100)
            else:
                rs = avg_gain / avg_loss
                rsi.append(100 - (100 / (1 + rs)))
        
        return {
            'rsi': rsi,
            'current': rsi[-1] if rsi else 50,
            'signal': '超买' if rsi and rsi[-1] > 70 else '超卖' if rsi and rsi[-1] < 30 else '中性'
        }
    
    @staticmethod
    def calculate_kdj(kline_data: List[Dict], n: int = 9, m1: int = 3, m2: int = 3) -> Dict:
        """
        计算 KDJ 指标 (随机指标)
        
        Args:
            kline_data: K 线数据
            n: RSV 周期，默认 9
            m1: K 周期，默认 3
            m2: D 周期，默认 3
        
        Returns:
            KDJ 指标字典
        """
        if len(kline_data) < n:
            return {'k': [], 'd': [], 'j': [], 'error': '数据不足'}
        
        k_values = []
        d_values = []
        j_values = []
        
        # 计算 RSV
        for i in range(n - 1, len(kline_data)):
            window = kline_data[i-n+1:i+1]
            highest = max(k['high'] for k in window)
            lowest = min(k['low'] for k in window)
            close = kline_data[i]['close']
            
            if highest == lowest:
                rsv = 50
            else:
                rsv = ((close - lowest) / (highest - lowest)) * 100
            
            # 计算 K 值
            if len(k_values) == 0:
                k = 50  # 初始值
            else:
                k = (rsv + (m1 - 1) * k_values[-1]) / m1
            k_values.append(k)
            
            # 计算 D 值
            if len(d_values) == 0:
                d = 50  # 初始值
            else:
                d = (k + (m2 - 1) * d_values[-1]) / m2
            d_values.append(d)
            
            # 计算 J 值
            j = 3 * k - 2 * d
            j_values.append(j)
        
        return {
            'k': k_values,
            'd': d_values,
            'j': j_values,
            'current': {
                'k': k_values[-1] if k_values else 50,
                'd': d_values[-1] if d_values else 50,
                'j': j_values[-1] if j_values else 50
            },
            'signal': '超买' if k_values and k_values[-1] > 80 else '超卖' if k_values and k_values[-1] < 20 else '中性'
        }
    
    @staticmethod
    def calculate_all_indicators(kline_data: List[Dict]) -> Dict:
        """
        计算所有技术指标
        
        Args:
            kline_data: K 线数据
        
        Returns:
            所有指标字典
        """
        # 均线系统
        closes = [k['close'] for k in kline_data]
        
        ma5 = TechnicalIndicators.calculate_ma(closes, 5)
        ma10 = TechnicalIndicators.calculate_ma(closes, 10)
        ma20 = TechnicalIndicators.calculate_ma(closes, 20)
        ma60 = TechnicalIndicators.calculate_ma(closes, 60) if len(closes) >= 60 else []
        
        # MACD
        macd = TechnicalIndicators.calculate_macd(kline_data)
        
        # RSI
        rsi = TechnicalIndicators.calculate_rsi(kline_data, 14)
        
        # KDJ
        kdj = TechnicalIndicators.calculate_kdj(kline_data, 9, 3, 3)
        
        # 综合判断
        trend_signal = TechnicalIndicators.analyze_trend(ma5, ma10, ma20, closes)
        momentum_signal = TechnicalIndicators.analyze_momentum(macd, rsi, kdj)
        
        return {
            'ma': {
                'ma5': ma5[-1] if ma5 else 0,
                'ma10': ma10[-1] if ma10 else 0,
                'ma20': ma20[-1] if ma20 else 0,
                'ma60': ma60[-1] if ma60 else 0
            },
            'macd': macd,
            'rsi': rsi,
            'kdj': kdj,
            'trend_signal': trend_signal,
            'momentum_signal': momentum_signal,
            'summary': TechnicalIndicators.generate_summary(ma5, ma10, ma20, macd, rsi, kdj, closes)
        }
    
    @staticmethod
    def analyze_trend(ma5: List[float], ma10: List[float], ma20: List[float], prices: List[float]) -> str:
        """分析趋势"""
        if not ma5 or not ma10 or not ma20:
            return '数据不足'
        
        current_ma5 = ma5[-1]
        current_ma10 = ma10[-1]
        current_ma20 = ma20[-1]
        current_price = prices[-1]
        
        if current_price > current_ma5 > current_ma10 > current_ma20:
            return '强势上涨'
        elif current_price > current_ma20 and current_ma5 > current_ma10:
            return '震荡上涨'
        elif current_price < current_ma5 < current_ma10 < current_ma20:
            return '强势下跌'
        elif current_price < current_ma20 and current_ma5 < current_ma10:
            return '震荡下跌'
        else:
            return '横盘整理'
    
    @staticmethod
    def analyze_momentum(macd: Dict, rsi: Dict, kdj: Dict) -> str:
        """分析动能"""
        signals = []
        
        # MACD 信号
        if macd.get('current', {}).get('histogram', 0) > 0:
            signals.append('看涨')
        elif macd.get('current', {}).get('histogram', 0) < 0:
            signals.append('看跌')
        
        # RSI 信号
        rsi_signal = rsi.get('signal', '中性')
        if rsi_signal == '超买':
            signals.append('超买')
        elif rsi_signal == '超卖':
            signals.append('超卖')
        
        # KDJ 信号
        kdj_signal = kdj.get('signal', '中性')
        if kdj_signal == '超买':
            signals.append('KDJ 超买')
        elif kdj_signal == '超卖':
            signals.append('KDJ 超卖')
        
        if signals.count('看涨') > signals.count('看跌'):
            return '偏多'
        elif signals.count('看跌') > signals.count('看涨'):
            return '偏空'
        else:
            return '中性'
    
    @staticmethod
    def generate_summary(ma5, ma10, ma20, macd, rsi, kdj, prices) -> Dict:
        """生成综合摘要"""
        trend = TechnicalIndicators.analyze_trend(ma5, ma10, ma20, prices)
        momentum = TechnicalIndicators.analyze_momentum(macd, rsi, kdj)
        
        # 综合评分 (0-100)
        score = 50
        
        # 趋势加分
        if '上涨' in trend:
            score += 20
        elif '下跌' in trend:
            score -= 20
        
        # 动能加分
        if momentum == '偏多':
            score += 15
        elif momentum == '偏空':
            score -= 15
        
        # RSI 加分
        rsi_current = rsi.get('current', 50)
        if 30 < rsi_current < 70:
            score += 10
        elif rsi_current < 30:
            score += 20  # 超卖反弹机会
        elif rsi_current > 70:
            score -= 20  # 超买风险
        
        score = max(0, min(100, score))
        
        return {
            'trend': trend,
            'momentum': momentum,
            'score': score,
            'recommendation': '买入' if score >= 70 else '持有' if score >= 40 else '卖出'
        }


# 测试
if __name__ == '__main__':
    print("测试技术指标计算...")
    print("=" * 70)
    
    # 生成测试数据
    import random
    random.seed(42)
    
    kline_data = []
    base_price = 100
    
    for i in range(100):
        change = random.uniform(-0.03, 0.03)
        open_price = base_price * (1 + change)
        close_price = open_price * (1 + random.uniform(-0.02, 0.02))
        
        kline_data.append({
            'date': f'2026-{(i//30)+1:02d}-{i%30+1:02d}',
            'open': open_price,
            'close': close_price,
            'high': max(open_price, close_price) * 1.02,
            'low': min(open_price, close_price) * 0.98,
            'volume': random.uniform(100000, 200000)
        })
        
        base_price = close_price
    
    # 计算所有指标
    print("\n计算所有技术指标...")
    indicators = TechnicalIndicators.calculate_all_indicators(kline_data)
    
    print("\n均线系统:")
    ma = indicators['ma']
    print(f"  MA5: {ma['ma5']:.2f}")
    print(f"  MA10: {ma['ma10']:.2f}")
    print(f"  MA20: {ma['ma20']:.2f}")
    print(f"  MA60: {ma['ma60']:.2f}")
    
    print("\nMACD:")
    print(f"  MACD: {indicators['macd']['current']['macd']:.4f}")
    print(f"  Signal: {indicators['macd']['current']['signal']:.4f}")
    print(f"  Histogram: {indicators['macd']['current']['histogram']:.4f}")
    
    print("\nRSI:")
    print(f"  RSI: {indicators['rsi']['current']:.2f}")
    print(f"  信号：{indicators['rsi']['signal']}")
    
    print("\nKDJ:")
    print(f"  K: {indicators['kdj']['current']['k']:.2f}")
    print(f"  D: {indicators['kdj']['current']['d']:.2f}")
    print(f"  J: {indicators['kdj']['current']['j']:.2f}")
    print(f"  信号：{indicators['kdj']['signal']}")
    
    print("\n综合摘要:")
    summary = indicators['summary']
    print(f"  趋势：{summary['trend']}")
    print(f"  动能：{summary['momentum']}")
    print(f"  评分：{summary['score']}/100")
    print(f"  建议：{summary['recommendation']}")
    
    print("\n" + "=" * 70)
    print("[OK] 测试完成")
