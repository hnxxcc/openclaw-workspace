# -*- coding: utf-8 -*-
"""
缠论股票分析系统 - 主程序
"""

import sys
import os
from datetime import datetime

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_fetcher import StockDataFetcher
from chan_core import ChanAnalyzer, FractalType
from chan_visualizer import ChanVisualizer


def analyze_stock(symbol: str, period: str = '101', save_chart: bool = True):
    """
    分析股票
    
    Args:
        symbol: 股票代码 (如 600519, AAPL)
        period: K 线周期 (1/5/15/30/60/101/102)
        save_chart: 是否保存图表
    """
    print(f"\n{'='*80}")
    print(f"缠论股票分析系统")
    print(f"{'='*80}")
    print(f"\n开始分析：{symbol} (周期：{period})")
    print(f"时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # 1. 获取数据
    print("📊 获取 K 线数据...")
    fetcher = StockDataFetcher()
    df = fetcher.fetch_klines(symbol, period=period)
    
    if df.empty:
        print(f"❌ 无法获取 {symbol} 的数据，请检查股票代码是否正确")
        return
    
    print(f"✅ 获取到 {len(df)} 条 K 线数据")
    print(f"   时间范围：{df.index[0].strftime('%Y-%m-%d')} 至 {df.index[-1].strftime('%Y-%m-%d')}")
    print(f"   最新收盘价：{df['close'].iloc[-1]:.2f}")
    
    # 2. 缠论分析
    print("\n🔍 进行缠论结构分析...")
    analyzer = ChanAnalyzer(df)
    result = analyzer.analyze()
    
    # 3. 打印结果
    analyzer.print_analysis()
    
    # 4. 可视化
    if save_chart:
        print("\n📈 生成图表...")
        visualizer = ChanVisualizer(df, analyzer)
        chart_path = visualizer.save_chart(symbol, period)
        print(f"✅ 图表已保存：{chart_path}")
    
    # 5. 输出分析结论
    print("\n" + "="*80)
    print("分析结论")
    print("="*80)
    
    # 当前趋势
    trend = result['current_trend']
    print(f"\n📌 当前趋势：{trend}")
    
    # 最近中枢
    if analyzer.zhongshus:
        last_zs = analyzer.zhongshus[-1]
        current_price = df['close'].iloc[-1]
        
        if current_price > last_zs.high:
            print(f"📌 价格位置：中枢上方 (可能形成第三类买点)")
        elif current_price < last_zs.low:
            print(f"📌 价格位置：中枢下方 (可能形成第三类卖点)")
        else:
            print(f"📌 价格位置：中枢内部 (震荡整理)")
        
        print(f"   最近中枢：[{last_zs.low:.2f}, {last_zs.high:.2f}]")
        print(f"   最新价：{current_price:.2f}")
    
    # 买卖信号
    signals = analyzer.get_signals()
    if signals:
        print(f"\n📌 买卖信号：{len(signals)} 个")
        for signal in signals[-3:]:
            print(f"   {signal['type']}: {signal['price']:.2f} @ {signal['date']}")
    else:
        print(f"\n📌 买卖信号：暂无明确信号")
    
    print("\n" + "="*80)
    print("分析完成!")
    print("="*80 + "\n")
    
    return result


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("用法：python main.py <股票代码> [周期]")
        print("  股票代码：如 600519, AAPL, 00700.HK")
        print("  周期：1(1 分钟), 5(5 分钟), 15, 30, 60, 101(日线), 102(周线)")
        print("\n示例:")
        print("  python main.py 600519        # 日线分析贵州茅台")
        print("  python main.py AAPL 101      # 日线分析苹果")
        print("  python main.py 00700.HK 102  # 周线分析腾讯")
        return
    
    symbol = sys.argv[1]
    period = sys.argv[2] if len(sys.argv) > 2 else '101'
    
    analyze_stock(symbol, period)


if __name__ == '__main__':
    main()
