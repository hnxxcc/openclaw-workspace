import json,time
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

t0=time.time()
ds=HighSpeedDataSource()

stocks=[{'code':'600498','name':'烽火通信'},{'code':'300136','name':'信维通信'}]
results=[]

for s in stocks:
    k=ds.get_sina_kline_fast(s['code'],60)
    p=ds.get_tencent_price_fast(s['code'])
    if not k or not p:continue
    tech=TechnicalIndicators.calculate_all_indicators(k)
    d=SignalDetector(k);d.scan_all_signals()
    stage=d.determine_stage()
    vp=VolumePriceAnalyzer(k).generate_volume_price_report()['overall'].get('judgment','N/A')
    r1=max(x['high'] for x in k[-20:])
    s1=min(x['low'] for x in k[-20:])
    score=tech['summary']['score']
    if 'Markup' in stage:score+=10
    if vp=='看涨':score+=10
    elif vp=='看跌':score-=10
    score=min(100,max(0,score))
    action='买入/持有' if score>=70 else '观望' if score>=50 else '卖出/观望'
    results.append({'name':s['name'],'price':p['price'],'change':p['change_pct'],'stage':stage.split()[0],'vp':vp,'score':score,'action':action,'signals':len(d.signals),'r1':r1,'s1':s1})

t1=time.time()

md=["# 完整模式分析报告\n",f"**时间**: {datetime.now().strftime('%H:%M:%S')}  **耗时**: {(t1-t0)*1000:.0f}ms\n\n"]
md.append("| 股票 | 价格 | 涨跌 | 阶段 | 量价 | 评分 | 建议 | 信号 | 阻力 | 支撑 |\n")
md.append("|------|------|------|------|------|------|------|------|------|------|\n")
for r in results:
    md.append(f"| {r['name']} | {r['price']:.2f} | {r['change']:+.2f}% | {r['stage']} | {r['vp']} | {r['score']} | {r['action']} | {r['signals']} | {r['r1']:.2f} | {r['s1']:.2f} |\n")

with open('full_analysis.md','w',encoding='utf-8') as f:f.write(''.join(md))
with open('out.txt','w',encoding='utf-8') as f:
    for r in results:f.write(f"{r['name']}:{r['price']:.2f}({r['change']:+.2f}%)|{r['stage']}|{r['vp']}|{r['score']}|{r['action']}\n")
    f.write(f"\n耗时:{(t1-t0)*1000:.0f}ms\n")
