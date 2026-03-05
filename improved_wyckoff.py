from high_speed_data_source import HighSpeedDataSource
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

def improved_stage(kline, signals, vp_judgment, current_price):
    """
    改进的威科夫阶段判断
    原逻辑 + 派发期识别
    """
    d=SignalDetector(kline)
    d.scan_all_signals()
    original_stage=d.determine_stage()
    
    # 统计信号
    sos=[s for s in signals if s.get('type')=='SOS']
    lps=[s for s in signals if s.get('type')=='LPS']
    ut=[s for s in signals if s.get('type')=='UT']
    
    # 计算关键位置
    r20=max(x['high'] for x in kline[-20:])
    s20=min(x['low'] for x in kline[-20:])
    
    # 派发期判定条件
    distribution_score=0
    if current_price<s20:distribution_score+=2  # 跌破支撑
    if len(ut)>0:distribution_score+=1  # 有 UT 信号
    if vp_judgment=='看跌':distribution_score+=2  # 量价看跌
    if len(lps)>3:distribution_score+=1  # 多个 LPS 后下跌
    
    # 吸筹期判定
    accumulation_score=0
    if current_price<r20*0.7:accumulation_score+=2  # 超跌
    if len(sos)>3:accumulation_score+=1  # 多个 SOS
    
    # 判断阶段
    if distribution_score>=5:
        return 'Distribution (派发期)',distribution_score
    elif 'Markup' in original_stage and distribution_score>=3:
        return 'Markup→Distribution (拉升转派发)',distribution_score
    elif accumulation_score>=3:
        return 'Accumulation (吸筹期)',accumulation_score
    elif 'Markup' in original_stage:
        return 'Markup (拉升期)',distribution_score
    elif 'Consolidation' in original_stage:
        return 'Consolidation (整理期)',distribution_score
    else:
        return original_stage,distribution_score

ds=HighSpeedDataSource()
k=ds.get_sina_kline_fast('300136',60)
p=ds.get_tencent_price_fast('300136')
d=SignalDetector(k);d.scan_all_signals()
vp=VolumePriceAnalyzer(k).generate_volume_price_report()['overall'].get('judgment','N/A')

new_stage,score=improved_stage(k,d.signals,vp,p['price'])

with open('improved_stage.txt','w',encoding='utf-8') as f:
    f.write(f"=== 改进版威科夫阶段判断 ===\n\n")
    f.write(f"现价:{p['price']:.2f}({p['change_pct']:+.2f}%)\n\n")
    f.write(f"原模型:{d.determine_stage()}\n")
    f.write(f"改进模型:{new_stage}\n")
    f.write(f"派发评分:{score}/6\n\n")
    
    f.write(f"判定依据:\n")
    f.write(f"- 跌破支撑:{'是 (+2)' if p['price']<min(x['low'] for x in k[-20:]) else '否'}\n")
    f.write(f"- 有 UT 信号:{'是 (+1)' if len([s for s in d.signals if s.get('type')=='UT'])>0 else '否'}\n")
    f.write(f"- 量价看跌:{'是 (+2)' if vp=='看跌' else '否'}\n")
    f.write(f"- 多 LPS 后跌:{'是 (+1)' if len([s for s in d.signals if s.get('type')=='LPS'])>3 else '否'}\n")
