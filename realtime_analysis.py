#!/usr/bin/env python3
import sys
import json
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from signal_detection import SignalDetector
from technical_indicators import TechnicalIndicators
from volume_price_analysis import VolumePriceAnalyzer

watchlist = [
    {'code': '300136', 'name': '信维通信'},
    {'code': '600498', 'name': '烽火通信'},
    {'code': '000988', 'name': '华工科技'},
    {'code': '601888', 'name': '中国中免'}
]

ds = HighSpeedDataSource()
results = []
lines = [f"📊 实时分析 ({datetime.now().strftime('%Y-%m-%d %H:%M')})", "=" * 70]

for s in watchlist:
    code = s['code']
    name = s['name']
    
    # 获取 K 线用于技术指标和信号分析
    kline = ds.get_sina_kline_fast(code, 60)
    # 获取实时价格
    price = ds.get_tencent_price_fast(code)
    
    if not kline or not price:
        lines.append(f"❌ {name}: 数据获取失败")
        continue
    
    # 更新 K 线最后一条为实时价格 (近似处理)
    kline[-1]['close'] = price['price']
    kline[-1]['high'] = max(kline[-1]['high'], price.get('high', price['price']))
    kline[-1]['low'] = min(kline[-1]['low'], price.get('low', price['price']))
    
    tech = TechnicalIndicators.calculate_all_indicators(kline)
    detector = SignalDetector(kline)
    detector.scan_all_signals()
    stage = detector.determine_stage()
    vp = VolumePriceAnalyzer(kline)
    vp_report = vp.generate_volume_price_report()
    
    score = tech['summary']['score']
    if 'Markup' in stage: score += 10
    if 'Distribution' in stage: score -= 15
    if 'Markdown' in stage: score -= 20
    if vp_report.get('overall', {}).get('judgment') == '看涨': score += 10
    elif vp_report.get('overall', {}).get('judgment') == '看跌': score -= 10
    score = min(100, max(0, score))
    
    action = '买入/持有' if score >= 70 else '观望' if score >= 50 else '卖出/观望'
    emoji = "[绿]" if score >= 70 else "[黄]" if score >= 50 else "[红]"
    
    lines.append(f"{emoji} {name}: {price['price']:.2f}元 ({price['change_pct']:+.2f}%)")
    lines.append(f"   阶段：{stage} | 评分：{score}/100 | 策略：{action}")
    lines.append(f"   RSI: {tech['rsi'].get('current', 0):.1f} | 量价：{vp_report.get('overall', {}).get('judgment', 'N/A')}")
    lines.append("")
    
    results.append({
        'name': name, 'code': code, 
        'price': price['price'], 
        'change_pct': price['change_pct'], 
        'stage': stage, 
        'score': score,
        'action': action, 
        'rsi': tech['rsi'].get('current', 0)
    })

lines.extend(["=" * 70, f"数据时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} (盘中实时)"])

output_fn = 'realtime_analysis_output.txt'
with open(output_fn, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

data_fn = f"realtime_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(data_fn, 'w', encoding='utf-8') as f:
    json.dump({'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'stocks': results}, f, ensure_ascii=False, indent=2)

with open('realtime_status.txt', 'w', encoding='utf-8') as f:
    f.write(f"OK:{output_fn}:{data_fn}")
