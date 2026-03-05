import time
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource

t0=time.time()

ds=HighSpeedDataSource()
k=ds.get_sina_kline_fast('300136',250)  # 250 日年 K 线
p=ds.get_tencent_price_fast('300136')

if not k or not p:
    print("数据获取失败")
    exit()

current=p['price']

# 1. 成交量密集区分析（筹码峰模拟）
volume_zones=[]
for i in range(0,len(k)-60,20):  # 每 20 天一个区间
    slice_k=k[i:i+60]
    avg_vol=sum(x['volume'] for x in slice_k)/len(slice_k)
    avg_price=sum(x['close']*x['volume'] for x in slice_k)/sum(x['volume'] for x in slice_k)
    volume_zones.append({'price':avg_price,'volume':avg_vol,'start':i,'end':i+60})

# 2. 重要均线
ma60=sum(x['close'] for x in k[-60:])/60
ma120=sum(x['close'] for x in k[-120:])/120
ma250=sum(x['close'] for x in k[-250:])/250

# 3. 前期平台整理区
platforms=[]
for i in range(len(k)-200,len(k)-30):
    slice_k=k[i:i+30]
    high=max(x['high'] for x in slice_k)
    low=min(x['low'] for x in slice_k)
    if (high-low)/low<0.15:  # 振幅小于 15% 视为平台
        platforms.append({'price':(high+low)/2,'high':high,'low':low,'index':i})

# 4. 关键位置
year_high=max(x['high'] for x in k)
year_low=min(x['low'] for x in k)
r20=max(x['high'] for x in k[-20:])
s20=min(x['low'] for x in k[-20:])
r60=max(x['high'] for x in k[-60:])
s60=min(x['low'] for x in k[-60:])

# 5. 估算大资金成本
# 假设：大资金成本 = 成交量加权均价 + 平台整理区 + 重要均线
cost_estimates=[]

# 近期成本（60 日）
cost_60d=sum(x['close']*x['volume'] for x in k[-60:])/sum(x['volume'] for x in k[-60:])
cost_estimates.append({'period':'60 日','price':cost_60d,'type':'近期成本'})

# 中期成本（120 日）
cost_120d=sum(x['close']*x['volume'] for x in k[-120:])/sum(x['volume'] for x in k[-120:])
cost_estimates.append({'period':'120 日','price':cost_120d,'type':'中期成本'})

# 长期成本（250 日）
cost_250d=sum(x['close']*x['volume'] for x in k[-250:])/sum(x['volume'] for x in k[-250:])
cost_estimates.append({'period':'250 日','price':cost_250d,'type':'长期成本'})

# 平台整理区成本
if platforms:
    platform_cost=sum(p['price'] for p in platforms[-3:])/min(3,len(platforms))
    cost_estimates.append({'period':'平台区','price':platform_cost,'type':'筹码密集区'})

t1=time.time()

with open('out.txt','w',encoding='utf-8') as f:
    f.write("信维通信大资金成本区分析\n")
    f.write("现价:"+str(round(current,2))+"元\n")
    f.write("60 日成本:"+str(round(cost_60d,2))+"元\n")
    f.write("120 日成本:"+str(round(cost_120d,2))+"元\n")
    f.write("250 日成本:"+str(round(cost_250d,2))+"元\n")

with open('institution_cost.md','w',encoding='utf-8') as f:
    f.write("# 💰 信维通信 (300136) 大资金成本区分析\n\n")
    f.write("**分析时间**: "+datetime.now().strftime('%H:%M:%S')+"  **耗时**: "+str(int((t1-t0)*1000))+"ms\n\n---\n\n")
    
    f.write("## 📊 当前价格\n\n")
    f.write("| 指标 | 数值 |\n|------|------|\n")
    f.write("| **现价** | **"+str(round(current,2))+"元** |\n")
    f.write("| 60 日最高 | "+str(round(r60,2))+"元 |\n")
    f.write("| 60 日最低 | "+str(round(s60,2))+"元 |\n")
    f.write("| 年线最高 | "+str(round(year_high,2))+"元 |\n")
    f.write("| 年线最低 | "+str(round(year_low,2))+"元 |\n\n")
    
    f.write("## 💵 大资金成本区估算\n\n")
    f.write("### 成交量加权成本\n\n")
    f.write("| 周期 | 成本价 | 距现价 | 状态 |\n|------|--------|--------|------|\n")
    for c in cost_estimates:
        dist=(current-c['price'])/c['price']*100
        status="🟢 获利" if dist>0 else "🔴 套牢"
        f.write("| "+c['period']+" | "+str(round(c['price'],2))+"元 | "+str(round(dist,2))+"% | "+status+" |\n")
    
    f.write("\n### 重要均线成本\n\n")
    f.write("| 均线 | 价格 | 距现价 | 状态 |\n|------|------|--------|------|\n")
    for ma_name,ma_price in [('60 日均线',ma60),('120 日均线',ma120),('250 日均线',ma250)]:
        dist=(current-ma_price)/ma_price*100
        status="🟢 上方" if dist>0 else "🔴 下方"
        f.write("| "+ma_name+" | "+str(round(ma_price,2))+"元 | "+str(round(dist,2))+"% | "+status+" |\n")
    
    f.write("\n### 筹码密集区\n\n")
    f.write("| 区间 | 价格范围 | 平均成本 | 状态 |\n|------|----------|----------|------|\n")
    for i,plat in enumerate(platforms[-5:],1):
        dist=(current-plat['price'])/plat['price']*100
        status="🟢 上方" if dist>0 else "🔴 下方"
        f.write("| 平台"+str(i)+" | "+str(round(plat['low'],2))+"-"+str(round(plat['high'],2))+"元 | "+str(round(plat['price'],2))+"元 | "+status+" |\n")
    
    f.write("\n## 🎯 综合成本区判断\n\n")
    
    # 综合判断
    avg_cost=(cost_60d+cost_120d+cost_250d)/3
    f.write("| 类型 | 价格区间 | 说明 |\n|------|----------|------|\n")
    f.write("| **短期成本** | "+str(round(cost_60d*0.95,2))+"-"+str(round(cost_60d*1.05,2))+"元 | 60 日成交量加权 |\n")
    f.write("| **中期成本** | "+str(round(cost_120d*0.95,2))+"-"+str(round(cost_120d*1.05,2))+"元 | 120 日成交量加权 |\n")
    f.write("| **长期成本** | "+str(round(cost_250d*0.95,2))+"-"+str(round(cost_250d*1.05,2))+"元 | 250 日成交量加权 |\n")
    f.write("| **综合成本** | "+str(round(avg_cost*0.95,2))+"-"+str(round(avg_cost*1.05,2))+"元 | 三期平均 |\n")
    
    f.write("\n## 📈 资金状态分析\n\n")
    
    # 判断资金状态
    short_status="获利" if current>cost_60d else "套牢"
    mid_status="获利" if current>cost_120d else "套牢"
    long_status="获利" if current>cost_250d else "套牢"
    
    f.write("| 周期 | 成本价 | 现价 | 状态 |\n|------|--------|------|------|\n")
    f.write("| 短期资金 | "+str(round(cost_60d,2))+"元 | "+str(round(current,2))+"元 | "+("🟢 获利"+str(round((current-cost_60d)/cost_60d*100,2))+"%" if current>cost_60d else "🔴 套牢"+str(round((current-cost_60d)/cost_60d*100,2))+"%")+" |\n")
    f.write("| 中期资金 | "+str(round(cost_120d,2))+"元 | "+str(round(current,2))+"元 | "+("🟢 获利"+str(round((current-cost_120d)/cost_120d*100,2))+"%" if current>cost_120d else "🔴 套牢"+str(round((current-cost_120d)/cost_120d*100,2))+"%")+" |\n")
    f.write("| 长期资金 | "+str(round(cost_250d,2))+"元 | "+str(round(current,2))+"元 | "+("🟢 获利"+str(round((current-cost_250d)/cost_250d*100,2))+"%" if current>cost_250d else "🔴 套牢"+str(round((current-cost_250d)/cost_250d*100,2))+"%")+" |\n")
    
    f.write("\n## 💡 核心结论\n\n")
    
    f.write("### 大资金成本区\n\n")
    f.write("**核心成本区**: **"+str(round(avg_cost*0.95,2))+"-"+str(round(avg_cost*1.05,2))+"元**\n\n")
    
    if current<avg_cost:
        f.write("**状态**: 🔴 **大资金整体套牢**\n\n")
        f.write("**分析**:\n")
        f.write("1. 现价"+str(round(current,2))+"元低于综合成本"+str(round(avg_cost,2))+"元\n")
        f.write("2. 大资金平均套牢"+str(round((avg_cost-current)/avg_cost*100,2))+"%\n")
        f.write("3. 大资金有自救动力\n")
        f.write("4. 可能在成本区附近组织反弹\n")
    else:
        f.write("**状态**: 🟢 **大资金整体获利**\n\n")
        f.write("**分析**:\n")
        f.write("1. 现价"+str(round(current,2))+"元高于综合成本"+str(round(avg_cost,2))+"元\n")
        f.write("2. 大资金平均获利"+str(round((current-avg_cost)/avg_cost*100,2))+"%\n")
        f.write("3. 大资金有出货动力\n")
        f.write("4. 注意回调风险\n")
    
    f.write("\n### 关键支撑/压力位\n\n")
    f.write("| 类型 | 价格 | 说明 |\n|------|------|------|\n")
    f.write("| **强支撑** | "+str(round(min(cost_60d,cost_120d)*0.95,2))+"元 | 成本区下沿 |\n")
    f.write("| **弱支撑** | "+str(round(s60,2))+"元 | 60 日低点 |\n")
    f.write("| **现价** | "+str(round(current,2))+"元 | - |\n")
    f.write("| **弱压力** | "+str(round(r20,2))+"元 | 20 日高点 |\n")
    f.write("| **强压力** | "+str(round(max(cost_60d,cost_120d)*1.05,2))+"元 | 成本区上沿 |\n")
    
    f.write("\n## ⚠️ 注意事项\n\n")
    f.write("1. 成本区为估算值，实际数据可能有偏差\n")
    f.write("2. 大资金可能分批建仓，成本不统一\n")
    f.write("3. 需结合消息面和板块走势判断\n")
    f.write("4. 成本区是区域，不是精确点位\n")
    f.write("5. 大资金也可能止损，不是绝对支撑\n\n")
    
    f.write("\n---\n*大资金成本区分析 | 耗时:"+str(int((t1-t0)*1000))+"ms*\n")

print("成本区分析完成！")
