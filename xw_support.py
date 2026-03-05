import time
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from signal_detection import SignalDetector

t0=time.time()
ds=HighSpeedDataSource()
k=ds.get_sina_kline_fast('300136',250)  # 250 日年 K 线
p=ds.get_tencent_price_fast('300136')
d=SignalDetector(k);d.scan_all_signals()

current=p['price']

# 寻找历史支撑位 (前期低点、密集成交区)
lows=[]
for i in range(len(k)-20,len(k)):  # 最近 20 日低点
    lows.append(k[i]['low'])
s20=min(lows)

# 60 日低点
lows60=[]
for i in range(len(k)-60,len(k)):
    lows60.append(k[i]['low'])
s60=min(lows60)

# 寻找历史关键支撑 (前期平台、低点)
support_levels=[]
for i in range(len(k)-250,len(k)-20):
    # 寻找局部低点
    if i>0 and i<len(k)-1:
        if k[i]['low']<k[i-1]['low'] and k[i]['low']<k[i+1]['low']:
            # 是一个局部低点
            price=k[i]['low']
            # 检查是否有多个低点接近 (形成平台)
            count=sum(1 for j in range(max(0,i-10),min(len(k),i+10)) if abs(k[j]['low']-price)<price*0.05)
            if count>=2:  # 至少 2 个低点接近，形成支撑
                support_levels.append({'price':price,'strength':count,'date':k[i]['date']})

# 去重并排序
unique_supports=[]
seen=set()
for s in sorted(support_levels,key=lambda x:x['price']):
    if abs(s['price']-current)>current*0.02:  # 排除太接近现价的
        key=round(s['price']/5)*5  # 按 5 元区间去重
        if key not in seen:
            seen.add(key)
            unique_supports.append(s)

t1=time.time()

md=[]
md.append("# 📍 信维通信 (300136) 支撑位分析\n\n")
md.append("**分析时间**: "+datetime.now().strftime('%H:%M:%S')+"  **耗时**: "+str(int((t1-t0)*1000))+"ms\n\n---\n\n")

md.append("## 🔄 当前状态\n\n| 项目 | 数值 |\n|------|------|\n")
md.append("| 现价 | "+str(round(current,2))+"元 |\n")
md.append("| 今日涨跌 | "+str(round(p['change_pct'],2))+"% |\n")
md.append("| 20 日低点 | "+str(round(s20,2))+"元 |\n")
md.append("| 60 日低点 | "+str(round(s60,2))+"元 |\n\n")

md.append("## 📍 下一个支撑位\n\n")

# 找出下一个支撑位
next_support=None
for s in unique_supports:
    if s['price']<current and (next_support is None or s['price']>next_support['price']):
        next_support=s

if next_support:
    md.append("| 位置 | 价格 | 状态 |\n|------|------|------|\n")
    md.append("| **下一个支撑** | **"+str(round(next_support['price'],2))+"元** | ⚠️ 在下方 |\n")
    md.append("| 距离现价 | "+str(round((current-next_support['price'])/current*100,2))+"% |\n")
    md.append("| 支撑强度 | "+str(next_support['strength'])+"次测试 |\n\n")
    
    md.append("## 📊 支撑位列表\n\n| 排名 | 价格 | 距离 | 强度 | 说明 |\n|------|------|------|------|------|\n")
    for i,s in enumerate(unique_supports[:5],1):
        dist=round((current-s['price'])/current*100,2)
        strength="🟢强" if s['strength']>=5 else "🟡中" if s['strength']>=3 else "🔴弱"
        status="⚠️ 已跌破" if s['price']<s60 else "📍 关键位"
        md.append("| "+str(i)+" | "+str(round(s['price'],2))+"元 | "+str(dist)+"% | "+strength+" | "+status+" |\n")
else:
    md.append("⚠️ **下方无明显历史支撑位**\n\n")
    md.append("下一个支撑可能在:\n")
    md.append("- 60 日低点："+str(round(s60,2))+"元\n")
    md.append("- 心理关口：65 元/60 元\n\n")

md.append("\n## 💡 操作建议\n\n")
if next_support:
    md.append("1. **若持有**: 关注"+str(round(next_support['price'],2))+"元支撑，跌破可能加速\n")
    md.append("2. **若想建仓**: 等待"+str(round(next_support['price'],2))+"元附近企稳信号\n")
    md.append("3. **止损位**: "+str(round(current*0.95,2))+"元 (现价下方 5%)\n")
else:
    md.append("1. **无明确支撑**: 派发期可能继续下跌\n")
    md.append("2. **建议**: 等待明确企稳信号再考虑建仓\n")

md.append("\n---\n*耗时:"+str(int((t1-t0)*1000))+"ms*\n")

with open('xw_support.md','w',encoding='utf-8') as f:f.write(''.join(md))
with open('out.txt','w',encoding='utf-8') as f:
    f.write("信维通信支撑位分析\n")
    f.write("现价:"+str(round(current,2))+"元\n")
    if next_support:
        f.write("下一支撑:"+str(round(next_support['price'],2))+"元\n")
        f.write("距离:"+str(round((current-next_support['price'])/current*100,2))+"%\n")
    else:
        f.write("下一支撑:无明显历史支撑\n")
        f.write("关注:65 元/60 元心理关口\n")
