#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
威科夫信号回测系统
功能：
1. 历史信号回测
2. 胜率统计
3. 收益曲线
4. 参数优化
"""

import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import random

class WyckoffBacktester:
    """威科夫回测器"""
    
    def __init__(self, initial_capital: float = 100000):
        """
        初始化回测器
        
        Args:
            initial_capital: 初始资金，默认 10 万
        """
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.position = 0  # 持仓数量
        self.trades = []  # 交易记录
        self.equity_curve = []  # 资金曲线
        
    def reset(self):
        """重置回测状态"""
        self.capital = self.initial_capital
        self.position = 0
        self.trades = []
        self.equity_curve = []
    
    def simulate_buy(self, price: float, quantity: int, date: str, signal: str):
        """模拟买入"""
        cost = price * quantity
        if cost <= self.capital * 0.95:  # 保留 5% 现金
            self.capital -= cost
            self.position += quantity
            self.trades.append({
                'type': 'buy',
                'date': date,
                'price': price,
                'quantity': quantity,
                'signal': signal,
                'cost': cost
            })
            return True
        return False
    
    def simulate_sell(self, price: float, quantity: int, date: str, reason: str):
        """模拟卖出"""
        if quantity <= self.position:
            revenue = price * quantity
            self.capital += revenue
            self.position -= quantity
            
            # 计算盈亏
            buy_trade = self.trades[-1] if self.trades else None
            profit = 0
            if buy_trade:
                profit = (price - buy_trade['price']) * quantity
            
            self.trades.append({
                'type': 'sell',
                'date': date,
                'price': price,
                'quantity': quantity,
                'reason': reason,
                'profit': profit
            })
            return True
        return False
    
    def calculate_metrics(self, kline_data: List[Dict]) -> Dict:
        """计算回测指标"""
        if not self.trades:
            return {'error': '无交易记录'}
        
        # 计算总收益
        total_profit = sum(t.get('profit', 0) for t in self.trades if t['type'] == 'sell')
        total_return = (total_profit / self.initial_capital) * 100
        
        # 计算胜率
        winning_trades = [t for t in self.trades if t['type'] == 'sell' and t.get('profit', 0) > 0]
        losing_trades = [t for t in self.trades if t['type'] == 'sell' and t.get('profit', 0) <= 0]
        win_rate = (len(winning_trades) / len(losing_trades + winning_trades) * 100) if (losing_trades + winning_trades) else 0
        
        # 计算最大回撤
        max_drawdown = 0
        peak = self.initial_capital
        for trade in self.trades:
            if trade['type'] == 'sell':
                current_value = self.capital + (self.position * trade['price'])
                if current_value > peak:
                    peak = current_value
                drawdown = ((peak - current_value) / peak) * 100
                if drawdown > max_drawdown:
                    max_drawdown = drawdown
        
        # 计算夏普比率 (简化版)
        if len(self.equity_curve) > 1:
            returns = [(self.equity_curve[i] - self.equity_curve[i-1]) / self.equity_curve[i-1] 
                      for i in range(1, len(self.equity_curve))]
            avg_return = sum(returns) / len(returns) if returns else 0
            std_return = (sum((r - avg_return) ** 2 for r in returns) / len(returns)) ** 0.5 if returns else 1
            sharpe_ratio = (avg_return / std_return) * (252 ** 0.5) if std_return > 0 else 0
        else:
            sharpe_ratio = 0
        
        return {
            'total_profit': total_profit,
            'total_return': total_return,
            'win_rate': win_rate,
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'total_trades': len([t for t in self.trades if t['type'] == 'sell']),
            'final_capital': self.capital + (self.position * kline_data[-1]['close'] if kline_data else 0)
        }
    
    def backtest_signals(self, kline_data: List[Dict], signals: List[Dict], 
                        stop_loss_pct: float = 0.05, take_profit_pct: float = 0.15) -> Dict:
        """
        回测信号策略
        
        Args:
            kline_data: K 线数据
            signals: 威科夫信号列表
            stop_loss_pct: 止损百分比 (默认 5%)
            take_profit_pct: 止盈百分比 (默认 15%)
        
        Returns:
            回测结果
        """
        self.reset()
        
        entry_price = 0
        entry_signal = None
        
        for signal in signals:
            signal_type = signal['type']
            signal_date = signal['date']
            signal_price = signal['price']
            
            # 买入信号：SOS, Spring, LPS
            if signal_type in ['SOS', 'Spring', 'LPS'] and self.position == 0:
                quantity = int((self.capital * 0.95) / signal_price)
                if quantity > 0:
                    self.simulate_buy(signal_price, quantity, signal_date, signal_type)
                    entry_price = signal_price
                    entry_signal = signal_type
            
            # 卖出信号：UT, UTAD, 或止盈止损
            elif self.position > 0:
                # 止盈
                if signal_price >= entry_price * (1 + take_profit_pct):
                    self.simulate_sell(signal_price, self.position, signal_date, '止盈')
                    entry_price = 0
                    entry_signal = None
                # 止损
                elif signal_price <= entry_price * (1 - stop_loss_pct):
                    self.simulate_sell(signal_price, self.position, signal_date, '止损')
                    entry_price = 0
                    entry_signal = None
                # 威科夫卖出信号
                elif signal_type in ['UT', 'UTAD']:
                    self.simulate_sell(signal_price, self.position, signal_date, f'{signal_type}信号')
                    entry_price = 0
                    entry_signal = None
            
            # 记录资金曲线
            current_value = self.capital + (self.position * signal_price)
            self.equity_curve.append(current_value)
        
        # 计算指标
        metrics = self.calculate_metrics(kline_data)
        metrics['signals_tested'] = len(signals)
        metrics['parameters'] = {
            'stop_loss': stop_loss_pct,
            'take_profit': take_profit_pct
        }
        
        return metrics
    
    def optimize_parameters(self, kline_data: List[Dict], signals: List[Dict]) -> Dict:
        """
        参数优化 (网格搜索)
        
        Args:
            kline_data: K 线数据
            signals: 信号列表
        
        Returns:
            最优参数
        """
        best_params = {'stop_loss': 0.05, 'take_profit': 0.15}
        best_return = -100
        
        # 测试不同参数组合
        stop_loss_values = [0.03, 0.05, 0.08, 0.10]
        take_profit_values = [0.10, 0.15, 0.20, 0.25]
        
        results = []
        
        for sl in stop_loss_values:
            for tp in take_profit_values:
                metrics = self.backtest_signals(kline_data, signals, sl, tp)
                total_return = metrics.get('total_return', -100)
                
                results.append({
                    'stop_loss': sl,
                    'take_profit': tp,
                    'total_return': total_return,
                    'win_rate': metrics.get('win_rate', 0),
                    'sharpe_ratio': metrics.get('sharpe_ratio', 0)
                })
                
                if total_return > best_return:
                    best_return = total_return
                    best_params = {'stop_loss': sl, 'take_profit': tp}
        
        return {
            'best_params': best_params,
            'best_return': best_return,
            'all_results': results
        }
    
    def print_results(self, metrics: Dict):
        """打印回测结果"""
        print("=" * 70)
        print("威科夫信号回测结果")
        print("=" * 70)
        
        print(f"\n总收益：{metrics.get('total_profit', 0):.2f}元 ({metrics.get('total_return', 0):.2f}%)")
        print(f"最终资金：{metrics.get('final_capital', 0):.2f}元")
        print(f"交易次数：{metrics.get('total_trades', 0)}")
        print(f"胜率：{metrics.get('win_rate', 0):.1f}%")
        print(f"盈利交易：{metrics.get('winning_trades', 0)}")
        print(f"亏损交易：{metrics.get('losing_trades', 0)}")
        print(f"最大回撤：{metrics.get('max_drawdown', 0):.2f}%")
        print(f"夏普比率：{metrics.get('sharpe_ratio', 0):.2f}")
        
        params = metrics.get('parameters', {})
        if params:
            print(f"\n参数设置:")
            print(f"  止损：{params.get('stop_loss', 0)*100:.1f}%")
            print(f"  止盈：{params.get('take_profit', 0)*100:.1f}%")
        
        print("=" * 70)


# 测试
if __name__ == '__main__':
    print("测试威科夫回测系统...")
    print("=" * 70)
    
    # 生成测试数据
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
    
    # 生成模拟信号
    signals = [
        {'type': 'SOS', 'date': '2026-02-01', 'price': 95.0},
        {'type': 'LPS', 'date': '2026-02-15', 'price': 98.0},
        {'type': 'SOS', 'date': '2026-03-01', 'price': 105.0},
        {'type': 'UT', 'date': '2026-03-15', 'price': 115.0},
    ]
    
    # 回测
    backtester = WyckoffBacktester(initial_capital=100000)
    metrics = backtester.backtest_signals(kline_data, signals, stop_loss_pct=0.05, take_profit_pct=0.15)
    
    # 打印结果
    backtester.print_results(metrics)
    
    # 参数优化
    print("\n参数优化...")
    opt_result = backtester.optimize_parameters(kline_data, signals)
    
    print(f"\n最优参数:")
    print(f"  止损：{opt_result['best_params']['stop_loss']*100:.1f}%")
    print(f"  止盈：{opt_result['best_params']['take_profit']*100:.1f}%")
    print(f"  收益：{opt_result['best_return']:.2f}%")
    
    print("\n[OK] 测试完成")
