# -*- coding: utf-8 -*-
"""
缠论可视化模块
使用 matplotlib 绘制 K 线和缠论结构
"""

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle
import pandas as pd
import numpy as np
import os
from datetime import datetime

from chan_core import ChanAnalyzer, FractalType, Direction


class ChanVisualizer:
    """缠论可视化器"""
    
    def __init__(self, df: pd.DataFrame, analyzer: ChanAnalyzer, figsize: tuple = (16, 10)):
        """
        初始化可视化器
        
        Args:
            df: K 线数据
            analyzer: 缠论分析器
            figsize: 图表尺寸
        """
        self.df = df
        self.analyzer = analyzer
        self.figsize = figsize
        
        # 设置中文字体
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
        plt.rcParams['axes.unicode_minus'] = False
    
    def plot_klines(self, ax):
        """绘制 K 线"""
        df = self.df
        
        # 计算涨跌颜色
        colors = ['red' if df['close'].iloc[i] >= df['open'].iloc[i] else 'green' 
                  for i in range(len(df))]
        
        # 绘制 K 线
        for i in range(len(df)):
            date = df.index[i]
            open_p = df['open'].iloc[i]
            close_p = df['close'].iloc[i]
            high_p = df['high'].iloc[i]
            low_p = df['low'].iloc[i]
            
            # 影线
            ax.plot([date, date], [low_p, high_p], color=colors[i], linewidth=0.8)
            
            # 实体
            if open_p <= close_p:
                # 阳线 - 空心
                rect = Rectangle((date, open_p), 0.8, close_p - open_p,
                                facecolor='none', edgecolor='red', linewidth=1)
            else:
                # 阴线 - 实心
                rect = Rectangle((date, open_p), 0.8, close_p - open_p,
                                facecolor='green', edgecolor='green', linewidth=1)
            ax.add_patch(rect)
        
        # 绘制均线
        if len(df) >= 5:
            ma5 = df['close'].rolling(window=5).mean()
            ax.plot(df.index, ma5, 'orange', linewidth=1, label='MA5', alpha=0.7)
        
        if len(df) >= 10:
            ma10 = df['close'].rolling(window=10).mean()
            ax.plot(df.index, ma10, 'blue', linewidth=1, label='MA10', alpha=0.7)
    
    def plot_fractals(self, ax):
        """绘制分型"""
        for fractal in self.analyzer.fractals:
            date = self.df.index[fractal.index]
            price = fractal.price
            
            if fractal.fractal_type == FractalType.TOP:
                # 顶分型 - 向下箭头
                ax.plot(date, price, 'v', color='purple', markersize=12, 
                       markeredgewidth=2, alpha=0.8)
                ax.annotate('顶', (date, price), textcoords="offset points",
                           xytext=(0, 10), ha='center', color='purple', fontsize=8)
            else:
                # 底分型 - 向上箭头
                ax.plot(date, price, '^', color='purple', markersize=12,
                       markeredgewidth=2, alpha=0.8)
                ax.annotate('底', (date, price), textcoords="offset points",
                           xytext=(0, -15), ha='center', color='purple', fontsize=8)
    
    def plot_bis(self, ax):
        """绘制笔"""
        for bi in self.analyzer.bis:
            start_date = self.df.index[bi.start_idx]
            end_date = self.df.index[bi.end_idx]
            
            color = 'red' if bi.is_up else 'green'
            linewidth = 2
            
            ax.plot([start_date, end_date], [bi.start_price, bi.end_price],
                   color=color, linewidth=linewidth, alpha=0.6, linestyle='--')
    
    def plot_segments(self, ax):
        """绘制线段"""
        for segment in self.analyzer.segments:
            start_date = self.df.index[segment.start_idx]
            end_date = self.df.index[segment.end_idx]
            
            color = 'darkred' if segment.is_up else 'darkgreen'
            linewidth = 3
            
            ax.plot([start_date, end_date], [segment.start_price, segment.end_price],
                   color=color, linewidth=linewidth, alpha=0.7)
    
    def plot_zhongshus(self, ax):
        """绘制中枢"""
        for i, zs in enumerate(self.analyzer.zhongshus):
            start_date = self.df.index[zs.start_idx]
            end_date = self.df.index[zs.end_idx]
            
            # 绘制中枢区域
            rect = Rectangle((start_date, zs.low), 
                            (end_date - start_date).days + 1,
                            zs.high - zs.low,
                            facecolor='yellow', edgecolor='orange',
                            linewidth=2, alpha=0.3)
            ax.add_patch(rect)
            
            # 标注中枢
            mid_date = start_date + (end_date - start_date) / 2
            ax.annotate(f'中枢{i+1}', (mid_date, (zs.high + zs.low) / 2),
                       textcoords="offset points", xytext=(0, 0),
                       ha='center', va='center', color='orange',
                       fontsize=9, fontweight='bold')
    
    def create_chart(self, title: str = "缠论分析"):
        """创建完整图表"""
        fig, ax = plt.subplots(figsize=self.figsize)
        
        # 绘制各层结构
        self.plot_klines(ax)
        self.plot_zhongshus(ax)
        self.plot_segments(ax)
        self.plot_bis(ax)
        self.plot_fractals(ax)
        
        # 设置标题和标签
        ax.set_title(title, fontsize=16, fontweight='bold')
        ax.set_xlabel('日期', fontsize=12)
        ax.set_ylabel('价格', fontsize=12)
        
        # 网格
        ax.grid(True, alpha=0.3, linestyle='--')
        
        # 图例
        ax.legend(loc='upper left')
        
        # 格式化 x 轴日期
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
        plt.xticks(rotation=45)
        
        # 调整布局
        plt.tight_layout()
        
        return fig
    
    def save_chart(self, symbol: str, period: str, output_dir: str = None) -> str:
        """
        保存图表
        
        Args:
            symbol: 股票代码
            period: 周期
            output_dir: 输出目录
        
        Returns:
            保存路径
        """
        if output_dir is None:
            output_dir = os.path.dirname(os.path.abspath(__file__))
        
        # 生成文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        period_name = {
            '1': '1F', '5': '5F', '15': '15F', '30': '30F', '60': '60F',
            '101': '日线', '102': '周线', '103': '月线'
        }.get(period, period)
        
        filename = f"chan_{symbol}_{period_name}_{timestamp}.png"
        filepath = os.path.join(output_dir, filename)
        
        # 创建图表
        title = f"{symbol} 缠论分析 - {period_name}"
        fig = self.create_chart(title)
        
        # 保存
        fig.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close(fig)
        
        return filepath
    
    def show_chart(self, symbol: str, period: str):
        """显示图表"""
        title = f"{symbol} 缠论分析 - {period}"
        fig = self.create_chart(title)
        plt.show()


# 测试
if __name__ == '__main__':
    # 创建测试数据
    dates = pd.date_range('2024-01-01', periods=100, freq='D')
    np.random.seed(42)
    
    close = 100 + np.cumsum(np.random.randn(100) * 2)
    high = close + np.abs(np.random.randn(100))
    low = close - np.abs(np.random.randn(100))
    open_price = close - np.random.randn(100)
    
    df = pd.DataFrame({
        'open': open_price,
        'high': high,
        'low': low,
        'close': close
    }, index=dates)
    
    analyzer = ChanAnalyzer(df)
    analyzer.analyze()
    
    visualizer = ChanVisualizer(df, analyzer)
    visualizer.show_chart('TEST', '101')
