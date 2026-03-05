from high_speed_data_source import HighSpeedDataSource
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

ds=HighSpeedDataSource()
k=ds.get_sina_kline_fast('300136',60)
p=ds.get_tencent_price_fast('300136')

d=SignalDetector(k)
d.scan_all_signals()
stage=d.determine_stage()
vp=VolumePriceAnalyzer(k).generate_volume_price_report()['overall'].get('judgment','N/A')

# 检查信号类型
sos=[s for s in d.signals if s.get('type')=='SOS']
lps=[s for s in d.signals if s.get('type')=='LPS']
ut=[s for s in d.signals if s.get('type')=='UT']
sc=[s for s in d.signals if s.get('type')=='SC']

# 判断是否可能为派发期
current=p['price']
recent_high=max(x['high'] for x in k[-20:])
recent_low=min(x['low'] for x in k[-20:])
breakdown=current<recent_low  # 跌破近期低点

with open('stage_check.txt','w',encoding='utf-8') as f:
    f.write(f"=== 信维通信阶段核查 ===\n\n")
    f.write(f"现价:{p['price']:.2f}({p['change_pct']:+.2f}%)\n")
    f.write(f"模型判断:{stage}\n\n")
    f.write(f"信号统计:\n")
    f.write(f"- SOS:{len(sos)}个\n")
    f.write(f"- LPS:{len(lps)}个\n")
    f.write(f"- UT:{len(ut)}个\n")
    f.write(f"- SC:{len(sc)}个\n\n")
    f.write(f"20 日范围:{recent_low:.2f}-{recent_high:.2f}\n")
    f.write(f"是否跌破:{'是⚠️' if breakdown else '否'}\n\n")
    
    f.write(f"派发期特征检查:\n")
    f.write(f"1. 高位下跌:{'是' if p['change_pct']<-5 else '否'}\n")
    f.write(f"2. 跌破支撑:{'是' if breakdown else '否'}\n")
    f.write(f"3. 量价看跌:{'是' if vp=='看跌' else '否'}\n")
    f.write(f"4. 有 UT 信号:{'是' if len(ut)>0 else '否'}\n\n")
    
    if breakdown and vp=='看跌' and p['change_pct']<-5:
        f.write(f"⚠️ 派发期可能性：高\n")
        f.write(f"理由：跌破支撑 + 量价看跌 + 大跌\n")
    else:
        f.write(f"派发期可能性：低\n")
        f.write(f"仍处拉升期回调阶段\n")
