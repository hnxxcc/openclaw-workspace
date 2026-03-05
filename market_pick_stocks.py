import time
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

t0=time.time()

# 第一步：分析大盘状态
def analyze_market():
    """分析大盘状态"""
    ds=HighSpeedDataSource()
    indices=[
        {'code':'000001','name':'上证指数'},
        {'code':'399001','name':'深证成指'},
        {'code':'399006','name':'创业板指'},
    ]
    result={'status':'unknown','avg_change':0}
    changes=[]
    for idx in indices:
        try:
            p=ds.get_tencent_price_fast(idx['code'])
            if p:
                changes.append(p['change_pct'])
        except:
            pass
    
    if changes:
        result['avg_change']=sum(changes)/len(changes)
        if result['avg_change']>0.5:
            result['status']='bull'  # 牛市
        elif result['avg_change']>-0.5:
            result['status']='neutral'  # 震荡
        else:
            result['status']='bear'  # 熊市
    
    return result

# 第二步：根据大盘状态选股
def pick_stocks_by_market(market_status):
    """根据大盘状态选股"""
    ds=HighSpeedDataSource()
    
    # 不同市场环境下的选股策略
    if market_status['status']=='bull':
        # 牛市：选择强势股/龙头股
        strategy='strong'
        sectors=['科技','新能源','券商','消费']
    elif market_status['status']=='bear':
        # 熊市：选择防御股/低估值
        strategy='defensive'
        sectors=['银行','公用事业','医药','必选消费']
    else:
        # 震荡市：选择结构性机会
        strategy='structural'
        sectors=['科技','医药','消费','高端制造']
    
    # 选股池 (未分析过的股票)
    stocks_by_sector={
        '科技':[
            {'code':'002415','name':'海康威视'},
            {'code':'002230','name':'科大讯飞'},
            {'code':'600036','name':'招商银行'},
        ],
        '新能源':[
            {'code':'300014','name':'亿纬锂能'},
            {'code':'002460','name':'赣锋锂业'},
        ],
        '券商':[
            {'code':'600030','name':'中信证券'},
            {'code':'601688','name':'华泰证券'},
        ],
        '消费':[
            {'code':'000333','name':'美的集团'},
            {'code':'600887','name':'伊利股份'},
        ],
        '医药':[
            {'code':'300015','name':'爱尔眼科'},
            {'code':'600436','name':'片仔癀'},
        ],
        '银行':[
            {'code':'601398','name':'工商银行'},
            {'code':'600036','name':'招商银行'},
        ],
        '公用事业':[
            {'code':'600900','name':'长江电力'},
        ],
        '高端制造':[
            {'code':'000001','name':'平安银行'},
            {'code':'601888','name':'中国中免'},
        ],
    }
    
    # 根据策略选择板块
    selected_stocks=[]
    for sector in sectors:
        if sector in stocks_by_sector:
            selected_stocks.extend(stocks_by_sector[sector])
    
    return selected_stocks,strategy

# 第三步：威科夫评分
def wyckoff_score(code,name):
    """威科夫评分"""
    ds=HighSpeedDataSource()
    k=ds.get_sina_kline_fast(code,60)
    p=ds.get_tencent_price_fast(code)
    if not k or not p:return None
    
    d=SignalDetector(k);d.scan_all_signals()
    vp=VolumePriceAnalyzer(k).generate_volume_price_report()['overall'].get('judgment','N/A')
    
    sos=[s for s in d.signals if s.get('type')=='SOS']
    lps=[s for s in d.signals if s.get('type')=='LPS']
    ut=[s for s in d.signals if s.get('type')=='UT']
    
    r20=max(x['high'] for x in k[-20:])
    s20=min(x['low'] for x in k[-20:])
    current=p['price']
    
    # 评分
    score=50
    if current>s20*1.1:score+=10
    if len(sos)>=2:score+=10
    if len(lps)>=2:score+=10
    if vp=='看涨':score+=15
    elif vp=='看跌':score-=15
    if current>r20*0.95:score+=15
    if len(sos)>len(ut):score+=10
    
    final_score=min(100,max(0,score))
    
    if final_score>=70:stage='Markup';action='买入'
    elif final_score>=60:stage='Accumulation';action='轻仓买入'
    elif final_score>=50:stage='Consolidation';action='观望'
    else:stage='Distribution';action='卖出'
    
    return {
        'name':name,'code':code,'price':p['price'],'change':p['change_pct'],
        'score':final_score,'stage':stage,'action':action,'vp':vp,
        'sos':len(sos),'lps':len(lps),'ut':len(ut)
    }

# 执行
market=analyze_market()
stocks,strategy=pick_stocks_by_market(market)

results=[]
for s in stocks:
    r=wyckoff_score(s['code'],s['name'])
    if r:results.append(r)

t1=time.time()

# 排序
by_score=sorted(results,key=lambda x:x['score'],reverse=True)

# 输出
with open('out.txt','w',encoding='utf-8') as f:
    f.write("大盘选股 (基于消息面 + 威科夫)\n")
    f.write("大盘状态:"+market['status']+" (平均"+str(round(market['avg_change'],2))+"%)\n")
    f.write("选股策略:"+strategy+"\n")
    f.write("选股池:"+str(len(results))+"只\n")
    f.write("耗时:"+str(int((t1-t0)*1000))+"ms\n\n")
    f.write("推荐 TOP5:\n")
    for r in by_score[:5]:
        f.write(r['name']+": "+str(r['score'])+"分 - "+r['stage']+" - "+r['action']+"\n")

with open('market_stock_pick.md','w',encoding='utf-8') as f:
    f.write("# 🎯 大盘 + 消息面选股报告\n\n")
    f.write("**分析时间**: "+datetime.now().strftime('%H:%M:%S')+"  **耗时**: "+str(int((t1-t0)*1000))+"ms\n\n---\n\n")
    
    f.write("## 📊 第一步：大盘分析\n\n")
    f.write("| 指标 | 数值 |\n|------|------|\n")
    f.write("| 大盘状态 | "+market['status'].upper()+" |\n")
    f.write("| 平均涨跌 | "+str(round(market['avg_change'],2))+"% |\n\n")
    
    if market['status']=='bull':
        f.write("**判断**: 大盘强势，可积极选股 🟢\n\n")
    elif market['status']=='bear':
        f.write("**判断**: 大盘弱势，选择防御股 🔴\n\n")
    else:
        f.write("**判断**: 大盘震荡，选择结构性机会 🟡\n\n")
    
    f.write("## 📰 第二步：消息面/板块分析\n\n")
    f.write("**选股策略**: "+strategy+"\n\n")
    f.write("**重点板块**:\n")
    if strategy=='strong':
        f.write("- 科技/新能源/券商/消费 (牛市主线)\n")
    elif strategy=='defensive':
        f.write("- 银行/公用事业/医药/必选消费 (防御板块)\n")
    else:
        f.write("- 科技/医药/消费/高端制造 (结构性机会)\n")
    f.write("\n")
    
    f.write("## 🏆 第三步：威科夫选股 TOP5\n\n")
    f.write("| 排名 | 代码 | 名称 | 现价 | 涨跌 | 评分 | 阶段 | 量价 | 建议 |\n")
    f.write("|------|------|------|------|------|------|------|------|------|\n")
    
    for i,r in enumerate(by_score[:5],1):
        emoji="🟢" if r['score']>=70 else "🟡" if r['score']>=50 else "🔴"
        f.write("| "+str(i)+" | "+r['code']+" | "+r['name']+" | "+str(round(r['price'],2))+"元 | "+str(round(r['change'],2))+"% | "+str(r['score'])+" | "+r['stage']+" | "+r['vp']+" | "+r['action']+emoji+" |\n")
    
    f.write("\n## 💡 重点股分析\n\n")
    
    for r in by_score[:3]:
        f.write("### "+r['name']+" ("+r['code']+")\n\n")
        f.write("| 指标 | 数值 |\n|------|------|\n")
        f.write("| 现价 | "+str(round(r['price'],2))+"元 |\n")
        f.write("| 涨跌 | "+str(round(r['change'],2))+"% |\n")
        f.write("| **评分** | **"+str(r['score'])+"/100** |\n")
        f.write("| 阶段 | "+r['stage']+" |\n")
        f.write("| 量价 | "+r['vp']+" |\n")
        f.write("| 信号 | SOS:"+str(r['sos'])+" LPS:"+str(r['lps'])+" UT:"+str(r['ut'])+" |\n")
        f.write("| **建议** | **"+r['action']+"** |\n\n")
    
    f.write("\n## 📋 操作建议\n\n")
    f.write("### 仓位配置\n\n")
    f.write("| 股票 | 仓位 | 理由 |\n|------|------|------|\n")
    for i,r in enumerate(by_score[:3],1):
        f.write("| "+r['name']+" | "+str(40 if i==1 else 30 if i==2 else 30)+"% | "+r['stage']+"+"+r['vp']+" |\n")
    
    f.write("\n### 止损/目标位\n\n")
    for r in by_score[:3]:
        stop_loss=round(r['price']*0.9,2)
        target=round(r['price']*1.15,2)
        f.write("- **"+r['name']+"**: 止损"+str(stop_loss)+"元，目标"+str(target)+"元\n")
    
    f.write("\n## ⚠️ 风险提示\n\n")
    f.write("1. 大盘弱势时降低仓位\n")
    f.write("2. 设置止损位严格执行\n")
    f.write("3. 分散投资，单只股票不超过 40%\n")
    f.write("4. 关注消息面变化\n\n")
    
    f.write("\n---\n*大盘 + 消息面 + 威科夫模型 | 选股完成*\n")

print("选股完成！大盘:"+market['status']+" 推荐:"+by_score[0]['name'] if by_score else "无")
