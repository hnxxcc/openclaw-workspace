#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将军 v3.2 实时监控报告
监控：信维通信、华工科技、润泽科技
频率：每 15 分钟
"""

import json
import urllib.request
import time
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

# 监控股票列表
watchlist = [
    {'code': '300136', 'name': '信维通信'},
    {'code': '000988', 'name': '华工科技'},
    {'code': '300442', 'name': '润泽科技'}
]

def get_stock_data(code):
    """获取股票数据"""
    ds = HighSpeedDataSource()
    kline = ds.get_sina_kline_fast(code, 20)
    price = ds.get_tencent_price_fast(code)
    return kline, price

def analyze_stock(code, name, kline, price):
    """分析单只股票"""
    if not kline or not price:
        return None
    
    # 技术指标
    tech = TechnicalIndicators.calculate_all_indicators(kline)
    
    # 威科夫信号
    detector = SignalDetector(kline)
    detector.scan_all_signals()
    stage = detector.determine_stage()
    
    # 量价分析
    vp = VolumePriceAnalyzer(kline)
    overall = vp.generate_volume_price_report().get('overall', {})
    
    # 关键位置
    current_price = price['price']
    recent_high = max(k['high'] for k in kline[-10:])
    recent_low = min(k['low'] for k in kline[-10:])
    
    # 综合评分
    score = tech['summary']['score']
    if 'Markup' in stage: score += 10
    if overall.get('judgment') == '看涨': score += 10
    elif overall.get('judgment') == '看跌': score -= 10
    
    final_score = min(100, max(0, score))
    
    # 操作建议
    if final_score >= 70:
        action = '买入/持有'
        position = '70-100%'
    elif final_score >= 50:
        action = '观望'
        position = '30-50%'
    else:
        action = '卖出/观望'
        position = '0-20%'
    
    return {
        'name': name,
        'code': code,
        'price': current_price,
        'change_pct': price['change_pct'],
        'stage': stage,
        'tech_score': tech['summary']['score'],
        'volume_price': overall.get('judgment', 'N/A'),
        'final_score': final_score,
        'action': action,
        'position': position,
        'resistance': recent_high,
        'support': recent_low,
        'signals': len(detector.signals)
    }

def generate_report():
    """生成监控报告"""
    print("=" * 70)
    print("将军 v3.2 实时监控报告")
    print("=" * 70)
    print(f"报告时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"监控标的：{len(watchlist)}只")
    print("=" * 70)
    
    report_data = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'stocks': []
    }
    
    for stock in watchlist:
        print(f"\n[{stock['code']}] {stock['name']}")
        print("-" * 70)
        
        kline, price = get_stock_data(stock['code'])
        result = analyze_stock(stock['code'], stock['name'], kline, price)
        
        if result:
            report_data['stocks'].append(result)
            
            print(f"  当前价：{result['price']:.2f}元 ({result['change_pct']:+.2f}%)")
            print(f"  威科夫阶段：{result['stage']}")
            print(f"  技术评分：{result['tech_score']}/100")
            print(f"  量价关系：{result['volume_price']}")
            print(f"  综合评分：{result['final_score']}/100")
            print(f"  操作建议：{result['action']}")
            print(f"  仓位建议：{result['position']}")
            print(f"  阻力位：{result['resistance']:.2f}元")
            print(f"  支撑位：{result['support']:.2f}元")
            print(f"  信号数量：{result['signals']}个")
    
    # 保存报告
    filename = f"monitor_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(report_data, f, ensure_ascii=False, indent=2)
    
    print("\n" + "=" * 70)
    print(f"报告已保存：{filename}")
    print("=" * 70)
    
    return report_data

def start_monitoring(interval_minutes=15, duration_hours=4):
    """开始监控"""
    print("=" * 70)
    print("将军 v3.2 实时监控系统启动")
    print("=" * 70)
    print(f"监控标的：{', '.join([s['name'] for s in watchlist])}")
    print(f"监控频率：每{interval_minutes}分钟")
    print(f"监控时长：{duration_hours}小时")
    print(f"启动时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    print("\n")
    
    interval_seconds = interval_minutes * 60
    total_runs = int((duration_hours * 3600) / interval_seconds)
    
    for i in range(total_runs):
        try:
            # 生成报告
            report = generate_report()
            
            # 检查是否需要预警
            for stock in report['stocks']:
                # 价格突破预警
                if stock['change_pct'] > 5:
                    print(f"\n🚨 预警：{stock['name']} 大涨 {stock['change_pct']:+.2f}%！")
                elif stock['change_pct'] < -5:
                    print(f"\n🚨 预警：{stock['name']} 大跌 {stock['change_pct']:+.2f}%！")
                
                # 信号预警
                if stock['signals'] >= 3:
                    print(f"🚨 预警：{stock['name']} 威科夫信号触发！")
            
            # 等待下次检查
            if i < total_runs - 1:
                print(f"\n⏰ 下次检查：{interval_minutes}分钟后")
                print("-" * 70)
                time.sleep(interval_seconds)
                
        except KeyboardInterrupt:
            print("\n\n⚠️  监控被用户中断")
            break
        except Exception as e:
            print(f"\n❌ 错误：{e}")
            time.sleep(60)  # 等待 1 分钟后重试
    
    print("\n" + "=" * 70)
    print("监控结束")
    print("=" * 70)

if __name__ == '__main__':
    # 生成一次报告
    generate_report()
    
    # 如需持续监控，取消下面注释
    # start_monitoring(interval_minutes=15, duration_hours=4)
