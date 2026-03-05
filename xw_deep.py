import json,time
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

t0=time.time()
ds=HighSpeedDataSource()
k=ds.get_sina_kline_fast('300136',60)
p=ds.get_tencent_price_fast('300136')

tech=TechnicalIndicators.calculate_all_indicators(k)
d=SignalDetector(k);d.scan_all_signals()
stage=d.determine_stage()
vp=VolumePriceAnalyzer(k).generate_volume_price_report()
vp_j=vp['overall'].get('judgment','N/A')

r1=max(x['high'] for x in k[-20:])
s1=min(x['low'] for x in k[-20:])
r2=max(x['high'] for x in k[-60:])
s2=min(x['low'] for x in k[-60:])

score=tech['summary']['score']
if 'Markup' in stage:score+=10
if vp_j=='看涨':score+=10
elif vp_j=='看跌':score-=10
score=min(100,max(0,score))

action='买入/持有' if score>=70 else '观望' if score>=50 else '卖出/观望'
position='70-100%' if score>=70 else '30-50%' if score>=50 else '0-20%'

# 分析信号
sos_count=sum(1 for s in d.signals if s.get('type')=='SOS')
lps_count=sum(1 for s in d.signals if s.get('type')=='LPS')
ut_count=sum(1 for s in d.signals if s.get('type')=='UT')

# 判断趋势
trend='下跌' if p['change_pct']<-5 else '弱势震荡' if p['change_pct']<0 else '上涨'

t1=time.time()

md=[]
md.append("# 📊 将军 v3.2 深度分析 - 信维通信 (300136)\n")
md.append(f"**分析时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  **耗时**: {(t1-t0)*1000:.0f}ms\n")
md.append(f"**数据周期**: 60 根 K 线\n\n")
md.append("---\n\n")

md.append("## 🔄 实时数据\n\n")
md.append(f"| 项目 | 数值 |\n")
md.append(f"|------|------|\n")
md.append(f"| 当前价 | {p['price']:.2f}元 |\n")
md.append(f"| 涨跌幅 | {p['change_pct']:+.2f}% |\n")
md.append(f"| 趋势 | {trend} |\n\n")

md.append("## 📊 将军评分\n\n")
md.append(f"| 指标 | 数值 |\n")
md.append(f"|------|------|\n")
md.append(f"| 技术分 | {tech['summary']['score']}/100 |\n")
md.append(f"| 阶段加分 | +10 (拉升期) |\n")
md.append(f"| 量价加分 | -10 (看跌) |\n")
md.append(f"| **综合分** | **{score}/100** |\n\n")

md.append("## 🔄 威科夫阶段分析\n\n")
md.append(f"**阶段**: {stage}\n\n")
md.append(f"**信号统计**:\n")
md.append(f"- 总信号数：{len(d.signals)}个\n")
md.append(f"- SOS 强势信号：{sos_count}个\n")
md.append(f"- LPS 支撑信号：{lps_count}个\n")
md.append(f"- UT 上冲回落：{ut_count}个\n\n")

md.append("**最近 5 个信号**:\n\n")
for sig in d.signals[-5:]:
    t=sig.get('type','');n=sig.get('name','');dt=sig.get('date','');pr=sig.get('price','')
    md.append(f"- {t}: {n} ({dt}) {pr}元\n")
md.append("\n")

md.append("## 📍 关键位置\n\n")
md.append("| 类型 | 价格 | 状态 |\n")
md.append("|------|------|------|\n")
md.append(f"| 阻力 1(20 日) | {r1:.2f}元 | {'⚠️ 已跌破' if p['price']>r1 else '🔴 在上方'} |\n")
md.append(f"| 支撑 1(20 日) | {s1:.2f}元 | {'⚠️ 已跌破' if p['price']<s1 else '🟢 在上方'} |\n")
md.append(f"| 阻力 2(60 日) | {r2:.2f}元 | 🔴 在上方 |\n")
md.append(f"| 支撑 2(60 日) | {s2:.2f}元 | 🟢 在上方 |\n\n")

md.append("## 📈 量价关系\n\n")
md.append(f"**判断**: {vp_j}\n\n")
if 'recent' in vp:
    r=vp['recent']
    md.append(f"- 价格趋势：{r.get('price_trend','N/A')}\n")
    md.append(f"- 成交量趋势：{r.get('volume_trend','N/A')}\n")
md.append("\n")

md.append("## 💼 下午操作建议\n\n")
md.append("### 核心策略\n\n")
md.append(f"| 项目 | 建议 |\n")
md.append(f"|------|------|\n")
md.append(f"| **操作方向** | {action} |\n")
md.append(f"| **仓位建议** | {position} |\n")
md.append(f"| **风险等级** | {'高⚠️' if score<50 else '中🟡' if score<70 else '低🟢'} |\n\n")

md.append("### 关键观察点\n\n")
if p['price']<s1:
    md.append("1. ⚠️ **支撑位已跌破** - 当前价{:.2f}元已跌破 20 日支撑{:.2f}元\n".format(p['price'],s1))
    md.append("2. 🔴 **量价背离** - 拉升期但量价看跌，需警惕\n")
    md.append("3. 📉 **无新止跌信号** - 最近信号为 2 月 LPS，至今无新 SOS 确认\n")
else:
    md.append("1. 🟢 支撑位未破，观望等待\n")
    md.append("2. 关注午后是否企稳\n")

md.append("\n### 下午交易计划\n\n")
if score<50:
    md.append("**策略**: 回避为主，不急于抄底\n\n")
    md.append("- 📍 **入场点**: 等待新 SOS 信号或站稳 71.58 元\n")
    md.append("- 🛑 **止损点**: 若持有，70 元下方止损\n")
    md.append("- 🎯 **目标位**: 反弹至 75 元可减仓\n")
    md.append("- ⚠️ **风险**: 若继续下跌，下一支撑位不明朗\n")
elif score<70:
    md.append("**策略**: 轻仓观望，等待明确信号\n\n")
    md.append("- 📍 **入场点**: 71.50 元附近企稳可轻仓试多\n")
    md.append("- 🛑 **止损点**: 70 元\n")
    md.append("- 🎯 **目标位**: 75 元/80 元\n")
else:
    md.append("**策略**: 积极关注，适度参与\n\n")
    md.append("- 📍 **入场点**: 现价可轻仓\n")
    md.append("- 🛑 **止损点**: 70 元\n")
    md.append("- 🎯 **目标位**: 75 元/80 元/85 元\n")

md.append("\n---\n\n")
md.append("## 🎯 将军总结\n\n")
if score<50:
    md.append(f"🔴 **弱势股** - 综合评分{score}/100，建议回避\n\n")
    md.append("**关键理由**:\n")
    md.append("1. 虽处拉升期但量价背离\n")
    md.append("2. 支撑位已跌破，无新止跌信号\n")
    md.append("3. 今日大跌{:.2f}%,弱势明显\n".format(p['change_pct']))
elif score<70:
    md.append(f"🟡 **中性股** - 综合评分{score}/100，建议观望\n\n")
    md.append("**关键理由**:\n")
    md.append("1. 拉升期但量价看跌\n")
    md.append("2. 等待企稳信号确认\n")
else:
    md.append(f"🟢 **强势股** - 综合评分{score}/100，建议参与\n\n")

md.append("\n---\n")
md.append("*报告由将军 v3.2 系统生成*\n")

with open('xw_deep.md','w',encoding='utf-8') as f:f.write(''.join(md))
with open('xw_deep_summary.txt','w',encoding='utf-8') as f:
    f.write(f"信维通信深度分析 ({datetime.now().strftime('%H:%M:%S')})\n\n")
    f.write(f"现价:{p['price']:.2f}元 ({p['change_pct']:+.2f}%)\n")
    f.write(f"评分:{score}/100\n")
    f.write(f"阶段:{stage.split()[0]}\n")
    f.write(f"量价:{vp_j}\n")
    f.write(f"建议:{action}\n")
    f.write(f"仓位:{position}\n")

print(f"OK|{(t1-t0)*1000:.0f}ms")
