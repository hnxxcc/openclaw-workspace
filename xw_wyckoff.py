from high_speed_data_source import HighSpeedDataSource
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer
from technical_indicators import TechnicalIndicators

ds = HighSpeedDataSource()
kline = ds.get_sina_kline_fast('300136', 60)
price = ds.get_tencent_price_fast('300136')

detector = SignalDetector(kline)
detector.scan_all_signals()
stage = detector.determine_stage()
vp = VolumePriceAnalyzer(kline).generate_volume_price_report()

# 计算关键位置
r1 = max(k['high'] for k in kline[-20:])
s1 = min(k['low'] for k in kline[-20:])
r2 = max(k['high'] for k in kline[-60:])
s2 = min(k['low'] for k in kline[-60:])

with open('xw_wyckoff.txt', 'w', encoding='utf-8') as f:
    f.write(f"=== 信维通信 (300136) 威科夫分析 ===\n\n")
    f.write(f"【实时数据】\n")
    f.write(f"现价：{price['price']:.2f}元 ({price['change_pct']:+.2f}%)\n\n")
    
    f.write(f"【威科夫阶段】\n")
    f.write(f"{stage}\n\n")
    
    f.write(f"【信号序列】共{len(detector.signals)}个\n")
    for sig in detector.signals[-10:]:
        f.write(f"- {sig.get('type')}: {sig.get('name')} ({sig.get('date')}) {sig.get('price', '')}元\n")
    f.write("\n")
    
    f.write(f"【关键位置】\n")
    f.write(f"阻力 1: {r1:.2f}元\n")
    f.write(f"支撑 1: {s1:.2f}元\n")
    f.write(f"阻力 2: {r2:.2f}元\n")
    f.write(f"支撑 2: {s2:.2f}元\n\n")
    
    f.write(f"【量价关系】\n")
    f.write(f"{vp.get('overall', {}).get('judgment', 'N/A')}\n\n")
    
    f.write(f"【交易策略】\n")
    score = 30
    if 'Markup' in stage: score += 10
    if vp['overall'].get('judgment') == '看涨': score += 10
    elif vp['overall'].get('judgment') == '看跌': score -= 10
    f.write(f"综合评分：{score}/100\n")
    f.write(f"建议：{'买入/持有' if score >= 70 else '观望' if score >= 50 else '卖出/观望'}\n")
    f.write(f"仓位：{'70-100%' if score >= 70 else '30-50%' if score >= 50 else '0-20%'}\n")
