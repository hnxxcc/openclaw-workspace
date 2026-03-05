import time
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource

t0=time.time()
ds=HighSpeedDataSource()

# 商业航天板块相关股票
stocks=[
    {'code':'003009','name':'中天火箭'},
    {'code':'600118','name':'中国卫星'},
    {'code':'000768','name':'中航西飞'},
    {'code':'600879','name':'航天电子'},
    {'code':'000901','name':'航天科技'},
    {'code':'600399','name':'抚顺特钢'},
    {'code':'002179','name':'中航光电'},
    {'code':'600151','name':'航天机电'},
]

results=[]
for s in stocks:
    try:
        p=ds.get_tencent_price_fast(s['code'])
        if p:
            results.append({'name':s['name'],'code':s['code'],'price':p['price'],'change':p['change_pct']})
    except:
        pass

t1=time.time()

# 计算板块整体表现
if results:
    avg_change=sum(r['change'] for r in results)/len(results)
    best=max(results,key=lambda x:x['change'])
    worst=min(results,key=lambda x:x['change'])
else:
    avg_change=0
    best=None
    worst=None

with open('out.txt','w',encoding='utf-8') as f:
    f.write("商业航天板块分析\n")
    f.write("股票数:"+str(len(results))+"\n")
    f.write("平均涨跌:"+str(round(avg_change,2))+"%\n")
    if best:f.write("最强:"+best['name']+" ("+str(round(best['change'],2))+"%)\n")
    if worst:f.write("最弱:"+worst['name']+" ("+str(round(worst['change'],2))+"%)\n")
    f.write("耗时:"+str(int((t1-t0)*1000))+"ms\n")

with open('space_sector.md','w',encoding='utf-8') as f:
    f.write("# 🚀 商业航天板块分析\n\n")
    f.write("**分析时间**: "+datetime.now().strftime('%H:%M:%S')+"  **耗时**: "+str(int((t1-t0)*1000))+"ms\n\n---\n\n")
    
    f.write("## 📊 板块整体表现\n\n")
    f.write("| 指标 | 数值 |\n|------|------|\n")
    f.write("| 成分股数 | "+str(len(results))+"只 |\n")
    f.write("| 平均涨跌 | "+str(round(avg_change,2))+"% |\n")
    if avg_change>1:
        f.write("| 板块情绪 | 🟢 强势 |\n\n")
    elif avg_change>-1:
        f.write("| 板块情绪 | 🟡 震荡 |\n\n")
    else:
        f.write("| 板块情绪 | 🔴 弱势 |\n\n")
    
    f.write("## 📈 个股表现\n\n")
    f.write("| 代码 | 名称 | 现价 | 涨跌幅 | 排名 |\n|------|------|------|--------|------|\n")
    
    # 按涨跌幅排序
    sorted_stocks=sorted(results,key=lambda x:x['change'],reverse=True)
    for i,s in enumerate(sorted_stocks,1):
        emoji="🟢" if s['change']>1 else "🟡" if s['change']>-1 else "🔴"
        f.write("| "+s['code']+" | "+s['name']+" | "+str(round(s['price'],2))+"元 | "+str(round(s['change'],2))+"% "+emoji+" | "+str(i)+" |\n")
    
    f.write("\n## 🎯 龙头股分析\n\n")
    if best:
        f.write("**最强**: "+best['name']+" ("+str(round(best['change'],2))+"%)\n\n")
    if worst:
        f.write("**最弱**: "+worst['name']+" ("+str(round(worst['change'],2))+"%)\n\n")
    
    f.write("\n## 💡 板块总结\n\n")
    if avg_change>1:
        f.write("🟢 **板块强势** - 平均上涨"+str(round(avg_change,2))+"%，资金流入明显\n")
    elif avg_change>-1:
        f.write("🟡 **板块震荡** - 平均"+str(round(avg_change,2))+"%，分化明显\n")
    else:
        f.write("🔴 **板块弱势** - 平均下跌"+str(round(avg_change,2))+"%，资金流出\n")
    
    f.write("\n---\n*耗时:"+str(int((t1-t0)*1000))+"ms*\n")
