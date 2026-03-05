#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大盘分析 - 简化版
"""

import json
import urllib.request
from datetime import datetime

def get_index_data(code, name):
    """获取指数数据"""
    try:
        if code == '000001':
            url = "http://hq.sinajs.cn/list=s_sh000001"
        elif code == '399001':
            url = "http://hq.sinajs.cn/list=s_sz399001"
        elif code == '399006':
            url = "http://hq.sinajs.cn/list=s_sz399006"
        else:
            return None
        
        req = urllib.request.urlopen(url, timeout=5)
        data = req.read().decode('gbk')
        # 解析：var hq_str_s_sh000001="名称，当前，昨收，开盘，最高，最低..."
        parts = data.split('=')[1].strip('"').split(',')
        if len(parts) < 4:
            return None
        
        current_name = parts[0]
        current = float(parts[3]) if parts[3] else 0
        prev_close = float(parts[2]) if parts[2] else 0
        high = float(parts[4]) if parts[4] else 0
        low = float(parts[5]) if parts[5] else 0
        volume = float(parts[8]) if parts[8] else 0
        amount = float(parts[9]) if parts[9] else 0
        
        change = current - prev_close
        change_pct = (change / prev_close) * 100 if prev_close else 0
        
        return {
            'name': name,
            'code': code,
            'price': current,
            'change': change,
            'change_pct': change_pct,
            'high': high,
            'low': low,
            'volume': volume,
            'amount': amount
        }
    except Exception as e:
        return None

indices = [
    {'code': '000001', 'name': '上证指数'},
    {'code': '399001', 'name': '深证成指'},
    {'code': '399006', 'name': '创业板指'}
]

timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
results = []

for idx in indices:
    data = get_index_data(idx['code'], idx['name'])
    if data:
        results.append(data)

# 生成报告
md = []
md.append("# 大盘分析报告\n")
md.append(f"**报告时间**: {timestamp}\n")
md.append("---\n")

md.append("## 📊 三大指数概览\n")
md.append("| 指数 | 现价 | 涨跌额 | 涨跌幅 | 最高 | 最低 |")
md.append("|------|------|--------|--------|------|------|")

for r in results:
    md.append(f"| {r['name']} | {r['price']:.2f} | {r['change']:+.2f} | {r['change_pct']:+.2f}% | {r['high']:.2f} | {r['low']:.2f} |")

md.append("\n---\n")
md.append("## 💡 市场总结\n")

if results:
    avg_change = sum(r['change_pct'] for r in results) / len(results)
    sentiment = '偏多' if avg_change > 0.5 else '震荡' if avg_change > -0.5 else '偏空'
    
    md.append(f"**平均涨跌**: {avg_change:+.2f}%\n")
    md.append(f"**市场情绪**: {sentiment}\n")
    
    best = max(results, key=lambda x: x['change_pct'])
    worst = min(results, key=lambda x: x['change_pct'])
    
    md.append(f"🟢 **最强**: {best['name']} ({best['change_pct']:+.2f}%)\n")
    md.append(f"🔴 **最弱**: {worst['name']} ({worst['change_pct']:+.2f}%)\n")
    
    md.append("**操作建议**:\n")
    if avg_change > 0.5:
        md.append("- 市场偏多，可适当参与个股机会")
    elif avg_change > -0.5:
        md.append("- 市场震荡，控制仓位，精选个股")
    else:
        md.append("- 市场偏空，谨慎观望，降低仓位")

# 保存
md_fn = f"market_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
with open(md_fn, 'w', encoding='utf-8') as f:
    f.write('\n'.join(md))

json_fn = f"market_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(json_fn, 'w', encoding='utf-8') as f:
    json.dump({'timestamp': timestamp, 'indices': results}, f, ensure_ascii=False, indent=2)

with open('market_simple_summary.txt', 'w', encoding='utf-8') as f:
    f.write(f"大盘分析 ({timestamp})\n\n")
    for r in results:
        f.write(f"{r['name']}: {r['price']:.2f} ({r['change_pct']:+.2f}%)\n")
