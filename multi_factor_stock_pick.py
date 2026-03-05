import time
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

t0=time.time()

def multi_factor_analysis(code,name):
    """多因子选股模型 v1.0"""
    ds=HighSpeedDataSource()
    k=ds.get_sina_kline_fast(code,250)  # 250 日年 K 线
    if not k:return None
    p=ds.get_tencent_price_fast(code)
    if not p:return None
    
    current=p['price']
    change=p['change_pct']
    
    # ========== 技术面因子 (40 分) ==========
    tech_score=0
    
    # 威科夫阶段 (15 分)
    d=SignalDetector(k);d.scan_all_signals()
    vp=VolumePriceAnalyzer(k).generate_volume_price_report()['overall'].get('judgment','N/A')
    sos=[s for s in d.signals if s.get('type')=='SOS']
    lps=[s for s in d.signals if s.get('type')=='LPS']
    ut=[s for s in d.signals if s.get('type')=='UT']
    
    r20=max(x['high'] for x in k[-20:])
    s20=min(x['low'] for x in k[-20:])
    r60=max(x['high'] for x in k[-60:])
    s60=min(x['low'] for x in k[-60:])
    
    # 阶段判断
    dist_score=0
    if current<s20:dist_score+=3
    if len(ut)>0:dist_score+=2
    if vp=='看跌':dist_score+=3
    
    mark_score=0
    if current>s20*1.1:mark_score+=2
    if len(lps)>=2:mark_score+=2
    if len(sos)>=3:mark_score+=2
    if vp=='看涨':mark_score+=3
    if current>r20*0.95:mark_score+=3
    
    if mark_score>=8:tech_score+=15  # 拉升期
    elif mark_score>=5:tech_score+=10  # 强势
    elif dist_score>=5:tech_score-=10  # 派发期
    else:tech_score+=5  # 整理期
    
    # 均线系统 (10 分)
    ma5=sum(x['close'] for x in k[-5:])/5
    ma10=sum(x['close'] for x in k[-10:])/10
    ma20=sum(x['close'] for x in k[-20:])/20
    ma60=sum(x['close'] for x in k[-60:])/60
    
    if current>ma5>ma10>ma20>ma60:tech_score+=10  # 多头排列
    elif current>ma20>ma60:tech_score+=7  # 强势
    elif current<ma60:tech_score-=5  # 空头排列
    
    # 量价关系 (10 分)
    if vp=='看涨':tech_score+=10
    elif vp=='看跌':tech_score-=10
    else:tech_score+=0
    
    # 信号质量 (5 分)
    if len(sos)>len(ut):tech_score+=5
    elif len(ut)>len(sos):tech_score-=5
    
    # ========== 位置因子 (20 分) ==========
    position_score=0
    
    # 相对位置 (10 分)
    year_high=max(x['high'] for x in k)
    year_low=min(x['low'] for x in k)
    position_pct=(current-year_low)/(year_high-year_low)*100 if year_high!=year_low else 50
    
    if 20<=position_pct<=50:position_score+=10  # 低位
    elif 50<position_pct<=70:position_score+=5  # 中位
    elif position_pct>80:position_score-=5  # 高位
    
    # 突破状态 (10 分)
    if current>r20*0.98:position_score+=10  # 突破 20 日高点
    elif current>r60*0.98:position_score+=7  # 突破 60 日高点
    elif current<s20:position_score-=5  # 跌破支撑
    
    # ========== 动量因子 (20 分) ==========
    momentum_score=0
    
    # 短期动量 (10 分)
    change_5d=(current-k[-5]['close'])/k[-5]['close']*100 if len(k)>=5 else 0
    change_10d=(current-k[-10]['close'])/k[-10]['close']*100 if len(k)>=10 else 0
    change_20d=(current-k[-20]['close'])/k[-20]['close']*100 if len(k)>=20 else 0
    
    if change_5d>5 and change_10d>10:momentum_score+=10  # 强势
    elif change_5d>0 and change_10d>0:momentum_score+=5  # 上涨
    elif change_5d<-5 and change_10d<-10:momentum_score-=10  # 弱势
    
    # 相对强度 (10 分) - 简化版
    if change>0:momentum_score+=5  # 今日上涨
    if change_20d>0:momentum_score+=5  # 20 日上涨
    
    # ========== 波动因子 (10 分) ==========
    volatility_score=0
    
    # 波动率 (10 分)
    daily_changes=[abs((k[i]['close']-k[i-1]['close'])/k[i-1]['close']*100) for i in range(len(k)-20,len(k))]
    avg_volatility=sum(daily_changes)/len(daily_changes) if daily_changes else 3
    
    if 2<=avg_volatility<=5:volatility_score+=10  # 适中
    elif avg_volatility<2:volatility_score+=5  # 过低
    elif avg_volatility>8:volatility_score-=5  # 过高
    
    # ========== 综合评分 ==========
    total_score=tech_score+position_score+momentum_score+volatility_score
    total_score=min(100,max(-50,total_score))
    
    # 评级
    if total_score>=80:rating='S'
    elif total_score>=70:rating='A+'
    elif total_score>=60:rating='A'
    elif total_score>=50:rating='B+'
    elif total_score>=40:rating='B'
    elif total_score>=30:rating='C'
    else:rating='D'
    
    # 建议
    if total_score>=70:action='强烈推荐';position='70-100%'
    elif total_score>=60:action='推荐';position='50-70%'
    elif total_score>=50:action='谨慎推荐';position='30-50%'
    elif total_score>=40:action='观望';position='0-30%'
    else:action='回避';position='0%'
    
    return {
        'name':name,'code':code,'price':current,'change':change,
        'total_score':total_score,'rating':rating,'action':action,'position':position,
        'tech_score':tech_score,'position_score':position_score,
        'momentum_score':momentum_score,'volatility_score':volatility_score,
        'vp':vp,'stage':'Markup' if mark_score>=8 else 'Distribution' if dist_score>=5 else 'Consolidation',
        'ma_status':'多头' if current>ma5>ma10>ma20 else '空头' if current<ma60 else '震荡',
        'change_5d':change_5d,'change_10d':change_10d,'change_20d':change_20d,
        'position_pct':position_pct,'volatility':avg_volatility
    }

# 选股池 (扩大范围，包含未分析过的股票)
stocks=[
    # 石油石化
    {'code':'600028','name':'中国石化'},
    {'code':'601857','name':'中国石油'},
    {'code':'600938','name':'中国海油'},
    # 银行
    {'code':'601398','name':'工商银行'},
    {'code':'600036','name':'招商银行'},
    {'code':'601288','name':'农业银行'},
    {'code':'601988','name':'中国银行'},
    # 公用事业
    {'code':'600900','name':'长江电力'},
    {'code':'600886','name':'国投电力'},
    {'code':'000543','name':'皖能电力'},
    # 煤炭
    {'code':'600547','name':'山东黄金'},
    {'code':'601088','name':'中国神华'},
    # 医药
    {'code':'600436','name':'片仔癀'},
    {'code':'300015','name':'爱尔眼科'},
    {'code':'600276','name':'恒瑞医药'},
    # 消费
    {'code':'600519','name':'贵州茅台'},
    {'code':'000858','name':'五粮液'},
    {'code':'600887','name':'伊利股份'},
    # 高端制造
    {'code':'601888','name':'中国中免'},
    {'code':'000001','name':'平安银行'},
    # 科技 (新股票)
    {'code':'002415','name':'海康威视'},
    {'code':'002230','name':'科大讯飞'},
    {'code':'603986','name':'兆易创新'},
]

results=[]
for s in stocks:
    r=multi_factor_analysis(s['code'],s['name'])
    if r:results.append(r)

t1=time.time()

# 排序
by_score=sorted(results,key=lambda x:x['total_score'],reverse=True)

# 输出
with open('out.txt','w',encoding='utf-8') as f:
    f.write("多因子选股模型 v1.0\n")
    f.write("选股池:"+str(len(results))+"只\n")
    f.write("耗时:"+str(int((t1-t0)*1000))+"ms\n\n")
    f.write("推荐 TOP5:\n")
    for r in by_score[:5]:
        f.write(r['name']+": "+str(r['total_score'])+"分 ("+r['rating']+") - "+r['action']+"\n")

with open('multi_factor_pick.md','w',encoding='utf-8') as f:
    f.write("# 🎯 多因子选股模型 v1.0\n\n")
    f.write("**分析时间**: "+datetime.now().strftime('%H:%M:%S')+"  **选股池**: "+str(len(results))+"只  **耗时**: "+str(int((t1-t0)*1000))+"ms\n\n---\n\n")
    
    f.write("## 📊 选股模型架构\n\n")
    f.write("| 维度 | 权重 | 因子 |\n|------|------|------|\n")
    f.write("| **技术面** | 40% | 威科夫阶段 + 均线系统 + 量价关系 + 信号质量 |\n")
    f.write("| **位置** | 20% | 相对位置 + 突破状态 |\n")
    f.write("| **动量** | 20% | 短期动量 + 相对强度 |\n")
    f.write("| **波动** | 10% | 波动率评估 |\n")
    f.write("| **综合** | 100% | 四维评分汇总 |\n\n")
    
    f.write("## 🏆 推荐股票 TOP10\n\n")
    f.write("| 排名 | 代码 | 名称 | 总分 | 评级 | 技术 | 位置 | 动量 | 波动 | 建议 |\n")
    f.write("|------|------|------|------|------|------|------|------|------|------|\n")
    
    for i,r in enumerate(by_score[:10],1):
        emoji="🟢" if r['total_score']>=70 else "🟡" if r['total_score']>=50 else "🔴"
        f.write("| "+str(i)+" | "+r['code']+" | "+r['name']+" | "+str(r['total_score'])+" | "+r['rating']+emoji+" | "+str(r['tech_score'])+" | "+str(r['position_score'])+" | "+str(r['momentum_score'])+" | "+str(r['volatility_score'])+" | "+r['action']+" |\n")
    
    f.write("\n## 📈 重点股深度分析\n\n")
    
    for r in by_score[:5]:
        f.write("### "+str(by_score.index(r)+1)+"."+r['name']+" ("+r['code']+") - "+r['rating']+"级\n\n")
        f.write("| 指标 | 数值 |\n|------|------|\n")
        f.write("| 现价 | "+str(round(r['price'],2))+"元 |\n")
        f.write("| 今日涨跌 | "+str(round(r['change'],2))+"% |\n")
        f.write("| **综合评分** | **"+str(r['total_score'])+"/100** |\n")
        f.write("| 技术面 | "+str(r['tech_score'])+"/40 |\n")
        f.write("| 位置 | "+str(r['position_score'])+"/20 |\n")
        f.write("| 动量 | "+str(r['momentum_score'])+"/20 |\n")
        f.write("| 波动 | "+str(r['volatility_score'])+"/10 |\n")
        f.write("| 威科夫阶段 | "+r['stage']+" |\n")
        f.write("| 量价关系 | "+r['vp']+" |\n")
        f.write("| 均线状态 | "+r['ma_status']+" |\n")
        f.write("| 相对位置 | "+str(round(r['position_pct'],1))+"% |\n")
        f.write("| 5 日涨跌 | "+str(round(r['change_5d'],2))+"% |\n")
        f.write("| 10 日涨跌 | "+str(round(r['change_10d'],2))+"% |\n")
        f.write("| 20 日涨跌 | "+str(round(r['change_20d'],2))+"% |\n")
        f.write("| **操作建议** | **"+r['action']+"** |\n")
        f.write("| 仓位建议 | "+r['position']+" |\n\n")
    
    f.write("\n## 📋 配置建议\n\n")
    f.write("### 激进型组合\n\n")
    f.write("| 股票 | 仓位 | 理由 |\n|------|------|------|\n")
    for r in by_score[:3]:
        f.write("| "+r['name']+" | "+str(40 if by_score.index(r)==0 else 30)+"% | "+r['rating']+"级+"+r['stage']+" |\n")
    
    f.write("\n### 稳健型组合\n\n")
    f.write("| 股票 | 仓位 | 理由 |\n|------|------|------|\n")
    for r in by_score[2:5]:
        f.write("| "+r['name']+" | "+str(33)+"% | "+r['rating']+"级+"+r['stage']+" |\n")
    
    f.write("\n## ⚠️ 风险提示\n\n")
    f.write("1. 模型基于历史数据，不保证未来表现\n")
    f.write("2. 建议结合基本面和消息面综合判断\n")
    f.write("3. 设置止损位严格执行\n")
    f.write("4. 分散投资，降低风险\n")
    f.write("5. 大盘弱势时降低总仓位\n\n")
    
    f.write("\n---\n*多因子选股模型 v1.0 | 选股完成*\n")

print("多因子选股完成！最高分:"+by_score[0]['name']+" ("+str(by_score[0]['total_score'])+"分)")
