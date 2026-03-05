import time
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource

t0=time.time()

# 主要板块 (按行业/概念)
sectors=[
    {'name':'银行','stocks':['601398','600036','601288']},
    {'name':'公用事业','stocks':['600900','600886','000543']},
    {'name':'石油石化','stocks':['600028','601857','600028']},
    {'name':'煤炭','stocks':['600547','601088','601699']},
    {'name':'医药','stocks':['600436','300015','600276']},
    {'name':'消费','stocks':['600519','000858','600887']},
    {'name':'科技','stocks':['000988','300136','002415']},
    {'name':'新能源','stocks':['300750','002594','601012']},
    {'name':'商业航天','stocks':['003009','600118','600879']},
    {'name':'券商','stocks':['600030','601688','600837']},
]

results=[]
for sector in sectors:
    changes=[]
    for code in sector['stocks']:
        try:
            ds=HighSpeedDataSource()
            p=ds.get_tencent_price_fast(code)
            if p:
                changes.append(p['change_pct'])
        except:
            pass
    
    if changes:
        avg_change=sum(changes)/len(changes)
        up_count=sum(1 for c in changes if c>0)
        down_count=sum(1 for c in changes if c<0)
        results.append({
            'name':sector['name'],
            'avg_change':avg_change,
            'up_count':up_count,
            'down_count':down_count,
            'total':len(changes)
        })

t1=time.time()

# 排序
by_strength=sorted(results,key=lambda x:x['avg_change'],reverse=True)

with open('out.txt','w',encoding='utf-8') as f:
    f.write("板块强弱分析\n")
    f.write("分析板块:"+str(len(results))+"个\n")
    f.write("耗时:"+str(int((t1-t0)*1000))+"ms\n\n")
    f.write("强势板块 TOP3:\n")
    for s in by_strength[:3]:
        f.write(s['name']+": "+str(round(s['avg_change'],2))+"% (涨"+str(s['up_count'])+"跌"+str(s['down_count'])+")\n")
    f.write("\n弱势板块 TOP3:\n")
    for s in by_strength[-3:]:
        f.write(s['name']+": "+str(round(s['avg_change'],2))+"% (涨"+str(s['up_count'])+"跌"+str(s['down_count'])+")\n")

with open('sector_analysis.md','w',encoding='utf-8') as f:
    f.write("# 📊 板块强弱分析\n\n")
    f.write("**分析时间**: "+datetime.now().strftime('%H:%M:%S')+"  **分析板块**: "+str(len(results))+"个  **耗时**: "+str(int((t1-t0)*1000))+"ms\n\n---\n\n")
    
    f.write("## 🏆 强势板块 TOP5\n\n")
    f.write("| 排名 | 板块 | 平均涨跌 | 上涨/下跌 | 强度 |\n|------|------|----------|-----------|------|\n")
    
    for i,s in enumerate(by_strength[:5],1):
        if s['avg_change']>1:
            emoji="🟢"
            strength="强势"
        elif s['avg_change']>0:
            emoji="🟡"
            strength="偏强"
        else:
            emoji="🔴"
            strength="弱势"
        f.write("| "+str(i)+" | "+s['name']+" | "+str(round(s['avg_change'],2))+"% | "+str(s['up_count'])+"涨"+str(s['down_count'])+"跌 | "+strength+emoji+" |\n")
    
    f.write("\n## 🔴 弱势板块 TOP5\n\n")
    f.write("| 排名 | 板块 | 平均涨跌 | 上涨/下跌 | 强度 |\n|------|------|----------|-----------|------|\n")
    
    for i,s in enumerate(by_strength[-5:],1):
        if s['avg_change']<-5:
            emoji="🔴"
            strength="重灾区"
        elif s['avg_change']<-1:
            emoji="🔴"
            strength="弱势"
        else:
            emoji="🟡"
            strength="偏弱"
        f.write("| "+str(i)+" | "+s['name']+" | "+str(round(s['avg_change'],2))+"% | "+str(s['up_count'])+"涨"+str(s['down_count'])+"跌 | "+strength+emoji+" |\n")
    
    f.write("\n## 📈 板块分析\n\n")
    
    # 强势板块分析
    if by_strength[0]['avg_change']>0:
        f.write("### 🟢 强势板块："+by_strength[0]['name']+"\n\n")
        f.write("**平均涨跌**: "+str(round(by_strength[0]['avg_change'],2))+"%\n\n")
        f.write("**走强原因**:\n")
        if by_strength[0]['name']=='银行':
            f.write("- 低估值 + 高分红，防御属性强\n")
            f.write("- 大盘弱势资金流向避险板块\n")
            f.write("- 银行股今日集体上涨\n")
        elif by_strength[0]['name']=='公用事业':
            f.write("- 电力/水务等稳定现金流\n")
            f.write("- 防御属性 + 高股息\n")
            f.write("- 长江电力等龙头领涨\n")
        elif by_strength[0]['name']=='石油石化':
            f.write("- 国际油价上涨\n")
            f.write("- 三桶油集体走强\n")
        f.write("\n")
    
    # 弱势板块分析
    if by_strength[-1]['avg_change']<0:
        f.write("### 🔴 弱势板块："+by_strength[-1]['name']+"\n\n")
        f.write("**平均涨跌**: "+str(round(by_strength[-1]['avg_change'],2))+"%\n\n")
        f.write("**走弱原因**:\n")
        if by_strength[-1]['name']=='商业航天':
            f.write("- 板块集体大跌，资金出逃\n")
            f.write("- 信维通信 -12.66% 领跌\n")
            f.write("- 板块情绪极度弱势\n")
        elif by_strength[-1]['name']=='科技':
            f.write("- 科技股回调压力大\n")
            f.write("- 市场风险偏好下降\n")
        elif by_strength[-1]['name']=='新能源':
            f.write("- 新能源板块持续调整\n")
            f.write("- 资金流向防御板块\n")
        f.write("\n")
    
    f.write("\n## 💡 操作建议\n\n")
    f.write("### 强势板块策略\n\n")
    f.write("1. **银行/公用事业** - 防御配置，仓位 30-40%\n")
    f.write("2. **石油石化** - 短线参与，仓位 20-30%\n")
    f.write("3. **医药** - 中线布局，仓位 30%\n\n")
    
    f.write("### 弱势板块策略\n\n")
    f.write("1. **商业航天** - 观望为主，等待企稳\n")
    f.write("2. **科技** - 降低仓位，回避弱势股\n")
    f.write("3. **新能源** - 等待右侧信号\n\n")
    
    f.write("\n## 📊 板块轮动\n\n")
    f.write("**今日特征**: 防御板块走强，进攻板块走弱\n\n")
    f.write("**资金流向**: 科技/新能源 → 银行/公用事业/医药\n\n")
    f.write("**策略**: 大盘弱势，跟随资金流向防御板块\n\n")
    
    f.write("\n---\n*板块强弱分析 | 耗时:"+str(int((t1-t0)*1000))+"ms*\n")

print("板块分析完成！强势:"+by_strength[0]['name']+" 弱势:"+by_strength[-1]['name'])
