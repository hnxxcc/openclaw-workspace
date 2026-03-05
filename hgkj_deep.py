import time
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

t0=time.time()
ds=HighSpeedDataSource()
k=ds.get_sina_kline_fast('000988',60)
p=ds.get_tencent_price_fast('000988')
d=SignalDetector(k);d.scan_all_signals()
tech=TechnicalIndicators.calculate_all_indicators(k)
vp=VolumePriceAnalyzer(k).generate_volume_price_report()
vp_j=vp['overall'].get('judgment','N/A')

r20=max(x['high'] for x in k[-20:])
s20=min(x['low'] for x in k[-20:])
r60=max(x['high'] for x in k[-60:])
s60=min(x['low'] for x in k[-60:])

score=tech['summary']['score']
stage=d.determine_stage()
if 'Markup' in stage:score+=10
if vp_j=='看涨':score+=10
elif vp_j=='看跌':score-=10
score=min(100,max(0,score))

action='买入/持有' if score>=70 else '观望' if score>=50 else '卖出/观望'
position='70-100%' if score>=70 else '30-50%' if score>=50 else '0-20%'

t1=time.time()

md=[]
md.append("# 📊 华工科技 (000988) 深度分析\n\n")
md.append("**分析时间**: "+datetime.now().strftime('%H:%M:%S')+"  **耗时**: "+str(int((t1-t0)*1000))+"ms\n\n---\n\n")

md.append("## 🔄 实时数据\n\n| 项目 | 数值 |\n|------|------|\n")
md.append("| 现价 | "+str(round(p['price'],2))+"元 |\n")
md.append("| 涨跌 | "+str(round(p['change_pct'],2))+"% |\n")
md.append("| 20 日范围 | "+str(round(s20,2))+"-"+str(round(r20,2))+"元 |\n")
md.append("| 60 日范围 | "+str(round(s60,2))+"-"+str(round(r60,2))+"元 |\n\n")

md.append("## 📊 将军评分\n\n| 指标 | 数值 |\n|------|------|\n")
md.append("| 技术分 | "+str(tech['summary']['score'])+"/100 |\n")
md.append("| 阶段 | "+stage.split()[0]+" |\n")
md.append("| 量价 | "+vp_j+" |\n")
md.append("| **综合分** | **"+str(score)+"/100** |\n\n")

md.append("## 🔄 威科夫阶段\n\n")
md.append("**阶段**: "+stage+"\n\n")
sos=len([s for s in d.signals if s.get('type')=='SOS'])
lps=len([s for s in d.signals if s.get('type')=='LPS'])
ut=len([s for s in d.signals if s.get('type')=='UT'])
md.append("**信号统计**: SOS:"+str(sos)+" | LPS:"+str(lps)+" | UT:"+str(ut)+"\n\n")
md.append("**最近信号**:\n")
for sig in d.signals[-5:]:
    md.append("- "+str(sig.get('type',''))+": "+str(sig.get('name',''))+" ("+str(sig.get('date',''))+") "+str(sig.get('price',''))+"元\n")
md.append("\n")

md.append("## 📍 关键位置\n\n| 类型 | 价格 | 状态 |\n|------|------|------|\n")
md.append("| 阻力 1(20 日) | "+str(round(r20,2))+"元 | "+("⚠️ 已突破" if p['price']>r20 else "🔴 接近")+" |\n")
md.append("| 支撑 1(20 日) | "+str(round(s20,2))+"元 | 🟢 在上方 |\n")
md.append("| 阻力 2(60 日) | "+str(round(r60,2))+"元 | 🔴 在上方 |\n")
md.append("| 支撑 2(60 日) | "+str(round(s60,2))+"元 | 🟢 在上方 |\n\n")

md.append("## 📈 量价关系\n\n**判断**: "+vp_j+"\n\n")

md.append("## 💼 操作建议\n\n| 项目 | 建议 |\n|------|------|\n")
md.append("| 操作 | "+action+" |\n")
md.append("| 仓位 | "+position+" |\n")
md.append("| 风险 | "+("高⚠️" if score<50 else "中🟡" if score<70 else "低🟢")+" |\n\n")

md.append("### 交易计划\n\n")
md.append("- 📍 **入场**: "+str(round(r20,2))+"元突破确认或"+str(round(s20,2))+"元企稳\n")
md.append("- 🛑 **止损**: "+str(round(s20*0.95,2))+"元\n")
md.append("- 🎯 **目标**: "+str(round(r20*1.05,2))+"元/"+str(round(r20*1.1,2))+"元\n")

md.append("\n---\n*耗时:"+str(int((t1-t0)*1000))+"ms*\n")

with open('hgkj_deep.md','w',encoding='utf-8') as f:f.write(''.join(md))
with open('out.txt','w',encoding='utf-8') as f:
    f.write("华工科技深度分析\n")
    f.write("现价:"+str(round(p['price'],2))+"元 ("+str(round(p['change_pct'],2))+"%)\n")
    f.write("阶段:"+stage.split()[0]+"\n")
    f.write("量价:"+vp_j+"\n")
    f.write("评分:"+str(score)+"/100\n")
    f.write("建议:"+action+"\n")
    f.write("耗时:"+str(int((t1-t0)*1000))+"ms\n")
