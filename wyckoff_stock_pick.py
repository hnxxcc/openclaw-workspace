import time
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

t0=time.time()

def wyckoff_score(code,name):
    """威科夫选股评分"""
    ds=HighSpeedDataSource()
    k=ds.get_sina_kline_fast(code,60)
    p=ds.get_tencent_price_fast(code)
    if not k or not p:return None
    
    d=SignalDetector(k);d.scan_all_signals()
    vp=VolumePriceAnalyzer(k).generate_volume_price_report()['overall'].get('judgment','N/A')
    
    # 统计信号
    sos=[s for s in d.signals if s.get('type')=='SOS']
    lps=[s for s in d.signals if s.get('type')=='LPS']
    ut=[s for s in d.signals if s.get('type')=='UT']
    
    # 关键位置
    r20=max(x['high'] for x in k[-20:])
    s20=min(x['low'] for x in k[-20:])
    current=p['price']
    
    # 阶段评分
    dist_score=0
    if current<s20:dist_score+=3
    if len(ut)>0:dist_score+=2
    if vp=='看跌':dist_score+=3
    if len(lps)>=3:dist_score+=2
    
    mark_score=0
    if current>s20*1.1:mark_score+=2
    if len(lps)>=2:mark_score+=2
    if len(sos)>=3:mark_score+=2
    if vp=='看涨':mark_score+=2
    if current>r20*0.95:mark_score+=3  # 接近突破
    
    accum_score=0
    if len(sos)>=2:accum_score+=2
    if vp=='看涨':accum_score+=2
    if current<s20*1.2:accum_score+=2  # 低位
    
    # 判断阶段
    if dist_score>=5:stage='Distribution'
    elif mark_score>=6:stage='Markup'
    elif accum_score>=4:stage='Accumulation'
    else:stage='Consolidation'
    
    # 综合评分
    score=50
    if stage=='Distribution':score-=20
    elif stage=='Markup':score+=20
    elif stage=='Accumulation':score+=10
    
    if vp=='看跌':score-=15
    elif vp=='看涨':score+=15
    
    # 信号质量
    if len(sos)>len(ut):score+=10
    if len(lps)>3 and current<s20:score-=15
    
    # 位置加分
    if current>r20*0.98:score+=10  # 接近高点
    if current<s20*1.1:score+=5  # 接近低点 (吸筹)
    
    final_score=min(100,max(0,score))
    
    # 评级
    if final_score>=80:rating='A+'
    elif final_score>=70:rating='A'
    elif final_score>=60:rating='B+'
    elif final_score>=50:rating='B'
    elif final_score>=40:rating='C'
    else:rating='D'
    
    # 建议
    if final_score>=70:action='买入';position='70-100%'
    elif final_score>=60:action='轻仓买入';position='30-50%'
    elif final_score>=50:action='观望';position='0-30%'
    else:action='卖出/回避';position='0%'
    
    return {
        'name':name,'code':code,'price':p['price'],'change':p['change_pct'],
        'stage':stage,'score':final_score,'rating':rating,'action':action,'position':position,
        'vp':vp,'sos':len(sos),'lps':len(lps),'ut':len(ut),'r20':r20,'s20':s20
    }

# 选股池 (科技 + 成长股)
stocks=[
    # 科技
    {'code':'000988','name':'华工科技'},
    {'code':'300136','name':'信维通信'},
    {'code':'003009','name':'中天火箭'},
    {'code':'600118','name':'中国卫星'},
    {'code':'600879','name':'航天电子'},
    # 半导体
    {'code':'002371','name':'北方华创'},
    {'code':'603986','name':'兆易创新'},
    {'code':'300782','name':'卓胜微'},
    # 新能源
    {'code':'300750','name':'宁德时代'},
    {'code':'002594','name':'比亚迪'},
    {'code':'601012','name':'隆基绿能'},
    # 医药
    {'code':'300760','name':'迈瑞医疗'},
    {'code':'600276','name':'恒瑞医药'},
    # 消费
    {'code':'000858','name':'五粮液'},
    {'code':'600519','name':'贵州茅台'},
    # 金融
    {'code':'600030','name':'中信证券'},
    {'code':'601318','name':'中国平安'},
]

results=[]
for s in stocks:
    r=wyckoff_score(s['code'],s['name'])
    if r:results.append(r)

t1=time.time()

# 排序
by_score=sorted(results,key=lambda x:x['score'],reverse=True)
by_rating={'A+':[x for x in results if x['rating']=='A+'],'A':[x for x in results if x['rating']=='A'],'B+':[x for x in results if x['rating']=='B+'],'B':[x for x in results if x['rating']=='B'],'C':[x for x in results if x['rating']=='C'],'D':[x for x in results if x['rating']=='D']}

with open('stock_pick.txt','w',encoding='utf-8') as f:
    f.write("威科夫选股结果\n")
    f.write("选股池:"+str(len(results))+"只\n")
    f.write("耗时:"+str(int((t1-t0)*1000))+"ms\n\n")
    f.write("推荐股票:\n")
    for r in by_score[:5]:
        f.write(r['name']+": "+str(r['score'])+"分 ("+r['rating']+") - "+r['action']+"\n")

with open('wyckoff_stock_pick.md','w',encoding='utf-8') as f:
    f.write("# 🎯 威科夫模型选股报告\n\n")
    f.write("**选股时间**: "+datetime.now().strftime('%H:%M:%S')+"  **选股池**: "+str(len(results))+"只  **耗时**: "+str(int((t1-t0)*1000))+"ms\n\n---\n\n")
    
    f.write("## 📊 选股标准\n\n")
    f.write("1. **威科夫阶段** - 优先选择拉升期/吸筹期\n")
    f.write("2. **综合评分** - 基于阶段 + 量价 + 信号质量\n")
    f.write("3. **量价关系** - 看涨优先\n")
    f.write("4. **信号质量** - SOS>UT，LPS 有效\n")
    f.write("5. **位置判断** - 接近突破或低位吸筹\n\n")
    
    f.write("## 🏆 推荐股票 TOP5\n\n")
    f.write("| 排名 | 代码 | 名称 | 现价 | 涨跌 | 评分 | 评级 | 阶段 | 量价 | 建议 |\n")
    f.write("|------|------|------|------|------|------|------|------|------|------|\n")
    
    for i,r in enumerate(by_score[:5],1):
        emoji="🟢" if r['score']>=70 else "🟡" if r['score']>=50 else "🔴"
        f.write("| "+str(i)+" | "+r['code']+" | "+r['name']+" | "+str(round(r['price'],2))+"元 | "+str(round(r['change'],2))+"% | "+str(r['score'])+" | "+r['rating']+emoji+" | "+r['stage']+" | "+r['vp']+" | "+r['action']+" |\n")
    
    f.write("\n## 📈 完整评级分布\n\n")
    f.write("| 评级 | 数量 | 占比 | 说明 |\n|------|------|------|------|\n")
    for rating in ['A+','A','B+','B','C','D']:
        count=len(by_rating[rating])
        pct=round(count/len(results)*100,1) if results else 0
        desc={'A+':'强烈推荐','A':'推荐','B+':'谨慎推荐','B':'观望','C':'谨慎','D':'回避'}[rating]
        f.write("| "+rating+" | "+str(count)+"只 | "+str(pct)+"% | "+desc+" |\n")
    
    f.write("\n## 💡 重点股分析\n\n")
    
    for r in by_score[:3]:
        f.write("### "+r['name']+" ("+r['code']+") - "+r['rating']+"级\n\n")
        f.write("| 指标 | 数值 |\n|------|------|\n")
        f.write("| 现价 | "+str(round(r['price'],2))+"元 |\n")
        f.write("| 涨跌 | "+str(round(r['change'],2))+"% |\n")
        f.write("| **评分** | **"+str(r['score'])+"/100** |\n")
        f.write("| 阶段 | "+r['stage']+" |\n")
        f.write("| 量价 | "+r['vp']+" |\n")
        f.write("| 信号 | SOS:"+str(r['sos'])+" LPS:"+str(r['lps'])+" UT:"+str(r['ut'])+" |\n")
        f.write("| **建议** | **"+r['action']+"** |\n")
        f.write("| 仓位 | "+r['position']+" |\n\n")
    
    f.write("\n## ⚠️ 风险提示\n\n")
    f.write("1. 模型基于历史数据，不保证未来表现\n")
    f.write("2. 建议结合基本面和消息面综合判断\n")
    f.write("3. 注意止损位设置\n")
    f.write("4. 分散投资，降低风险\n\n")
    
    f.write("\n---\n*威科夫模型 v3.0 | 选股完成*\n")

print("选股完成！耗时:"+str(int((t1-t0)*1000))+"ms")
print("推荐:"+by_score[0]['name']+" ("+str(by_score[0]['score'])+"分)")
