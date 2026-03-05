from high_speed_data_source import HighSpeedDataSource
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

ds = HighSpeedDataSource()

# 烽火通信 600498
k1 = ds.get_sina_kline_fast('600498', 20)
p1 = ds.get_tencent_price_fast('600498')
d1 = SignalDetector(k1)
d1.scan_all_signals()
vp1 = VolumePriceAnalyzer(k1).generate_volume_price_report().get('overall', {})

# 信维通信 300136
k2 = ds.get_sina_kline_fast('300136', 20)
p2 = ds.get_tencent_price_fast('300136')
d2 = SignalDetector(k2)
d2.scan_all_signals()
vp2 = VolumePriceAnalyzer(k2).generate_volume_price_report().get('overall', {})

with open('fast_dual_out.txt', 'w', encoding='utf-8') as f:
    f.write(f"烽火通信：{p1['price']:.2f}元 ({p1['change_pct']:+.2f}%) | {d1.determine_stage()} | {vp1.get('judgment', 'N/A')} | {len(d1.signals)}信号\n")
    f.write(f"信维通信：{p2['price']:.2f}元 ({p2['change_pct']:+.2f}%) | {d2.determine_stage()} | {vp2.get('judgment', 'N/A')} | {len(d2.signals)}信号\n")
