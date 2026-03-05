from high_speed_data_source import HighSpeedDataSource
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

ds = HighSpeedDataSource()
kline = ds.get_sina_kline_fast('300136', 60)
price = ds.get_tencent_price_fast('300136')

detector = SignalDetector(kline)
detector.scan_all_signals()
stage = detector.determine_stage()
vp = VolumePriceAnalyzer(kline).generate_volume_price_report()

r1 = max(k['high'] for k in kline[-20:])
s1 = min(k['low'] for k in kline[-20:])

score = 30
if 'Markup' in stage: score += 10
if vp['overall'].get('judgment') == '看涨': score += 10
elif vp['overall'].get('judgment') == '看跌': score -= 10

with open('xw_quick.txt', 'w', encoding='utf-8') as f:
    f.write(f"现价:{price['price']:.2f}|{price['change_pct']:+.2f}%\n")
    f.write(f"阶段:{stage}\n")
    f.write(f"量价:{vp['overall'].get('judgment', 'N/A')}\n")
    f.write(f"信号:{len(detector.signals)}个\n")
    f.write(f"支撑:{s1:.2f}|阻力:{r1:.2f}\n")
    f.write(f"评分:{score}/100\n")
    f.write(f"建议:{'买入' if score>=70 else '观望' if score>=50 else '卖出'}\n")
    # 最近 5 个信号
    for sig in detector.signals[-5:]:
        f.write(f"SIG:{sig.get('type')}|{sig.get('name')}|{sig.get('date')}|{sig.get('price','')}\n")
