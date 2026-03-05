#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
烽火通信 (600498) 完整分析
使用优化后的全功能系统
"""

import json
import urllib.request
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer
from sector_analyzer import SectorAnalyzer

code = '600498'
name = '烽火通信'

print("=" * 70)
print(f"烽火通信 (600498) 完整分析")
print("=" * 70)
print(f"分析时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 70)

# 1. 高速数据获取
print("\n[1] 数据获取...")
ds = HighSpeedDataSource()
kline = ds.get_sina_kline_fast(code, 60)
price = ds.get_tencent_price_fast(code)

if kline and price:
    print(f"[OK] {name} - {price['price']:.2f}元 ({price['change_pct']:+.2f}%)")
    print(f"[OK] K 线：{len(kline)}条")
else:
    print("[FAIL] 数据获取失败")
    exit(1)

# 2. 技术指标
print("\n[2] 技术指标...")
tech = TechnicalIndicators.calculate_all_indicators(kline)
ma = tech['ma']
print(f"  MA5: {ma['ma5']:.2f}")
print(f"  MA10: {ma['ma10']:.2f}")
print(f"  MA20: {ma['ma20']:.2f}")
print(f"  MACD: {tech['macd']['current']['macd']:.4f}")
print(f"  RSI: {tech['rsi']['current']:.2f} ({tech['rsi']['signal']})")
print(f"  KDJ: K={tech['kdj']['current']['k']:.2f} D={tech['kdj']['current']['d']:.2f}")
print(f"  综合评分：{tech['summary']['score']}/100 ({tech['summary']['recommendation']})")

# 3. 威科夫信号
print("\n[3] 威科夫信号...")
detector = SignalDetector(kline)
detector.scan_all_signals()
stage = detector.determine_stage()
print(f"  阶段：{stage}")
print(f"  信号数：{len(detector.signals)}个")
if detector.signals:
    signal_types = list(set(s['type'] for s in detector.signals))
    print(f"  信号类型：{', '.join(signal_types)}")

# 4. 量价分析
print("\n[4] 量价分析...")
vp = VolumePriceAnalyzer(kline)
vp_report = vp.generate_volume_price_report()
overall = vp_report.get('overall', {})
print(f"  判断：{overall.get('judgment', 'N/A')}")
print(f"  强度：{overall.get('strength', 'N/A')}")
print(f"  看涨信号：{overall.get('bullish_signals', 0)}个")
print(f"  看跌信号：{overall.get('bearish_signals', 0)}个")

# 5. 板块对比
print("\n[5] 板块对比...")
sector = SectorAnalyzer()
sector_analysis = sector.analyze_sector('光通信')
print(f"  板块：光通信")
print(f"  热度：{sector_analysis['heat_score']:.1f}分 ({sector_analysis['heat_level']})")
print(f"  上涨比：{sector_analysis['up_ratio']:.1f}%")
if sector_analysis.get('leader'):
    leader = sector_analysis['leader']
    print(f"  龙头：{leader['name']} ({leader['change_pct']:+.2f}%)")

# 6. 关键位置
print("\n[6] 关键位置...")
current_price = price['price']
recent_high = max(k['high'] for k in kline[-20:])
recent_low = min(k['low'] for k in kline[-20:])
half_year_high = max(k['high'] for k in kline)
half_year_low = min(k['low'] for k in kline)
print(f"  当前价：{current_price:.2f}元")
print(f"  阻力 1: {recent_high:.2f}元")
print(f"  阻力 2: {recent_high*1.05:.2f}元")
print(f"  支撑 1: {recent_low:.2f}元")
print(f"  支撑 2: {recent_low*0.95:.2f}元")
print(f"  半年最高：{half_year_high:.2f}元")
print(f"  半年最低：{half_year_low:.2f}元")
print(f"  半年涨幅：{((current_price - half_year_low) / half_year_low) * 100:+.2f}%")

# 7. 综合评分
print("\n[7] 综合评估...")
print("=" * 70)

score = tech['summary']['score']  # 技术评分

# 威科夫加分
if 'Markup' in stage: score += 10
elif 'Accumulation' in stage: score += 5
elif 'Distribution' in stage: score -= 10

# 量价加分
if overall.get('judgment') == '看涨': score += 10
elif overall.get('judgment') == '看跌': score -= 10

# 板块加分
if sector_analysis['heat_score'] >= 70: score += 5
elif sector_analysis['heat_score'] < 40: score -= 5

final_score = min(100, max(0, score))
rating = '强烈推荐' if final_score >= 80 else '推荐' if final_score >= 60 else '中性' if final_score >= 40 else '谨慎'

print(f"综合评分：{final_score}/100 - {rating}")

# 8. 交易策略
print("\n[8] 交易策略...")
if final_score >= 80:
    action = '强烈买入'
    position = '80-100%'
elif final_score >= 60:
    action = '买入/持有'
    position = '60-80%'
elif final_score >= 40:
    action = '观望'
    position = '30-50%'
else:
    action = '卖出/观望'
    position = '0-20%'

stop_loss = recent_low * 0.95
target = recent_high * 1.10

print(f"  操作：{action}")
print(f"  仓位：{position}")
print(f"  止损：{stop_loss:.2f}元")
print(f"  目标：{target:.2f}元")

# 9. 核心观点
print("\n[9] 核心观点...")
print(f"  1. 威科夫阶段：{stage}")
print(f"  2. 技术评分：{tech['summary']['score']}/100 ({tech['summary']['trend']})")
print(f"  3. 量价关系：{overall.get('judgment', 'N/A')}")
print(f"  4. 板块热度：{sector_analysis['heat_score']:.1f}分 ({sector_analysis['heat_level']})")
print(f"  5. 半年表现：{((current_price - half_year_low) / half_year_low) * 100:+.2f}%")

print("\n" + "=" * 70)
print(f"分析完成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 70)

# 保存结果
result = {
    'stock': {'code': code, 'name': name},
    'price': {
        'current': current_price,
        'change_pct': price['change_pct'],
        'half_year_high': half_year_high,
        'half_year_low': half_year_low
    },
    'technical': tech['summary'],
    'wyckoff': {
        'stage': stage,
        'signals': len(detector.signals)
    },
    'volume_price': overall,
    'sector': {
        'name': '光通信',
        'heat_score': sector_analysis['heat_score'],
        'heat_level': sector_analysis['heat_level']
    },
    'key_levels': {
        'resistance_1': recent_high,
        'resistance_2': recent_high * 1.05,
        'support_1': recent_low,
        'support_2': recent_low * 0.95
    },
    'strategy': {
        'action': action,
        'position': position,
        'stop_loss': stop_loss,
        'target': target
    },
    'score': {'total': final_score, 'rating': rating},
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
}

with open(f'{code}_完整分析.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"\n[OK] 分析结果已保存：{code}_完整分析.json")
