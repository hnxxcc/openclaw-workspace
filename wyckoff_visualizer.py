#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
威科夫可视化图表系统
功能：
1. K 线图 + 成交量
2. 威科夫信号标注
3. 技术指标叠加 (MA/MACD/RSI)
4. 关键位置标注
5. 保存为 PNG/HTML
"""

import json
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle
from datetime import datetime
from typing import List, Dict, Optional
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

class WyckoffVisualizer:
    """威科夫可视化器"""
    
    def __init__(self, kline_data: List[Dict], signals: List[Dict] = None, 
                 tech_indicators: Dict = None, key_levels: Dict = None):
        """
        初始化可视化器
        
        Args:
            kline_data: K 线数据
            signals: 威科夫信号列表
            tech_indicators: 技术指标数据
            key_levels: 关键位置
        """
        self.kline_data = kline_data
        self.signals = signals if signals else []
        self.tech_indicators = tech_indicators if tech_indicators else {}
        self.key_levels = key_levels if key_levels else {}
        
        # 准备数据
        self.dates = [k['date'] for k in kline_data]
        self.opens = [k['open'] for k in kline_data]
        self.highs = [k['high'] for k in kline_data]
        self.lows = [k['low'] for k in kline_data]
        self.closes = [k['close'] for k in kline_data]
        self.volumes = [k['volume'] for k in kline_data]
    
    def plot_kline_with_signals(self, title: str = '威科夫分析', 
                                 save_path: str = 'wyckoff_chart.png',
                                 figsize: tuple = (14, 10)):
        """
        绘制 K 线图并标注信号
        
        Args:
            title: 图表标题
            save_path: 保存路径
            figsize: 图表大小
        """
        fig, axes = plt.subplots(3, 1, figsize=figsize, gridspec_kw={'height_ratios': [3, 1, 1]})
        fig.suptitle(f'{title}', fontsize=16, fontweight='bold')
        
        # 1. K 线图
        ax1 = axes[0]
        ax1.set_ylabel('价格 (元)', fontsize=12)
        
        # 绘制 K 线
        for i in range(len(self.kline_data)):
            color = 'red' if self.closes[i] > self.opens[i] else 'green'
            # 实体
            ax1.plot([i, i], [self.opens[i], self.closes[i]], color=color, linewidth=2)
            # 影线
            ax1.plot([i, i], [self.lows[i], self.highs[i]], color=color, linewidth=1)
        
        # 绘制均线
        if self.tech_indicators and 'ma' in self.tech_indicators:
            ma = self.tech_indicators['ma']
            if isinstance(ma.get('ma5'), list) and ma['ma5']:
                ax1.plot(range(len(ma['ma5'])), ma['ma5'], label='MA5', linewidth=1, linestyle='--')
            if isinstance(ma.get('ma10'), list) and ma['ma10']:
                ax1.plot(range(len(ma['ma10'])), ma['ma10'], label='MA10', linewidth=1, linestyle='--')
            if isinstance(ma.get('ma20'), list) and ma['ma20']:
                ax1.plot(range(len(ma['ma20'])), ma['ma20'], label='MA20', linewidth=1, linestyle='--')
            ax1.legend(loc='upper left')
        
        # 标注威科夫信号
        signal_colors = {
            'SC': 'blue', 'AR': 'cyan', 'ST': 'lightblue',
            'Spring': 'green', 'SOS': 'red', 'LPS': 'orange',
            'UT': 'purple', 'UTAD': 'magenta'
        }
        
        for signal in self.signals:
            # 找到信号对应的日期索引
            signal_date = signal.get('date', '')
            try:
                idx = self.dates.index(signal_date)
            except:
                idx = len(self.dates) - 1
            
            price = signal['price']
            sig_type = signal['type']
            color = signal_colors.get(sig_type, 'black')
            
            # 标注
            ax1.scatter([idx], [price], color=color, s=200, marker='^', 
                       edgecolors='black', linewidths=2, zorder=5)
            ax1.annotate(f'{sig_type}\n{price:.2f}', 
                        xy=(idx, price), xytext=(idx, price * 1.02),
                        fontsize=9, ha='center', 
                        bbox=dict(boxstyle='round,pad=0.3', facecolor=color, 
                                 alpha=0.7, edgecolor='black'))
        
        # 标注关键位置
        if self.key_levels:
            if self.key_levels.get('resistance_1'):
                ax1.axhline(y=self.key_levels['resistance_1'], color='red', linestyle='--', 
                           linewidth=1, alpha=0.5, label='阻力 1')
            if self.key_levels.get('support_1'):
                ax1.axhline(y=self.key_levels['support_1'], color='green', linestyle='--', 
                           linewidth=1, alpha=0.5, label='支撑 1')
        
        ax1.grid(True, alpha=0.3)
        ax1.set_xlim(-1, len(self.dates))
        ax1.legend()
        
        # 2. 成交量图
        ax2 = axes[1]
        ax2.set_ylabel('成交量', fontsize=12)
        
        vol_colors = ['red' if self.closes[i] > self.opens[i] else 'green' for i in range(len(self.volumes))]
        ax2.bar(range(len(self.volumes)), self.volumes, color=vol_colors, alpha=0.7, width=0.8)
        ax2.grid(True, alpha=0.3)
        ax2.set_xlim(-1, len(self.dates))
        
        # 3. MACD 或 RSI
        ax3 = axes[2]
        ax3.set_ylabel('指标', fontsize=12)
        
        if self.tech_indicators and 'macd' in self.tech_indicators:
            macd = self.tech_indicators['macd']
            if macd.get('macd'):
                ax3.plot(range(len(macd['macd'])), macd['macd'], label='MACD', linewidth=1)
            if macd.get('signal'):
                ax3.plot(range(len(macd['signal'])), macd['signal'], label='Signal', linewidth=1)
            if macd.get('histogram'):
                ax3.bar(range(len(macd['histogram'])), macd['histogram'], 
                       color=['red' if h > 0 else 'green' for h in macd['histogram']], 
                       alpha=0.5, width=0.8)
            ax3.legend()
        elif self.tech_indicators and 'rsi' in self.tech_indicators:
            rsi = self.tech_indicators['rsi']
            if rsi.get('rsi'):
                ax3.plot(range(len(rsi['rsi'])), rsi['rsi'], label='RSI', linewidth=1)
                ax3.axhline(y=70, color='red', linestyle='--', linewidth=1, alpha=0.5)
                ax3.axhline(y=30, color='green', linestyle='--', linewidth=1, alpha=0.5)
            ax3.legend()
        
        ax3.grid(True, alpha=0.3)
        ax3.set_xlim(-1, len(self.dates))
        
        # 调整布局
        plt.tight_layout()
        
        # 保存图片
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"[OK] 图表已保存：{save_path}")
        return save_path
    
    def plot_multi_indicator(self, save_path: str = 'multi_indicator.png',
                              figsize: tuple = (14, 12)):
        """
        绘制多指标叠加图
        
        Args:
            save_path: 保存路径
            figsize: 图表大小
        """
        if not self.tech_indicators:
            print("[WARN] 无技术指标数据")
            return
        
        fig, axes = plt.subplots(4, 1, figsize=figsize, gridspec_kw={'height_ratios': [2, 1, 1, 1]})
        fig.suptitle('多技术指标分析', fontsize=16, fontweight='bold')
        
        # 1. K 线 + 均线
        ax1 = axes[0]
        ax1.set_ylabel('价格 (元)')
        
        for i in range(len(self.kline_data)):
            color = 'red' if self.closes[i] > self.opens[i] else 'green'
            ax1.plot([i, i], [self.opens[i], self.closes[i]], color=color, linewidth=2)
            ax1.plot([i, i], [self.lows[i], self.highs[i]], color=color, linewidth=1)
        
        if self.tech_indicators.get('ma'):
            ma = self.tech_indicators['ma']
            if ma.get('ma5'):
                ax1.plot(range(len(ma['ma5'])), ma['ma5'], label='MA5', linewidth=1)
            if ma.get('ma10'):
                ax1.plot(range(len(ma['ma10'])), ma['ma10'], label='MA10', linewidth=1)
            if ma.get('ma20'):
                ax1.plot(range(len(ma['ma20'])), ma['ma20'], label='MA20', linewidth=1)
        
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. MACD
        ax2 = axes[1]
        if self.tech_indicators.get('macd'):
            macd = self.tech_indicators['macd']
            ax2.plot(range(len(macd['macd'])), macd['macd'], label='MACD', linewidth=1)
            ax2.plot(range(len(macd['signal'])), macd['signal'], label='Signal', linewidth=1)
            ax2.bar(range(len(macd['histogram'])), macd['histogram'], 
                   color=['red' if h > 0 else 'green' for h in macd['histogram']], 
                   alpha=0.5, width=0.8)
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        ax2.set_ylabel('MACD')
        
        # 3. RSI
        ax3 = axes[2]
        if self.tech_indicators.get('rsi'):
            rsi = self.tech_indicators['rsi']
            ax3.plot(range(len(rsi['rsi'])), rsi['rsi'], label='RSI', linewidth=1)
            ax3.axhline(y=70, color='red', linestyle='--', linewidth=1, alpha=0.5)
            ax3.axhline(y=30, color='green', linestyle='--', linewidth=1, alpha=0.5)
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        ax3.set_ylabel('RSI')
        ax3.set_ylim(0, 100)
        
        # 4. KDJ
        ax4 = axes[3]
        if self.tech_indicators.get('kdj'):
            kdj = self.tech_indicators['kdj']
            ax4.plot(range(len(kdj['k'])), kdj['k'], label='K', linewidth=1)
            ax4.plot(range(len(kdj['d'])), kdj['d'], label='D', linewidth=1)
            ax4.plot(range(len(kdj['j'])), kdj['j'], label='J', linewidth=1)
            ax4.axhline(y=80, color='red', linestyle='--', linewidth=1, alpha=0.5)
            ax4.axhline(y=20, color='green', linestyle='--', linewidth=1, alpha=0.5)
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        ax4.set_ylabel('KDJ')
        ax4.set_ylim(0, 100)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"[OK] 多指标图已保存：{save_path}")
        return save_path


# 测试
if __name__ == '__main__':
    print("测试可视化图表系统...")
    print("=" * 70)
    
    # 生成测试数据
    import random
    random.seed(42)
    
    kline_data = []
    base_price = 100
    
    for i in range(60):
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
    
    # 模拟信号
    signals = [
        {'type': 'SOS', 'date': kline_data[20]['date'], 'price': kline_data[20]['close']},
        {'type': 'LPS', 'date': kline_data[30]['date'], 'price': kline_data[30]['close']},
        {'type': 'UT', 'date': kline_data[50]['date'], 'price': kline_data[50]['close']}
    ]
    
    # 模拟技术指标
    from technical_indicators import TechnicalIndicators
    tech = TechnicalIndicators.calculate_all_indicators(kline_data)
    
    # 关键位置
    key_levels = {
        'resistance_1': max(k['high'] for k in kline_data[-20:]),
        'support_1': min(k['low'] for k in kline_data[-20:])
    }
    
    # 创建可视化器
    visualizer = WyckoffVisualizer(kline_data, signals, tech, key_levels)
    
    # 绘制 K 线图 + 信号
    print("\n[1] 绘制 K 线图 + 信号...")
    chart1 = visualizer.plot_kline_with_signals(title='烽火通信 (600498) 威科夫分析',
                                                 save_path='600498_wyckoff_chart.png')
    
    # 绘制多指标图
    print("\n[2] 绘制多指标图...")
    chart2 = visualizer.plot_multi_indicator(save_path='multi_indicator_chart.png')
    
    print("\n[OK] 测试完成")
    print(f"图表 1: {chart1}")
    print(f"图表 2: {chart2}")
