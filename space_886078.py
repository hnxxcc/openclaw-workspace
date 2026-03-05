import time
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource

t0=time.time()
ds=HighSpeedDataSource()

stocks=[
    {'code':'003009','name':'中天火箭'},
    {'code':'600118','name':'中国卫星'},
    {'code':'000768','name':'中航西飞'},
    {'code':'600879','name':'航天电子'},
    {'code':'000901','name':'航天科技'},
    {'code':'600151','name':'航天机电'},
    {'code':'002179','name':'中航光电'},
    {'code':'600399','name':'抚顺特钢'},
    {'code':'300123','name':'亚光科技'},
    {'code':'000519','name':'中兵红箭'},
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

if results:
    avg_change=sum(r['change'] for r in results)/len(results)
    best=max(results,key=lambda x:x['change'])
    worst=min(results,key=lambda x:x['change'])
    up_count=sum(1 for r in results if r['change']>0)
    down_count=sum(1 for r in results if r['change']<0)
else:
    avg_change=0
    best=worst=None
    up_count=down_count=0

with open('out.txt','w',encoding='utf-8') as f:
    f.write("商业航天板块 (886078)\n")
    f.write("成分股:"+str(len(results))+"只\n")
    f.write("上涨:"+str(up_count)+" 下跌:"+str(down_count)+"\n")
    f.write("平均:"+str(round(avg_change,2))+"%\n")
    if best:f.write("最强:"+best['name']+" ("+str(round(best['change'],2))+"%)\n")
    if worst:f.write("最弱:"+worst['name']+" ("+str(round(worst['change'],2))+"%)\n")
    f.write("耗时:"+str(int((t1-t0)*1000))+"ms\n")

with open('space_886078.md','w',encoding='utf-8') as f:
    f.write("# 商业航天板块分析 (886078)\n\n")
    f.write("**分析时间**: "+datetime.now().strftime('%H:%M:%S')+"  **耗时**: "+str(int((t1-t0)*1000))+"ms\n\n---\n\n")
    f.write("## 板块整体表现\n\n")
    f.write("| 指标 | 数值 |\n|------|------|\n")
    f.write("| 板块代码 | 886078 |\n")
    f.write("| 成分股数 | "+str(len(results))+"只 |\n")
    f.write("| 上涨家数 | "+str(up_count)+"只 |\n")
    f.write("| 下跌家数 | "+str(down_count)+"只 |\n")
    f.write("| 平均涨跌 | "+str(round(avg_change,2))+"% |\n\n")
    if avg_change>1:
        f.write("| 板块情绪 | 强势 |\n\n")
    elif avg_change>-1:
        f.write("| 板块情绪 | 震荡 |\n\n")
    else:
        f.write("| 板块情绪 | 弱势 |\n\n")
    f.write("## 成分股排行\n\n")
    f.write("| 排名 | 代码 | 名称 | 现价 | 涨跌幅 |\n|------|------|------|------|--------|\n")
    sorted_stocks=sorted(results,key=lambda x:x['change'],reverse=True)
    for i,s in enumerate(sorted_stocks,1):
        f.write("| "+str(i)+" | "+s['code']+" | "+s['name']+" | "+str(round(s['price'],2))+"元 | "+str(round(s['change'],2))+"% |\n")
    f.write("\n## 龙头股分析\n\n")
    if best:
        f.write("**最强**: "+best['name']+" ("+str(round(best['change'],2))+"%)\n\n")
    if worst:
        f.write("**最弱**: "+worst['name']+" ("+str(round(worst['change'],2))+"%)\n\n")
    f.write("\n## 对比大盘\n\n")
    f.write("| 指数 | 涨跌幅 | 商业航天 |\n|------|--------|----------|\n")
    f.write("| 上证指数 | -0.74% | **"+str(round(avg_change,2))+"%** |\n")
    f.write("| 深证成指 | -1.74% | **"+str(round(avg_change,2))+"%** |\n")
    f.write("| 创业板指 | -1.03% | **"+str(round(avg_change,2))+"%** |\n\n")
    if avg_change<-5:
        f.write("**结论**: 商业航天今日大幅跑输大盘，属于重灾区板块\n\n")
    f.write("\n## 操作建议\n\n")
    if avg_change<-5:
        f.write("板块重灾区 - 建议观望，等待企稳\n")
        f.write("- 持有者：反弹减仓\n")
        f.write("- 观望者：等待板块企稳信号\n")
    elif avg_change<-1:
        f.write("板块弱势 - 谨慎参与\n")
    else:
        f.write("板块强势 - 可积极关注\n")
    f.write("\n---\n*耗时:"+str(int((t1-t0)*1000))+"ms*\n")
