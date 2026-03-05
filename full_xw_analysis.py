#!/usr/bin/env python3
import sys
import json
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

code = '300136'
name = '信维通信'

ds = HighSpeedDataSource()
kline = ds.get_sina_kline_fast(code, 60)
price = ds.get_tencent_price_fast(code)

if not kline or not price:
    print("数据获取失败")
    sys.exit(1)

# 技术指标
tech = TechnicalIndicators.calculate_all_indicators(kline)

# 信号检测
detector = SignalDetector(kline)
detector.scan_all_signals()
stage = detector.determine_stage()

# 量价分析
vp = VolumePriceAnalyzer(kline)
vp_report = vp.generate_volume_price_report()

# 关键价位
highs = [k['high'] for k in kline[-20:]]
lows = [k['low'] for k in kline[-20:]]
all_highs = [k['high'] for k in kline]
all_lows = [k['low'] for k in kline]

# 综合评分
score = tech['summary']['score']
if 'Markup' in stage: score += 10
if 'Accumulation' in stage: score += 5
if 'Distribution' in stage: score -= 15
if 'Markdown' in stage: score -= 20
if vp_report.get('overall', {}).get('judgment') == '看涨': score += 10
elif vp_report.get('overall', {}).get('judgment') == '看跌': score -= 10
score = min(100, max(0, score))

result = {
    'name': name,
    'code': code,
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'price': price['price'],
    'change_pct': price['change_pct'],
    'open': price.get('open', 0),
    'high': price.get('high', max(highs)),
    'low': price.get('low', min(lows)),
    'volume': price.get('volume', 0),
    'stage': stage,
    'tech_score': tech['summary']['score'],
    'vp_judgment': vp_report.get('overall', {}).get('judgment', 'N/A'),
    'signals': detector.signals,
    'score': score,
    'r1': max(highs),
    'r2': max(all_highs),
    's1': min(lows),
    's2': min(all_lows[-30:]),
    'ma5': tech['ma']['ma5'],
    'ma10': tech['ma']['ma10'],
    'ma20': tech['ma']['ma20'],
    'rsi': tech['rsi'].get('current', 50),
    'macd': tech['macd'].get('macd', 0),
    'kline': kline[-30:]
}

fn = f"xw_full_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(fn, 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

# 输出摘要到文件
lines = [
    f"=== {name} ({code}) 深度分析 ===",
    f"时间：{result['timestamp']}",
    f"价格：{result['price']} 元 ({result['change_pct']:+.2f}%)",
    f"阶段：{stage}",
    f"评分：{score}/100",
    f"RSI: {result['rsi']:.2f}",
    f"信号数：{len(detector.signals)}",
    f"量价：{result['vp_judgment']}",
    f"\n关键位:",
    f"阻力 1: {result['r1']:.2f} 元 (20 日最高)",
    f"阻力 2: {result['r2']:.2f} 元 (历史最高)",
    f"支撑 1: {result['s1']:.2f} 元 (20 日最低)",
    f"支撑 2: {result['s2']:.2f} 元 (30 日最低)",
    f"\n详细数据：{fn}"
]
with open('xw_analysis_output.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))
