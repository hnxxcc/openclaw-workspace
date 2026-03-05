#!/usr/bin/env python3
import json, sys
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

# 自定义监控列表 - 4 只股票
watchlist = [
    {'code': '600498', 'name': '烽火通信'},
    {'code': '300136', 'name': '信维通信'},
    {'code': '000988', 'name': '华工科技'},
    {'code': '300442', 'name': '润泽科技'}
]

def analyze(code, name):
    ds = HighSpeedDataSource()
    kline = ds.get_sina_kline_fast(code, 20)
    price = ds.get_tencent_price_fast(code)
    
    if not kline or not price:
        return None
    
    tech = TechnicalIndicators.calculate_all_indicators(kline)
    detector = SignalDetector(kline)
    detector.scan_all_signals()
    stage = detector.determine_stage()
    vp = VolumePriceAnalyzer(kline)
    overall = vp.generate_volume_price_report().get('overall', {})
    
    current = price['price']
    r1 = max(k['high'] for k in kline[-10:])
    s1 = min(k['low'] for k in kline[-10:])
    
    score = tech['summary']['score']
    if 'Markup' in stage: score += 10
    if overall.get('judgment') == '看涨': score += 10
    elif overall.get('judgment') == '看跌': score -= 10
    score = min(100, max(0, score))
    
    action = '买入/持有' if score >= 70 else '观望' if score >= 50 else '卖出/观望'
    position = '70-100%' if score >= 70 else '30-50%' if score >= 50 else '0-20%'
    
    return {
        'name': name, 'code': code, 'price': current, 'change': price['change_pct'],
        'stage': stage, 'tech': tech['summary']['score'], 'vp': overall.get('judgment', 'N/A'),
        'score': score, 'action': action, 'position': position,
        'r1': r1, 's1': s1, 'signals': len(detector.signals)
    }

# 生成报告
report = {'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'stocks': []}
for s in watchlist:
    r = analyze(s['code'], s['name'])
    if r: report['stocks'].append(r)

# 保存 JSON
fn = f"general_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(fn, 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

# 保存文本报告
txt_fn = f"general_report.txt"
with open(txt_fn, 'w', encoding='utf-8') as f:
    f.write("=" * 70 + "\n")
    f.write("将军 v3.2 实时监控报告 (定制版)\n")
    f.write("=" * 70 + "\n")
    f.write(f"报告时间：{report['timestamp']}\n")
    f.write(f"监控标的：{len(watchlist)}只\n")
    f.write("=" * 70 + "\n\n")
    
    for s in report['stocks']:
        f.write(f"[{s['code']}] {s['name']}\n")
        f.write("-" * 70 + "\n")
        f.write(f"  当前价：{s['price']:.2f}元 ({s['change']:+.2f}%)\n")
        f.write(f"  威科夫阶段：{s['stage']}\n")
        f.write(f"  技术评分：{s['tech']}/100\n")
        f.write(f"  量价关系：{s['vp']}\n")
        f.write(f"  综合评分：{s['score']}/100\n")
        f.write(f"  操作建议：{s['action']}\n")
        f.write(f"  仓位建议：{s['position']}\n")
        f.write(f"  阻力位：{s['r1']:.2f}元\n")
        f.write(f"  支撑位：{s['s1']:.2f}元\n")
        f.write(f"  信号数量：{s['signals']}个\n\n")
    
    f.write("=" * 70 + "\n")
    f.write(f"JSON 报告：{fn}\n")
    f.write("=" * 70 + "\n")

# 输出完成标记
with open('general_status.txt', 'w', encoding='utf-8') as f:
    f.write(f"OK|{fn}|{txt_fn}\n")
    for s in report['stocks']:
        f.write(f"{s['code']}|{s['name']}|{s['price']:.2f}|{s['change']:+.2f}|{s['score']}/100|{s['action']}\n")
