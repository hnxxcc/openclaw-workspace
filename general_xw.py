from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

ds = HighSpeedDataSource()
kline = ds.get_sina_kline_fast('300136', 60)
price = ds.get_tencent_price_fast('300136')

tech = TechnicalIndicators.calculate_all_indicators(kline)
detector = SignalDetector(kline)
detector.scan_all_signals()
stage = detector.determine_stage()
vp = VolumePriceAnalyzer(kline)
vp_report = vp.generate_volume_price_report()

current = price['price']
r1 = max(k['high'] for k in kline[-20:])
s1 = min(k['low'] for k in kline[-20:])

score = tech['summary']['score']
if 'Markup' in stage: score += 10
if vp_report['overall'].get('judgment') == '看涨': score += 10
elif vp_report['overall'].get('judgment') == '看跌': score -= 10
score = min(100, max(0, score))

action = '买入/持有' if score >= 70 else '观望' if score >= 50 else '卖出/观望'
position = '70-100%' if score >= 70 else '30-50%' if score >= 50 else '0-20%'

with open('general_xw.txt', 'w', encoding='utf-8') as f:
    f.write(f"=== 将军 v3.2 分析 - 信维通信 ===\n\n")
    f.write(f"【实时数据】\n")
    f.write(f"现价:{current:.2f}元 ({price['change_pct']:+.2f}%)\n\n")
    
    f.write(f"【将军评分】\n")
    f.write(f"技术分:{tech['summary']['score']}/100\n")
    f.write(f"综合分:{score}/100\n\n")
    
    f.write(f"【威科夫阶段】\n")
    f.write(f"{stage}\n")
    f.write(f"信号数:{len(detector.signals)}个\n\n")
    
    f.write(f"【量价关系】\n")
    f.write(f"{vp_report['overall'].get('judgment', 'N/A')}\n\n")
    
    f.write(f"【关键位置】\n")
    f.write(f"阻力:{r1:.2f}元\n")
    f.write(f"支撑:{s1:.2f}元\n\n")
    
    f.write(f"【将军策略】\n")
    f.write(f"建议:{action}\n")
    f.write(f"仓位:{position}\n")
    
    # 最近信号
    f.write(f"\n【最近信号】\n")
    for sig in detector.signals[-5:]:
        f.write(f"- {sig.get('type')}:{sig.get('name')}:{sig.get('date')}:{sig.get('price','')}\n")
