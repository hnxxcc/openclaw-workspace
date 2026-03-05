from high_speed_data_source import HighSpeedDataSource
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer
ds=HighSpeedDataSource()
k=ds.get_sina_kline_fast('300136',20)
p=ds.get_tencent_price_fast('300136')
d=SignalDetector(k)
d.scan_all_signals()
v=VolumePriceAnalyzer(k).generate_volume_price_report()['overall'].get('judgment','N/A')
with open('out.txt','w') as f:f.write(f"信维通信:{p['price']:.2f}({p['change_pct']:+.2f}%)|{d.determine_stage().split()[0]}|{v}|{len(d.signals)}信号\n")
