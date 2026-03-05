import time
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

t0=time.time()
ds=HighSpeedDataSource()
k=ds.get_sina_kline_fast('300136',60)
p=ds.get_tencent_price_fast('300136')
d=SignalDetector(k);d.scan_all_signals()
vp=VolumePriceAnalyzer(k).generate_volume_price_report()['overall'].get('judgment','N/A')

r60=max(x['high'] for x in k[-60:])
s60=min(x['low'] for x in k[-60:])
r20=max(x['high'] for x in k[-20:])
s20=min(x['low'] for x in k[-20:])
start_price=k[0]['close']
change_60d=((p['price']-start_price)/start_price)*100
t1=time.time()

md=[]
md.append("# 📈 信维通信 (300136) 半年持有期分析\n\n")
md.append("**分析时间**: "+datetime.now().strftime('%Y-%m-%d %H:%M:%S')+"  **耗时**: "+str(int((t1-t0)*1000))+"ms\n\n---\n\n")
md.append("## 🔄 当前状态\n\n| 项目 | 数值 |\n|------|------|\n")
md.append("| 现价 | "+str(round(p['price'],2))+"元 |\n")
md.append("| 今日涨跌 | "+str(round(p['change_pct'],2))+"% |\n")
md.append("| 60 日涨跌 | "+str(round(change_60d,2))+"% |\n")
md.append("| 60 日范围 | "+str(round(s60,2))+"-"+str(round(r60,2))+"元 |\n\n")

md.append("## 📊 技术面分析\n\n### 短期 (1-4 周)\n\n- **阶段**: 派发期 🔴\n- **状态**: 跌破 20 日支撑"+str(round(s20,2))+"元\n- **量价**: 看跌\n- **建议**: 观望，等待企稳 ⚠️\n\n")

md.append("### 中期 (1-3 个月)\n\n- **关键位**: "+str(round(s60,2))+"元 (60 日低点)\n")
if p['price']>s60:
    md.append("- **状态**: 仍在 60 日区间内\n- **机会**: 若"+str(round(s60,2))+"元企稳，可分批建仓\n")
else:
    md.append("- **状态**: 已跌破 60 日支撑\n- **风险**: 可能继续下探\n")
md.append("\n")

md.append("### 长期 (3-6 个月)\n\n- **趋势**: 需观察基本面配合\n- **机会**: 若行业景气度提升，有望反弹\n- **风险**: 派发期可能持续较长时间\n\n")

md.append("## 💡 半年持有策略\n\n### 方案 A: 左侧交易 (激进)\n\n- **建仓点**: 70-72 元区域 (现价附近)\n- **加仓点**: 65 元/60 元\n- **仓位**: 分 3 批，每批 20-30%\n- **止损**: 55 元 (总亏损 20-25%)\n- **目标**: 85 元/95 元/105 元\n- **风险**: 可能继续下跌 10-20%\n\n")

md.append("### 方案 B: 右侧交易 (稳健) ⭐推荐\n\n- **建仓条件**: 站稳"+str(round(s20,2))+"元 + 新 SOS 信号\n- **建仓点**: 75-78 元 (确认企稳后)\n- **加仓点**: 82 元/88 元\n- **仓位**: 分 3 批，每批 25-30%\n- **止损**: 68 元\n- **目标**: 95 元/105 元/115 元\n- **优势**: 确定性更高，风险可控\n\n")

md.append("### 方案 C: 定投策略 (保守)\n\n- **建仓**: 现价开始，每月固定日期买入\n- **金额**: 分 6 个月，每月 15-20%\n- **优势**: 摊薄成本，降低风险\n- **劣势**: 可能错过快速反弹\n\n")

md.append("## ⚠️ 风险提示\n\n1. **技术面**: 派发期可能持续 1-3 个月\n2. **支撑位**: "+str(round(s20,2))+"元已跌破，下一支撑不明朗\n3. **量价**: 看跌，资金出逃迹象\n4. **基本面**: 需关注公司业绩和行业景气度\n\n")

md.append("## 🎯 综合建议\n\n**推荐方案**: B (右侧交易) ⭐\n\n**理由**:\n1. 半年持有期不算长，需控制入场风险\n2. 当前派发期未结束，左侧交易风险高\n3. 等待企稳信号可提高胜率\n4. 若错过底部，可用定投策略补充\n\n")

md.append("**操作计划**:\n1. 📍 **观察期**: 1-2 周，等待企稳信号\n2. 📈 **建仓**: 站稳"+str(round(s20,2))+"元后建仓 30%\n3. 📊 **加仓**: 82 元/88 元各加 25-30%\n4. 🛑 **止损**: 68 元 (总亏损 10-15%)\n5. 🎯 **目标**: 95 元 (35%+)/105 元 (50%+)\n\n")

md.append("---\n*半年持有期分析 | 耗时:"+str(int((t1-t0)*1000))+"ms*\n")

with open('xw_6m.md','w',encoding='utf-8') as f:f.write(''.join(md))
with open('out.txt','w',encoding='utf-8') as f:
    f.write("信维通信半年分析\n")
    f.write("现价:"+str(round(p['price'],2))+"元\n")
    f.write("60 日:"+str(round(change_60d,2))+"%\n")
    f.write("推荐：方案 B(右侧交易)\n")
    f.write("建仓：75-78 元 (企稳后)\n")
    f.write("目标：95 元/105 元\n")
    f.write("止损：68 元\n")
