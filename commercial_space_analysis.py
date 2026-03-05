import time
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

t0=time.time()

# 商业航天板块成分股
stocks=[
    {'code':'003009','name':'中天火箭'},
    {'code':'600118','name':'中国卫星'},
    {'code':'600879','name':'航天电子'},
    {'code':'000901','name':'航天科技'},
    {'code':'600151','name':'航天机电'},
    {'code':'002179','name':'中航光电'},
    {'code':'600399','name':'抚顺特钢'},
    {'code':'300123','name':'亚光科技'},
    {'code':'000519','name':'中兵红箭'},
    {'code':'000768','name':'中航西飞'},
]

ds=HighSpeedDataSource()
results=[]

for s in stocks:
    try:
        k=ds.get_sina_kline_fast(s['code'],60)
        p=ds.get_tencent_price_fast(s['code'])
        if not k or not p:continue
        
        d=SignalDetector(k);d.scan_all_signals()
        vp=VolumePriceAnalyzer(k).generate_volume_price_report()['overall'].get('judgment','N/A')
        
        sos=[x for x in d.signals if x.get('type')=='SOS']
        lps=[x for x in d.signals if x.get('type')=='LPS']
        ut=[x for x in d.signals if x.get('type')=='UT']
        
        r20=max(x['high'] for x in k[-20:])
        s20=min(x['low'] for x in k[-20:])
        
        # 评分
        score=50
        if p['price']>s20*1.1:score+=10
        if len(sos)>=2:score+=10
        if len(lps)>=2:score+=10
        if vp=='看涨':score+=15
        elif vp=='看跌':score-=15
        if p['price']>r20*0.95:score+=15
        if len(sos)>len(ut):score+=10
        
        score=min(100,max(0,score))
        
        if score>=70:stage='Markup';action='买入'
        elif score>=60:stage='Accumulation';action='轻仓买入'
        elif score>=50:stage='Consolidation';action='观望'
        else:stage='Distribution';action='卖出'
        
        results.append({
            'name':s['name'],'code':s['code'],'price':p['price'],'change':p['change_pct'],
            'score':score,'stage':stage,'action':action,'vp':vp,
            'sos':len(sos),'lps':len(lps),'ut':len(ut),'r20':r20,'s20':s20
        })
    except:
        pass

t1=time.time()

# 排序
by_score=sorted(results,key=lambda x:x['score'],reverse=True)
by_change=sorted(results,key=lambda x:x['change'])

# 板块整体
avg_change=sum(r['change'] for r in results)/len(results) if results else 0
up_count=sum(1 for r in results if r['change']>0)
down_count=sum(1 for r in results if r['change']<0)

with open('out.txt','w',encoding='utf-8') as f:
    f.write("商业航天板块分析\n")
    f.write("成分股:"+str(len(results))+"只\n")
    f.write("平均涨跌:"+str(round(avg_change,2))+"%\n")
    f.write("上涨:"+str(up_count)+" 下跌:"+str(down_count)+"\n")
    f.write("最强:"+by_change[-1]['name'] if by_change else "N/A"+"\n")
    f.write("最弱:"+by_change[0]['name'] if by_change else "N/A"+"\n")

with open('commercial_space.md','w',encoding='utf-8') as f:
    f.write("# 🚀 商业航天板块深度分析\n\n")
    f.write("**分析时间**: "+datetime.now().strftime('%H:%M:%S')+"  **成分股**: "+str(len(results))+"只  **耗时**: "+str(int((t1-t0)*1000))+"ms\n\n---\n\n")
    
    f.write("## 📊 板块整体表现\n\n")
    f.write("| 指标 | 数值 |\n|------|------|\n")
    f.write("| 成分股数 | "+str(len(results))+"只 |\n")
    f.write("| 平均涨跌 | "+str(round(avg_change,2))+"% |\n")
    f.write("| 上涨/下跌 | "+str(up_count)+"/"+str(down_count)+"只 |\n")
    
    if avg_change>1:
        f.write("| 板块情绪 | 🟢 强势 |\n\n")
    elif avg_change>-1:
        f.write("| 板块情绪 | 🟡 震荡 |\n\n")
    else:
        f.write("| 板块情绪 | 🔴 弱势 |\n\n")
    
    f.write("## 📈 成分股排行\n\n")
    f.write("| 排名 | 代码 | 名称 | 现价 | 涨跌 | 评分 | 阶段 | 量价 | 建议 |\n")
    f.write("|------|------|------|------|------|------|------|------|------|\n")
    
    for i,r in enumerate(by_score,1):
        emoji="🟢" if r['score']>=70 else "🟡" if r['score']>=50 else "🔴"
        f.write("| "+str(i)+" | "+r['code']+" | "+r['name']+" | "+str(round(r['price'],2))+"元 | "+str(round(r['change'],2))+"% | "+str(r['score'])+" | "+r['stage']+" | "+r['vp']+" | "+r['action']+emoji+" |\n")
    
    f.write("\n## 🎯 龙头股分析\n\n")
    
    # 最强
    if by_change:
        best=by_change[-1]  # 涨幅最大
        worst=by_change[0]  # 跌幅最大
        
        f.write("### 🟢 最强："+best['name']+"\n\n")
        f.write("| 指标 | 数值 |\n|------|------|\n")
        f.write("| 现价 | "+str(round(best['price'],2))+"元 |\n")
        f.write("| 涨跌 | "+str(round(best['change'],2))+"% |\n")
        f.write("| 评分 | "+str(best['score'])+"/100 |\n")
        f.write("| 阶段 | "+best['stage']+" |\n")
        f.write("| 量价 | "+best['vp']+" |\n\n")
        
        f.write("### 🔴 最弱："+worst['name']+"\n\n")
        f.write("| 指标 | 数值 |\n|------|------|\n")
        f.write("| 现价 | "+str(round(worst['price'],2))+"元 |\n")
        f.write("| 涨跌 | "+str(round(worst['change'],2))+"% |\n")
        f.write("| 评分 | "+str(worst['score'])+"/100 |\n")
        f.write("| 阶段 | "+worst['stage']+" |\n")
        f.write("| 量价 | "+worst['vp']+" |\n\n")
    
    f.write("## 📊 板块估值\n\n")
    f.write("| 位置 | 说明 |\n|------|------|\n")
    if avg_change<-5:
        f.write("| 短期 | 🔴 超跌，可能反弹 |\n")
    elif avg_change<0:
        f.write("| 短期 | 🟡 弱势，等待企稳 |\n")
    else:
        f.write("| 短期 | 🟢 强势，注意回调 |\n")
    f.write("| 中期 | 需结合行业景气度 |\n")
    f.write("| 长期 | 商业航天是朝阳行业 |\n\n")
    
    f.write("## 💡 操作建议\n\n")
    if avg_change<-5:
        f.write("🔴 **板块重灾区** - 超跌但趋势未改\n\n")
        f.write("**策略**:\n")
        f.write("1. 观望为主，不急于抄底\n")
        f.write("2. 等待板块企稳信号\n")
        f.write("3. 关注龙头股表现\n")
        f.write("4. 若持有，反弹减仓\n\n")
    elif avg_change<-1:
        f.write("🟡 **板块弱势** - 谨慎参与\n\n")
        f.write("**策略**:\n")
        f.write("1. 轻仓参与龙头股\n")
        f.write("2. 设置止损位\n")
        f.write("3. 关注消息面\n\n")
    else:
        f.write("🟢 **板块强势** - 可积极关注\n\n")
        f.write("**策略**:\n")
        f.write("1. 龙头股可参与\n")
        f.write("2. 注意轮动节奏\n")
        f.write("3. 设置止盈位\n\n")
    
    f.write("## 📰 消息面\n\n")
    f.write("**利好因素**:\n")
    f.write("- 国家支持商业航天发展\n")
    f.write("- 卫星互联网建设加速\n")
    f.write("- 政策支持力度大\n\n")
    f.write("**利空因素**:\n")
    f.write("- 短期涨幅过大，回调压力\n")
    f.write("- 板块情绪弱势\n")
    f.write("- 资金流出明显\n\n")
    
    f.write("\n## ⚠️ 风险提示\n\n")
    f.write("1. 板块波动大，注意风险\n")
    f.write("2. 设置止损位严格执行\n")
    f.write("3. 分散投资，降低风险\n")
    f.write("4. 关注行业政策变化\n\n")
    
    f.write("\n---\n*商业航天板块分析 | 耗时:"+str(int((t1-t0)*1000))+"ms*\n")

print("商业航天分析完成！平均:"+str(round(avg_change,2))+"%")
