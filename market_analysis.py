#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大盘分析 - 上证指数、深证成指、创业板指
"""

import json
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

# 大盘指数代码
indices = [
    {'code': '000001', 'name': '上证指数', 'source': 'sina'},
    {'code': '399001', 'name': '深证成指', 'source': 'sina'},
    {'code': '399006', 'name': '创业板指', 'source': 'sina'}
]

def get_index_data(code):
    """获取指数数据"""
    ds = HighSpeedDataSource()
    kline = ds.get_sina_kline_fast(code, 60)
    
    # 获取实时价格
    try:
        url = f"http://hq.sinajs.cn/list={code}"
        if code == '000001':
            url = "http://hq.sinajs.cn/list=s_sh000001"
        elif code == '399001':
            url = "http://hq.sinajs.cn/list=s_sz399001"
        elif code == '399006':
            url = "http://hq.sinajs.cn/list=s_sz399006"
        
        import urllib.request
        req = urllib.request.urlopen(url, timeout=5)
        data = req.read().decode('gbk')
        parts = data.split('=')[1].strip('"').split(',')
        price = float(parts[3])
        prev_close = float(parts[2])
        change_pct = ((price - prev_close) / prev_close) * 100
        return kline, {'price': price, 'change_pct': change_pct}
    except:
        return kline, None

def analyze_index(name, kline, price_data):
    """分析指数"""
    if not kline or not price_data:
        return None
    
    tech = TechnicalIndicators.calculate_all_indicators(kline)
    detector = SignalDetector(kline)
    detector.scan_all_signals()
    stage = detector.determine_stage()
    vp = VolumePriceAnalyzer(kline)
    overall = vp.generate_volume_price_report().get('overall', {})
    
    current = price_data['price']
    r1 = max(k['high'] for k in kline[-20:])
    s1 = min(k['low'] for k in kline[-20:])
    
    score = tech['summary']['score']
    if 'Markup' in stage: score += 10
    if overall.get('judgment') == '看涨': score += 10
    elif overall.get('judgment') == '看跌': score -= 10
    score = min(100, max(0, score))
    
    sentiment = '多头' if score >= 60 else '中性' if score >= 40 else '空头'
    
    return {
        'name': name, 'price': current, 'change': price_data['change_pct'],
        'stage': stage, 'tech': tech['summary']['score'], 'vp': overall.get('judgment', 'N/A'),
        'score': score, 'sentiment': sentiment,
        'r1': r1, 's1': s1, 'signals': len(detector.signals)
    }

# 生成分析
timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
results = []

for idx in indices:
    kline, price = get_index_data(idx['code'])
    result = analyze_index(idx['name'], kline, price)
    if result:
        results.append(result)

# 生成 Markdown 报告
md = []
md.append("# 大盘分析报告\n")
md.append(f"**报告时间**: {timestamp}\n")
md.append("---\n")

md.append("## 📊 三大指数概览\n")
md.append("| 指数 | 现价 | 涨跌幅 | 评分 | 阶段 | 量价 | 情绪 |")
md.append("|------|------|--------|------|------|------|------|")
for r in results:
    md.append(f"| {r['name']} | {r['price']:.2f} | {r['change']:+.2f}% | {r['score']} | {r['stage'].split()[0]} | {r['vp']} | {r['sentiment']} |")

md.append("\n---\n")

for r in results:
    md.append(f"## 📈 {r['name']}\n")
    md.append(f"- **现价**: {r['price']:.2f}")
    md.append(f"- **涨跌幅**: {r['change']:+.2f}%")
    md.append(f"- **综合评分**: {r['score']}/100")
    md.append(f"- **威科夫阶段**: {r['stage']}")
    md.append(f"- **量价关系**: {r['vp']}")
    md.append(f"- **市场情绪**: {r['sentiment']}")
    md.append(f"- **阻力位**: {r['r1']:.2f}")
    md.append(f"- **支撑位**: {r['s1']:.2f}")
    md.append(f"- **信号数**: {r['signals']}个\n")

md.append("---\n")
md.append("## 💡 市场总结\n")

avg_score = sum(r['score'] for r in results) / len(results)
market_sentiment = '偏多' if avg_score >= 60 else '震荡' if avg_score >= 40 else '偏空'

md.append(f"**平均评分**: {avg_score:.1f}/100\n")
md.append(f"**整体情绪**: {market_sentiment}\n")

best = max(results, key=lambda x: x['score'])
worst = min(results, key=lambda x: x['score'])

md.append(f"🟢 **最强指数**: {best['name']} ({best['score']}分, {best['change']:+.2f}%)")
md.append(f"🔴 **最弱指数**: {worst['name']} ({worst['score']}分, {worst['change']:+.2f}%)\n")

md.append("**操作建议**:")
if avg_score >= 60:
    md.append("- 市场偏多，可适当参与个股机会")
elif avg_score >= 40:
    md.append("- 市场震荡，控制仓位，精选个股")
else:
    md.append("- 市场偏空，谨慎观望，降低仓位")

# 保存
md_fn = f"market_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
with open(md_fn, 'w', encoding='utf-8') as f:
    f.write('\n'.join(md))

json_fn = f"market_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(json_fn, 'w', encoding='utf-8') as f:
    json.dump({'timestamp': timestamp, 'indices': results}, f, ensure_ascii=False, indent=2)

with open('market_summary.txt', 'w', encoding='utf-8') as f:
    f.write(f"大盘分析完成 ({timestamp})\n")
    f.write(f"平均评分：{avg_score:.1f}/100\n")
    f.write(f"整体情绪：{market_sentiment}\n\n")
    for r in results:
        f.write(f"{r['name']}: {r['price']:.2f} ({r['change']:+.2f}%) | {r['score']}/100 | {r['sentiment']}\n")

print(f"\n完成！报告：{md_fn}")
