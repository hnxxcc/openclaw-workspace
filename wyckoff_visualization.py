#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
威科夫分析可视化系统
支持：
1. K 线图 + 成交量
2. 信号标注
3. 威科夫阶段背景
4. 量价指标
5. 多周期对比
"""

import sys
import io
import json
from datetime import datetime
from typing import Dict, List, Optional

# 检查 matplotlib
try:
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from matplotlib.patches import Rectangle
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("⚠️ matplotlib 未安装，请运行：pip install matplotlib")

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


class WyckoffVisualizer:
    """威科夫分析可视化器"""
    
    def __init__(self, kline_data: List[Dict], signals: List[Dict] = None, 
                 stage: str = 'Unknown', vp_report: Dict = None):
        """
        初始化可视化器
        
        Args:
            kline_data: K 线数据
            signals: 信号列表
            stage: 威科夫阶段
            vp_report: 量价分析报告
        """
        self.kline_data = kline_data
        self.signals = signals if signals else []
        self.stage = stage
        self.vp_report = vp_report if vp_report else {}
        
        if not MATPLOTLIB_AVAILABLE:
            raise ImportError("matplotlib 未安装")
    
    def plot_kline_with_signals(self, save_path: str = 'wyckoff_kline.png', 
                                 figsize: tuple = (14, 10)):
        """
        绘制 K 线图并标注信号
        
        Args:
            save_path: 保存路径
            figsize: 图片大小
        """
        fig, axes = plt.subplots(3, 1, figsize=figsize, gridspec_kw={'height_ratios': [3, 1, 1]})
        fig.suptitle(f'威科夫分析 - 信号标注 (阶段：{self.stage})', fontsize=16, fontweight='bold')
        
        # 准备数据
        dates = list(range(len(self.kline_data)))
        opens = [k['open'] for k in self.kline_data]
        highs = [k['high'] for k in self.kline_data]
        lows = [k['low'] for k in self.kline_data]
        closes = [k['close'] for k in self.kline_data]
        volumes = [k['volume'] for k in self.kline_data]
        
        # 1. K 线图
        ax1 = axes[0]
        ax1.set_ylabel('价格 (元)', fontsize=12)
        ax1.set_title('K 线图 + 信号标注', fontsize=12, fontweight='bold')
        
        # 绘制 K 线
        for i in range(len(self.kline_data)):
            color = 'red' if closes[i] > opens[i] else 'green'
            # 实体
            ax1.plot([dates[i], dates[i]], [opens[i], closes[i]], color=color, linewidth=2)
            # 影线
            ax1.plot([dates[i], dates[i]], [lows[i], highs[i]], color=color, linewidth=1)
        
        # 标注信号
        signal_colors = {
            'SC': 'blue', 'AR': 'cyan', 'ST': 'lightblue',
            'Spring': 'green', 'SOS': 'red', 'LPS': 'orange',
            'UT': 'purple', 'UTAD': 'magenta'
        }
        
        for signal in self.signals:
            idx = signal['index']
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
                                 alpha=0.7, edgecolors='black'))
        
        ax1.grid(True, alpha=0.3)
        ax1.set_xlim(-1, len(dates))
        
        # 2. 成交量图
        ax2 = axes[1]
        ax2.set_ylabel('成交量', fontsize=12)
        ax2.set_title('成交量', fontsize=12, fontweight='bold')
        
        vol_colors = ['red' if closes[i] > opens[i] else 'green' for i in range(len(volumes))]
        ax2.bar(dates, volumes, color=vol_colors, alpha=0.7, width=0.8)
        ax2.grid(True, alpha=0.3)
        ax2.set_xlim(-1, len(dates))
        
        # 3. 量价指标
        ax3 = axes[2]
        ax3.set_ylabel('指标', fontsize=12)
        ax3.set_title('量价分析指标', fontsize=12, fontweight='bold')
        
        # 显示量价分析结果
        if self.vp_report:
            overall = self.vp_report.get('overall', {})
            judgment = overall.get('judgment', 'N/A')
            strength = overall.get('strength', 'N/A')
            bullish = overall.get('bullish_signals', 0)
            bearish = overall.get('bearish_signals', 0)
            
            # 绘制信号柱
            categories = ['看涨信号', '看跌信号']
            values = [bullish, bearish]
            colors = ['red', 'green']
            
            bars = ax3.bar(categories, values, color=colors, alpha=0.7)
            ax3.set_ylim(0, max(values) + 2 if values else 10)
            
            # 添加文字说明
            ax3.text(0.5, max(values) + 1, 
                    f'综合判断：{judgment}\n强度：{strength}',
                    ha='center', va='bottom',
                    bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.7))
        
        ax3.grid(True, alpha=0.3)
        
        # 调整布局
        plt.tight_layout()
        
        # 保存图片
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"✅ K 线图已保存：{save_path}")
    
    def plot_stage_background(self, save_path: str = 'wyckoff_stage.png',
                               figsize: tuple = (14, 8)):
        """
        绘制威科夫阶段背景图
        
        Args:
            save_path: 保存路径
            figsize: 图片大小
        """
        fig, ax = plt.subplots(figsize=figsize)
        
        # 威科夫周期背景色
        stage_colors = {
            'Accumulation': '#90EE90',  # 吸筹 - 浅绿
            'Markup': '#87CEEB',  # 拉升 - 浅蓝
            'Distribution': '#FFB6C1',  # 派发 - 浅红
            'Markdown': '#FFD700',  # 下跌 - 浅黄
            'Consolidation': '#D3D3D3'  # 整理 - 浅灰
        }
        
        # 确定当前阶段颜色
        current_color = stage_colors.get('Consolidation', 'white')
        for stage_name, color in stage_colors.items():
            if stage_name.lower() in self.stage.lower():
                current_color = color
                break
        
        # 绘制背景
        ax.set_facecolor(current_color)
        ax.add_patch(Rectangle((0, 0), 1, 1, facecolor=current_color, alpha=0.3))
        
        # 显示阶段信息
        ax.text(0.5, 0.6, f'当前阶段', ha='center', va='bottom',
               fontsize=14, fontweight='bold')
        ax.text(0.5, 0.4, self.stage, ha='center', va='top',
               fontsize=20, fontweight='bold', color='darkblue')
        
        # 信号统计
        if self.signals:
            signal_counts = {}
            for sig in self.signals:
                sig_type = sig['type']
                signal_counts[sig_type] = signal_counts.get(sig_type, 0) + 1
            
            # 显示信号统计
            y_pos = 0.3
            for sig_type, count in signal_counts.items():
                ax.text(0.5, y_pos, f'{sig_type}: {count}个',
                       ha='center', va='top', fontsize=12)
                y_pos -= 0.05
        
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"✅ 阶段图已保存：{save_path}")
    
    def plot_multi_timeframe(self, timeframe_data: Dict[str, List[Dict]],
                              save_path: str = 'multi_timeframe.png',
                              figsize: tuple = (14, 12)):
        """
        绘制多周期对比图
        
        Args:
            timeframe_data: 多周期数据 {周期名：K 线数据}
            save_path: 保存路径
            figsize: 图片大小
        """
        n_timeframes = len(timeframe_data)
        fig, axes = plt.subplots(n_timeframes, 1, figsize=figsize)
        
        if n_timeframes == 1:
            axes = [axes]
        
        fig.suptitle('多周期对比分析', fontsize=16, fontweight='bold')
        
        colors = {'weekly': 'blue', 'daily': 'red', '60min': 'green', '30min': 'orange'}
        
        for idx, (name, data) in enumerate(timeframe_data.items()):
            ax = axes[idx]
            
            if not data:
                continue
            
            # 准备数据
            dates = list(range(len(data)))
            opens = [k['open'] for k in data]
            closes = [k['close'] for k in data]
            
            # 绘制价格线
            color = colors.get(name, 'black')
            ax.plot(dates, closes, color=color, linewidth=2, label=f'{name} close')
            ax.fill_between(dates, opens, closes, alpha=0.3, color=color)
            
            ax.set_ylabel('价格', fontsize=11)
            ax.set_title(f'{name.upper()} 周期', fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.legend()
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"✅ 多周期图已保存：{save_path}")
    
    def generate_all_charts(self, prefix: str = 'wyckoff'):
        """
        生成所有图表
        
        Args:
            prefix: 文件名前缀
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # 1. K 线图 + 信号
        kline_path = f'{prefix}_kline_{timestamp}.png'
        self.plot_kline_with_signals(save_path=kline_path)
        
        # 2. 阶段背景图
        stage_path = f'{prefix}_stage_{timestamp}.png'
        self.plot_stage_background(save_path=stage_path)
        
        print(f"\n✅ 所有图表已生成 (前缀：{prefix})")
        return {
            'kline': kline_path,
            'stage': stage_path
        }


def create_sample_visualization():
    """创建示例可视化"""
    import random
    random.seed(42)
    
    # 生成模拟 K 线
    kline_data = []
    base_price = 78.43
    base_volume = 100000
    
    for i in range(60):
        change = random.uniform(-0.03, 0.03)
        open_price = base_price * (1 + change)
        close_price = open_price * (1 + random.uniform(-0.02, 0.02))
        
        volume = base_volume * random.uniform(0.8, 1.5)
        
        kline_data.append({
            'date': f'2026-{(i//30)+1:02d}-{i%30+1:02d}',
            'open': open_price,
            'close': close_price,
            'high': max(open_price, close_price) * 1.02,
            'low': min(open_price, close_price) * 0.98,
            'volume': volume,
            'change_pct': ((close_price - open_price) / open_price) * 100
        })
        
        base_price = close_price
    
    # 模拟信号
    signals = [
        {'type': 'SC', 'index': 20, 'price': 65.5, 'date': '2026-01-20'},
        {'type': 'AR', 'index': 22, 'price': 70.2, 'date': '2026-01-22'},
        {'type': 'Spring', 'index': 25, 'price': 68.5, 'date': '2026-01-25'},
        {'type': 'SOS', 'index': 30, 'price': 75.8, 'date': '2026-01-30'},
    ]
    
    # 量价报告
    vp_report = {
        'overall': {
            'judgment': '看涨',
            'strength': '中',
            'bullish_signals': 3,
            'bearish_signals': 1
        }
    }
    
    # 创建可视化器
    visualizer = WyckoffVisualizer(
        kline_data=kline_data,
        signals=signals,
        stage='Markup (拉升期)',
        vp_report=vp_report
    )
    
    # 生成图表
    charts = visualizer.generate_all_charts('wyckoff_demo')
    
    print("\n" + "=" * 70)
    print("📊 威科夫可视化示例生成完成")
    print("=" * 70)
    print(f"\n生成的图表:")
    for name, path in charts.items():
        print(f"  {name}: {path}")
    
    return charts


def main():
    """主函数"""
    if not MATPLOTLIB_AVAILABLE:
        print("❌ matplotlib 未安装，无法生成可视化图表")
        print("请运行：pip install matplotlib")
        return
    
    print("=" * 70)
    print("📊 威科夫可视化系统")
    print("=" * 70)
    
    # 创建示例可视化
    charts = create_sample_visualization()
    
    print("\n" + "=" * 70)
    print("✅ 可视化完成！")
    print("=" * 70)


if __name__ == '__main__':
    main()
