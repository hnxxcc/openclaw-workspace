#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
华工科技深度分析
"""

import json
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

code = '000988'
name = '华工科技'

ds = HighSpeedDataSource()
kline = ds.get_sina_kline_fast(code, 60)
price = ds.get_tencent_price_fast(code)

if not kline or not price:
    print("数据获取失败")
    exit()

tech = TechnicalIndicators.calculate_all_indicators(kline)
detector = SignalDetector(kline)
detector.scan_all_signals()
stage = detector.determine_stage()
vp = VolumePriceAnalyzer(kline)
vp_report = vp.generate_volume_price_report()

current = price['price']
change_pct = price['change_pct']
r1 = max(k['high'] for k in kline[-20:])
s1 = min(k['low'] for k in kline[-20:])

score = tech['summary']['score']
if 'Markup' in stage: score += 10
if vp_report['overall'].get('judgment') == '看涨': score += 10
elif vp_report['overall'].get('judgment') == '看跌': score -= 10
score = min(100, max(0, score))

action = '买入/持有' if score >= 70 else '观望' if score >= 50 else '卖出/观望'
position = '70-100%' if score >= 70 else '30-50%' if score >= 50 else '0-20%'
risk = '低' if score >= 70 else '中' if score >= 50 else '高'

# 生成 Markdown 报告
md = []
md.append(f"# 华工科技 (000988) 深度分析报告\n")
md.append(f"**分析时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
md.append("---\n")

md.append("## 📊 实时数据\n")
md.append(f"- **当前价**: {current:.2f}元")
md.append(f"- **涨跌幅**: {change_pct:+.2f}%")
md.append(f"- **20 日最高**: {r1:.2f}元")
md.append(f"- **20 日最低**: {s1:.2f}元\n")

md.append("## 🔄 威科夫深度分析\n")
md.append(f"**阶段判断**: {stage}\n")
md.append(f"**信号数量**: {len(detector.signals)}个\n")

if detector.signals:
    md.append("**最近信号序列**:")
    for sig in detector.signals[-5:]:
        sig_type = sig.get('type', 'N/A')
        sig_name = sig.get('name', 'N/A')
        sig_date = sig.get('date', 'N/A')
        sig_price = sig.get('price', 'N/A')
        md.append(f"- {sig_type}: {sig_name} ({sig_date}) - {sig_price}元")
    md.append("")

md.append("## 📍 关键位置\n")
md.append("| 类型 | 价格 |")
md.append("|------|------|")
md.append(f"| 强阻力 | {r1:.2f}元 |")
md.append(f"| 强支撑 | {s1:.2f}元 |")
md.append(f"| 当前价 | {current:.2f}元 |\n")

md.append("## 📊 技术指标\n")
summary = tech['summary']
md.append(f"- **趋势评分**: {summary.get('trend_score', 'N/A')}")
md.append(f"- **动量评分**: {summary.get('momentum_score', 'N/A')}")
md.append(f"- **总体评分**: {summary.get('score', 'N/A')}/100\n")

md.append("## 📈 量价关系\n")
md.append(f"**判断**: {vp_report['overall'].get('judgment', 'N/A')}\n")
if 'recent' in vp_report:
    recent = vp_report['recent']
    md.append(f"- 价格趋势：{recent.get('price_trend', 'N/A')}")
    md.append(f"- 成交量趋势：{recent.get('volume_trend', 'N/A')}")
md.append("")

md.append("## 💼 交易策略\n")
md.append(f"- **操作建议**: {action}")
md.append(f"- **仓位建议**: {position}")
md.append(f"- **风险等级**: {risk}")
md.append(f"- **综合评分**: {score}/100\n")

md.append("---\n")
md.append("## 📝 总结\n")
if score >= 70:
    md.append("🟢 **强势股**，建议积极关注，可适度参与")
elif score >= 50:
    md.append("🟡 **中性股**，建议观望，等待明确信号")
else:
    md.append("🔴 **弱势股**，建议谨慎，回避为主")

md.append(f"\n**威科夫阶段**: {stage}")
md.append(f"\n**关键点**: ")
if 'Markup' in stage:
    md.append("- 处于拉升期，关注量价配合")
elif 'Consolidation' in stage:
    md.append("- 处于整理期，等待突破方向")
elif 'Distribution' in stage:
    md.append("- 处于派发期，注意风险")
elif 'Accumulation' in stage:
    md.append("- 处于吸筹期，可关注布局机会")

# 保存
md_fn = f"hgkj_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
with open(md_fn, 'w', encoding='utf-8') as f:
    f.write('\n'.join(md))

json_fn = f"hgkj_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(json_fn, 'w', encoding='utf-8') as f:
    json.dump({
        'code': code, 'name': name, 'price': current, 'change_pct': change_pct,
        'stage': stage, 'score': score, 'action': action, 'signals': detector.signals[-5:]
    }, f, ensure_ascii=False, indent=2)

with open('hgkj_summary.txt', 'w', encoding='utf-8') as f:
    f.write(f"华工科技深度分析 ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})\n\n")
    f.write(f"现价：{current:.2f}元 ({change_pct:+.2f}%)\n")
    f.write(f"评分：{score}/100\n")
    f.write(f"阶段：{stage}\n")
    f.write(f"建议：{action}\n")

print(f"完成！报告：{md_fn}")
