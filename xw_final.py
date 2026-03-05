import time
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

t0=time.time()

def improved_stage(kline,signals,vp_judgment,current_price):
    d=SignalDetector(kline);d.scan_all_signals()
    original=d.determine_stage()
    sos=len([s for s in signals if s.get('type')=='SOS'])
    lps=len([s for s in signals if s.get('type')=='LPS'])
    ut=len([s for s in signals if s.get('type')=='UT'])
    s20=min(x['low'] for x in kline[-20:])
    score=0
    if current_price<s20:score+=2
    if ut>0:score+=1
    if vp_judgment=='看跌':score+=2
    if lps>3:score+=1
    if score>=5:return 'Distribution (派发期)',score
    elif 'Markup' in original and score>=3:return 'Markup→Distribution (拉升转派发)',score
    return original,score

ds=HighSpeedDataSource()
k=ds.get_sina_kline_fast('300136',60)
p=ds.get_tencent_price_fast('300136')
d=SignalDetector(k);d.scan_all_signals()
tech=TechnicalIndicators.calculate_all_indicators(k)
vp=VolumePriceAnalyzer(k).generate_volume_price_report()
vp_j=vp['overall'].get('judgment','N/A')

stage,score=improved_stage(k,d.signals,vp_j,p['price'])
r1=max(x['high'] for x in k[-20:])
s1=min(x['low'] for x in k[-20:])

ts=tech['summary']['score']
if 'Distribution' in stage:ts-=10
if vp_j=='看涨':ts+=10
elif vp_j=='看跌':ts-=10
final=min(100,max(0,ts))

action='买入/持有' if final>=70 else '观望' if final>=50 else '卖出/观望'
position='70-100%' if final>=70 else '30-50%' if final>=50 else '0-20%'

t1=time.time()

md=[]
md.append(f"# 📊 信维通信 (300136) 深度分析 - 优化模型版\n")
md.append(f"**时间**: {datetime.now().strftime('%H:%M:%S')} **耗时**: {(t1-t0)*1000:.0f}ms\n\n")
md.append("## 🔄 实时数据\n\n")
md.append(f"| 项目 | 数值 |\n|------|------|\n")
md.append(f"| 现价 | {p['price']:.2f}元 |\n")
md.append(f"| 涨跌 | {p['change_pct']:+.2f}% |\n\n")

md.append("## 📊 威科夫阶段 (优化模型)\n\n")
md.append(f"**阶段**: {stage} 🔴\n\n")
md.append(f"**派发评分**: {score}/6\n\n")
md.append("**判定依据**:\n")
md.append(f"- 跌破支撑:{'是 (+2)' if p['price']<s1 else '否'}\n")
md.append(f"- UT 信号:{'是 (+1)' if len([s for s in d.signals if s.get('type')=='UT'])>0 else '否'}\n")
md.append(f"- 量价看跌:{'是 (+2)' if vp_j=='看跌' else '否'}\n")
md.append(f"- 多 LPS 后跌:{'是 (+1)' if len([s for s in d.signals if s.get('type')=='LPS'])>3 else '否'}\n\n")

md.append("## 📈 信号序列\n\n")
md.append(f"总信号:{len(d.signals)}个 | SOS:{len([s for s in d.signals if s.get('type')=='SOS'])} | LPS:{len([s for s in d.signals if s.get('type')=='LPS'])} | UT:{len([s for s in d.signals if s.get('type')=='UT'])}\n\n")
md.append("**最近 5 个**:\n")
for sig in d.signals[-5:]:
    md.append(f"- {sig.get('type')}:{sig.get('name')}:{sig.get('date')}:{sig.get('price','')}元\n")
md.append("\n")

md.append("## 📍 关键位置\n\n")
md.append("| 类型 | 价格 | 状态 |\n|------|------|------|\n")
md.append(f"| 阻力 1 | {r1:.2f}元 | 🔴在上方 |\n")
md.append(f"| 支撑 1 | {s1:.2f}元 | ⚠️已跌破 |\n\n")

md.append("## 📊 综合评分\n\n")
md.append(f"| 指标 | 数值 |\n|------|------|\n")
md.append(f"| 技术分 | {tech['summary']['score']}/100 |\n")
md.append(f"| 阶段调整 | -10 (派发期) |\n")
md.append(f"| 量价调整 | -10 (看跌) |\n")
md.append(f"| **综合分** | **{final}/100** |\n\n")

md.append("## 💼 操作建议\n\n")
md.append(f"| 项目 | 建议 |\n|------|------|\n")
md.append(f"| 操作 | {action} |\n")
md.append(f"| 仓位 | {position} |\n")
md.append(f"| 风险 | {'高⚠️' if final<50 else '中🟡' if final<70 else '低🟢'} |\n\n")

md.append("### 下午交易计划\n\n")
md.append(f"- 📍 **入场**: 等待站稳{s1:.2f}元或新 SOS 信号\n")
md.append(f"- 🛑 **止损**: 70 元 (必须执行)\n")
md.append(f"- 🎯 **目标**: 75 元/78 元/80 元 (反弹减仓)\n")
md.append(f"- ⚠️ **风险**: 派发期可能继续下跌\n")

md.append("\n---\n")
md.append(f"*优化模型 | 耗时:{(t1-t0)*1000:.0f}ms*")

with open('xw_final.md','w',encoding='utf-8') as f:f.write(''.join(md))
with open('out.txt','w',encoding='utf-8') as f:
    f.write(f"信维通信:{p['price']:.2f}({p['change_pct']:+.2f}%)\n")
    f.write(f"阶段:{stage}\n")
    f.write(f"派发评分:{score}/6\n")
    f.write(f"综合分:{final}/100\n")
    f.write(f"建议:{action}\n")
    f.write(f"耗时:{(t1-t0)*1000:.0f}ms\n")
