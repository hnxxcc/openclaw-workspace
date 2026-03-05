#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
实时预警系统
功能：
1. 价格突破预警
2. 威科夫信号预警
3. 技术指标预警
4. 板块热度预警
5. 自动推送通知
"""

import json
import time
from datetime import datetime
from typing import List, Dict, Callable
from high_speed_data_source import HighSpeedDataSource
from signal_detection import SignalDetector
from technical_indicators import TechnicalIndicators
from sector_analyzer import SectorAnalyzer

class AlertSystem:
    """实时预警系统"""
    
    def __init__(self):
        self.ds = HighSpeedDataSource()
        self.alerts = []
        self.callbacks = []  # 预警回调函数列表
    
    def add_alert_callback(self, callback: Callable):
        """添加预警回调函数"""
        self.callbacks.append(callback)
    
    def trigger_alert(self, alert_type: str, message: str, data: Dict = None):
        """触发预警"""
        alert = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'type': alert_type,
            'message': message,
            'data': data
        }
        self.alerts.append(alert)
        
        # 打印预警
        print(f"\n{'='*70}")
        print(f"🚨 预警触发 [{alert['timestamp']}]")
        print(f"类型：{alert_type}")
        print(f"消息：{message}")
        if data:
            print(f"数据：{data}")
        print(f"{'='*70}\n")
        
        # 调用所有回调函数
        for callback in self.callbacks:
            try:
                callback(alert)
            except Exception as e:
                print(f"[ERROR] 回调函数执行失败：{e}")
    
    def check_price_breakout(self, code: str, threshold: float = 0.05):
        """
        检查价格突破
        
        Args:
            code: 股票代码
            threshold: 突破阈值 (默认 5%)
        """
        price = self.ds.get_tencent_price_fast(code)
        kline = self.ds.get_sina_kline_fast(code, 60)
        
        if not price or not kline:
            return
        
        current_price = price['price']
        recent_high = max(k['high'] for k in kline[-20:])
        recent_low = min(k['low'] for k in kline[-20:])
        
        # 突破阻力
        if current_price > recent_high * (1 + threshold):
            self.trigger_alert(
                'price_breakout',
                f'{code} 突破阻力位！当前价：{current_price:.2f}元，阻力位：{recent_high:.2f}元，涨幅：{((current_price - recent_high) / recent_high) * 100:.2f}%',
                {'code': code, 'price': current_price, 'resistance': recent_high}
            )
        
        # 跌破支撑
        if current_price < recent_low * (1 - threshold):
            self.trigger_alert(
                'price_breakdown',
                f'{code} 跌破支撑位！当前价：{current_price:.2f}元，支撑位：{recent_low:.2f}元，跌幅：{((current_low - current_price) / current_low) * 100:.2f}%',
                {'code': code, 'price': current_price, 'support': recent_low}
            )
    
    def check_wyckoff_signals(self, code: str):
        """
        检查威科夫信号
        
        Args:
            code: 股票代码
        """
        kline = self.ds.get_sina_kline_fast(code, 60)
        if not kline:
            return
        
        detector = SignalDetector(kline)
        detector.scan_all_signals()
        
        # 检测重要信号
        important_signals = ['SOS', 'Spring', 'LPS', 'SC', 'UTAD']
        new_signals = [s for s in detector.signals if s['type'] in important_signals]
        
        if new_signals:
            for signal in new_signals[-3:]:  # 最近 3 个重要信号
                self.trigger_alert(
                    'wyckoff_signal',
                    f'{code} 威科夫信号：{signal["type"]} @ {signal["price"]:.2f}元',
                    {'code': code, 'signal': signal}
                )
    
    def check_technical_alerts(self, code: str):
        """
        检查技术指标预警
        
        Args:
            code: 股票代码
        """
        kline = self.ds.get_sina_kline_fast(code, 60)
        if not kline:
            return
        
        tech = TechnicalIndicators.calculate_all_indicators(kline)
        
        # RSI 超买/超卖
        rsi = tech['rsi']['current']
        if rsi > 70:
            self.trigger_alert(
                'technical',
                f'{code} RSI 超买！RSI={rsi:.2f}，警惕回调风险',
                {'code': code, 'rsi': rsi, 'signal': 'overbought'}
            )
        elif rsi < 30:
            self.trigger_alert(
                'technical',
                f'{code} RSI 超卖！RSI={rsi:.2f}，关注反弹机会',
                {'code': code, 'rsi': rsi, 'signal': 'oversold'}
            )
        
        # MACD 金叉/死叉
        macd = tech['macd']['current']
        if macd['macd'] > macd['signal'] and macd['histogram'] > 0:
            self.trigger_alert(
                'technical',
                f'{code} MACD 金叉！看涨信号',
                {'code': code, 'macd': macd, 'signal': 'golden_cross'}
            )
        elif macd['macd'] < macd['signal'] and macd['histogram'] < 0:
            self.trigger_alert(
                'technical',
                f'{code} MACD 死叉！看跌信号',
                {'code': code, 'macd': macd, 'signal': 'death_cross'}
            )
    
    def check_sector_heat(self, sector_name: str, threshold: float = 70):
        """
        检查板块热度
        
        Args:
            sector_name: 板块名称
            threshold: 热度阈值 (默认 70)
        """
        sector = SectorAnalyzer()
        analysis = sector.analyze_sector(sector_name)
        
        if analysis['heat_score'] >= threshold:
            self.trigger_alert(
                'sector_heat',
                f'{sector_name} 板块热度高！热度评分：{analysis["heat_score"]:.1f}分，龙头：{analysis["leader"]["name"]}',
                {'sector': sector_name, 'heat_score': analysis['heat_score'], 'leader': analysis['leader']}
            )
    
    def monitor_stocks(self, codes: List[str], interval: int = 60, duration: int = 3600):
        """
        监控股票列表
        
        Args:
            codes: 股票代码列表
            interval: 检查间隔 (秒)
            duration: 监控时长 (秒)
        """
        print(f"开始监控 {len(codes)} 只股票...")
        print(f"检查间隔：{interval}秒，监控时长：{duration}秒")
        print(f"结束时间：{(datetime.now().timestamp() + duration)}")
        print("=" * 70)
        
        start_time = time.time()
        check_count = 0
        
        while time.time() - start_time < duration:
            check_count += 1
            print(f"\n[检查 {check_count}] {datetime.now().strftime('%H:%M:%S')}")
            
            for code in codes:
                # 价格突破
                self.check_price_breakout(code, threshold=0.03)
                
                # 威科夫信号
                self.check_wyckoff_signals(code)
                
                # 技术指标
                self.check_technical_alerts(code)
            
            # 板块热度 (每小时检查一次)
            if check_count % (3600 // interval) == 0:
                self.check_sector_heat('光通信', threshold=70)
            
            time.sleep(interval)
        
        print(f"\n监控结束，共触发 {len(self.alerts)} 次预警")
        return self.alerts
    
    def save_alerts(self, filename: str = 'alerts_log.json'):
        """保存预警日志"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.alerts, f, ensure_ascii=False, indent=2)
        print(f"[OK] 预警日志已保存：{filename}")


# 测试
if __name__ == '__main__':
    print("测试实时预警系统...")
    print("=" * 70)
    
    alert_system = AlertSystem()
    
    # 测试单次检查
    print("\n[1] 测试价格突破预警...")
    alert_system.check_price_breakout('600498', threshold=0.03)
    
    print("\n[2] 测试威科夫信号预警...")
    alert_system.check_wyckoff_signals('600498')
    
    print("\n[3] 测试技术指标预警...")
    alert_system.check_technical_alerts('600498')
    
    print("\n[4] 测试板块热度预警...")
    alert_system.check_sector_heat('光通信', threshold=70)
    
    print("\n[OK] 测试完成")
    print(f"总预警数：{len(alert_system.alerts)}")
    
    # 保存预警日志
    alert_system.save_alerts('alerts_log.json')
