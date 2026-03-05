#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
威科夫信号识别算法 v2 - 优化版
改进：
1. 添加 LPSY（派发期最后供应点）检测
2. 分析 SOS/LPS 后的实际走势
3. 更智能的阶段判断（结合价格位置、量价关系）
4. 区分拉升期 LPS 和派发期 LPSY
"""

import sys
import io
from datetime import datetime
from typing import List, Dict, Optional

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


class SignalDetectorV2:
    """威科夫信号检测器 v2"""
    
    def __init__(self, kline_data: List[Dict]):
        self.kline_data = kline_data
        self.signals = []
        
    def calculate_indicators(self) -> Dict:
        """计算技术指标"""
        if len(self.kline_data) < 20:
            return {}
        
        ma5 = self._calculate_ma(5)
        ma10 = self._calculate_ma(10)
        ma20 = self._calculate_ma(20)
        vol_ma20 = self._calculate_volume_ma(20)
        rsi = self._calculate_rsi(14)
        
        return {
            'ma5': ma5[-1] if ma5 else 0,
            'ma10': ma10[-1] if ma10 else 0,
            'ma20': ma20[-1] if ma20 else 0,
            'vol_ma20': vol_ma20,
            'rsi': rsi
        }
    
    def _calculate_ma(self, days: int) -> List[float]:
        if len(self.kline_data) < days:
            return []
        ma = []
        for i in range(days - 1, len(self.kline_data)):
            avg = sum(k['close'] for k in self.kline_data[i-days+1:i+1]) / days
            ma.append(avg)
        return ma
    
    def _calculate_volume_ma(self, days: int) -> float:
        if len(self.kline_data) < days:
            return 0
        recent = self.kline_data[-days:]
        return sum(k['volume'] for k in recent) / days
    
    def _calculate_rsi(self, period: int = 14) -> float:
        if len(self.kline_data) < period + 1:
            return 50
        gains = []
        losses = []
        for i in range(1, period + 1):
            change = self.kline_data[-i]['close'] - self.kline_data[-i-1]['close']
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(change))
        avg_gain = sum(gains) / period
        avg_loss = sum(losses) / period
        if avg_loss == 0:
            return 100
        rs = avg_gain / avg_loss
        return 100 - (100 / (1 + rs))
    
    def detect_sos(self, index: int) -> Optional[Dict]:
        """检测 SOS (Sign of Strength)"""
        if index < 5:
            return None
        kline = self.kline_data[index]
        if kline['change_pct'] > 5:
            vol_ma20 = self._calculate_volume_ma(20)
            if kline['volume'] > vol_ma20 * 1.5:
                return {
                    'type': 'SOS',
                    'name': 'Sign of Strength (强势信号)',
                    'index': index,
                    'date': kline['date'],
                    'price': kline['close'],
                    'change_pct': kline['change_pct'],
                    'volume_ratio': kline['volume'] / vol_ma20 if vol_ma20 > 0 else 0,
                    'confidence': '高'
                }
        return None
    
    def detect_lps(self, index: int) -> Optional[Dict]:
        """检测 LPS (Last Point of Support) - 拉升期最后支撑"""
        if index < 10:
            return None
        
        # 查找之前的 SOS
        sos_index = None
        for i in range(index-1, max(0, index-30), -1):
            if i < len(self.kline_data):
                sos = self.detect_sos(i)
                if sos and sos['change_pct'] > 5:
                    sos_index = i
                    break
        
        if sos_index is None:
            return None
        
        kline = self.kline_data[index]
        sos_price = self.kline_data[sos_index]['close']
        
        # LPS 条件：SOS 后回调，但未跌破 SOS 起点，缩量
        if kline['close'] < sos_price and kline['close'] > self.kline_data[sos_index-5]['close'] if sos_index >= 5 else sos_price * 0.9:
            vol_ma20 = self._calculate_volume_ma(20)
            if kline['volume'] < vol_ma20 * 1.2:  # 缩量
                return {
                    'type': 'LPS',
                    'name': 'Last Point of Support (最后支撑)',
                    'index': index,
                    'date': kline['date'],
                    'price': kline['close'],
                    'sos_index': sos_index,
                    'confidence': '中'
                }
        return None
    
    def detect_lpsy(self, index: int) -> Optional[Dict]:
        """检测 LPSY (Last Point of Supply) - 派发期最后供应点 ⭐ 新增"""
        if index < 15:
            return None
        
        kline = self.kline_data[index]
        
        # 查找之前的大涨 SOS
        sos_index = None
        for i in range(index-1, max(0, index-20), -1):
            if i < len(self.kline_data) and self.kline_data[i]['change_pct'] > 7:
                sos_index = i
                break
        
        if sos_index is None:
            return None
        
        # 关键：SOS 后 1-3 天内出现大阴线反转
        if index - sos_index <= 3:
            prev_kline = self.kline_data[index-1] if index > 0 else kline
            if prev_kline['change_pct'] < -7:  # 前一日大跌
                return {
                    'type': 'LPSY',
                    'name': 'Last Point of Supply (最后供应点)',
                    'index': index,
                    'date': kline['date'],
                    'price': kline['close'],
                    'sos_index': sos_index,
                    'reversal': True,
                    'confidence': '高'
                }
        
        # 或者：高位横盘后无法突破
        if index - sos_index <= 10:
            high_after_sos = max(self.kline_data[i]['high'] for i in range(sos_index, min(index, len(self.kline_data))))
            if kline['close'] < high_after_sos * 0.95:  # 无法突破高点
                return {
                    'type': 'LPSY',
                    'name': 'Last Point of Supply (最后供应点)',
                    'index': index,
                    'date': kline['date'],
                    'price': kline['close'],
                    'sos_index': sos_index,
                    'reversal': False,
                    'confidence': '中'
                }
        
        return None
    
    def detect_ut(self, index: int) -> Optional[Dict]:
        """检测 UT (Upthrust)"""
        if index < 20:
            return None
        kline = self.kline_data[index]
        recent_high = max(k['high'] for k in self.kline_data[index-20:index])
        if kline['high'] > recent_high:
            if kline['close'] < kline['high'] * 0.98:
                body = abs(kline['close'] - kline['open'])
                upper_shadow = kline['high'] - max(kline['close'], kline['open'])
                if upper_shadow > body * 2:
                    return {
                        'type': 'UT',
                        'name': 'Upthrust (上冲回落)',
                        'index': index,
                        'date': kline['date'],
                        'price': kline['close'],
                        'high': kline['high'],
                        'confidence': '中'
                    }
        return None
    
    def scan_all_signals(self) -> List[Dict]:
        """扫描所有信号"""
        self.signals = []
        for i in range(len(self.kline_data)):
            sos = self.detect_sos(i)
            if sos:
                self.signals.append(sos)
            lps = self.detect_lps(i)
            if lps:
                self.signals.append(lps)
            lpsy = self.detect_lpsy(i)
            if lpsy:
                self.signals.append(lpsy)
            ut = self.detect_ut(i)
            if ut:
                self.signals.append(ut)
        self.signals.sort(key=lambda x: x['index'])
        return self.signals
    
    def analyze_post_signal_performance(self, signal_index: int, lookforward: int = 10) -> Dict:
        """⭐ 新增：分析信号后 N 天的表现"""
        if signal_index + lookforward >= len(self.kline_data):
            return {'status': 'insufficient_data'}
        
        signal_price = self.kline_data[signal_index]['close']
        future_prices = [self.kline_data[i]['close'] for i in range(signal_index+1, min(signal_index+lookforward+1, len(self.kline_data)))]
        
        if not future_prices:
            return {'status': 'no_data'}
        
        max_price = max(future_prices)
        min_price = min(future_prices)
        final_price = future_prices[-1]
        
        return {
            'status': 'ok',
            'max_gain': ((max_price - signal_price) / signal_price) * 100,
            'max_loss': ((min_price - signal_price) / signal_price) * 100,
            'final_change': ((final_price - signal_price) / signal_price) * 100,
            'trend': 'up' if final_price > signal_price * 1.05 else 'down' if final_price < signal_price * 0.95 else 'flat'
        }
    
    def determine_stage(self) -> str:
        """⭐ 优化：基于信号 + 实际走势判断阶段"""
        if not self.signals:
            return 'Unknown (未知)'
        
        # 检查是否有 LPSY
        lpsy_signals = [s for s in self.signals if s['type'] == 'LPSY']
        if lpsy_signals:
            # 分析 LPSY 后的走势
            for lpsy in lpsy_signals[-2:]:
                perf = self.analyze_post_signal_performance(lpsy['index'], 10)
                if perf.get('status') == 'ok' and perf['final_change'] < -10:
                    return 'Distribution → Markdown (派发完成，进入下跌期)'
            return 'Distribution (派发期)'
        
        # 检查 UT 信号
        ut_signals = [s for s in self.signals if s['type'] == 'UT']
        if len(ut_signals) >= 2:
            return 'Distribution (派发期)'
        
        # 分析最近 SOS 的表现
        sos_signals = [s for s in self.signals if s['type'] == 'SOS']
        if sos_signals:
            recent_sos = sos_signals[-1]
            perf = self.analyze_post_signal_performance(recent_sos['index'], 10)
            if perf.get('status') == 'ok':
                if perf['final_change'] > 10:
                    return 'Markup (拉升期)'
                elif perf['final_change'] < -10:
                    return 'Distribution → Markdown (派发完成，进入下跌期)'
        
        # 检查 LPS
        lps_signals = [s for s in self.signals if s['type'] == 'LPS']
        if lps_signals and sos_signals:
            return 'Markup (拉升期)'
        
        return 'Consolidation (整理期)'
    
    def generate_report(self) -> Dict:
        """生成完整报告"""
        if not self.signals:
            self.scan_all_signals()
        
        stage = self.determine_stage()
        indicators = self.calculate_indicators()
        
        # 分析关键信号
        key_signals = []
        for sig in self.signals[-5:]:
            perf = self.analyze_post_signal_performance(sig['index'], 10)
            key_signals.append({
                **sig,
                'post_performance': perf
            })
        
        return {
            'stage': stage,
            'total_signals': len(self.signals),
            'key_signals': key_signals,
            'indicators': indicators,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
