#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将军 v3.2 深度分析报告
生成完整的威科夫分析报告（Markdown 格式）
"""

import json
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from technical_indicators import TechnicalIndicators
from signal_detection import SignalDetector
from volume_price_analysis import VolumePriceAnalyzer

watchlist = [
    {'code': '600498', 'name': '烽火通信'},
    {'code': '300136', 'name': '信维通信'}
]

def analyze_stock(code, name):
    """深度分析单只股票"""
    ds = HighSpeedDataSource()
    kline = ds.get_sina_kline_fast(code, 60)  # 60 根 K 线
    price = ds.get_tencent_price_fast(code)
    
    if not kline or not price:
        return None
    
    # 技术指标
    tech = TechnicalIndicators.calculate_all_indicators(kline)
    
    # 威科夫信号
    detector = SignalDetector(kline)
    detector.scan_all_signals()
    stage = detector.determine_stage()
    
    # 量价分析
    vp = VolumePriceAnalyzer(kline)
    vp_report = vp.generate_volume_price_report()
    
    # 关键位置
    current = price['price']
    recent_high = max(k['high'] for k in kline[-20:])
    recent_low = min(k['low'] for k in kline[-20:])
    
    # 评分
    score = tech['summary']['score']
    if 'Markup' in stage: score += 10
    if vp_report['overall'].get('judgment') == '看涨': score += 10
    elif vp_report['overall'].get('judgment') == '看跌': score -= 10
    score = min(100, max(0, score))
    
    # 操作建议
    if score >= 70:
        action = '买入/持有'
        position = '70-100%'
        risk = '低'
    elif score >= 50:
        action = '观望'
        position = '30-50%'
        risk = '中'
    else:
        action = '卖出/观望'
        position = '0-20%'
        risk = '高'
    
    return {
        'name': name,
        'code': code,
        'price': current,
        'change_pct': price['change_pct'],
        'volume': price.get('volume', 0),
        'stage': stage,
        'tech_score': tech['summary']['score'],
        'final_score': score,
        'action': action,
        'position': position,
        'risk': risk,
        'resistance': recent_high,
        'support': recent_low,
        'signals': detector.signals,
        'signal_count': len(detector.signals),
        'volume_price': vp_report['overall'].get('judgment', 'N/A'),
        'volume_analysis': vp_report,
        'tech_indicators': tech
    }

def generate_full_report():
    """生成完整分析报告"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    report_data = {
        'timestamp': timestamp,
        'stocks': []
    }
    
    for stock in watchlist:
        result = analyze_stock(stock['code'], stock['name'])
        if result:
            report_data['stocks'].append(result)
    
    # 生成 Markdown 报告
    md = []
    md.append("# 将军 v3.2 深度分析报告")
    md.append(f"\n**报告时间**: {timestamp}")
    md.append(f"**监控标的**: {len(watchlist)}只")
    md.append(f"**数据来源**: 新浪财经 + 腾讯财经")
    md.append("\n---\n")
    
    # 综合评分表
    md.append("## 📊 综合评分总览\n")
    md.append("| 代码 | 名称 | 现价 | 涨跌幅 | 技术分 | 综合分 | 阶段 | 量价 | 建议 | 风险 |")
    md.append("|------|------|------|--------|--------|--------|------|------|------|------|")
    
    for s in report_data['stocks']:
        md.append(f"| {s['code']} | {s['name']} | {s['price']:.2f} | {s['change_pct']:+.2f}% | {s['tech_score']} | {s['final_score']} | {s['stage'].split()[0]} | {s['volume_price']} | {s['action']} | {s['risk']} |")
    
    md.append("\n---\n")
    
    # 个股详细分析
    for s in report_data['stocks']:
        md.append(f"## 📈 {s['code']} - {s['name']}\n")
        md.append("### 实时数据")
        md.append(f"- **当前价**: {s['price']:.2f}元")
        md.append(f"- **涨跌幅**: {s['change_pct']:+.2f}%")
        md.append(f"- **20 日最高**: {s['resistance']:.2f}元")
        md.append(f"- **20 日最低**: {s['support']:.2f}元\n")
        
        md.append("### 威科夫阶段分析")
        md.append(f"**阶段判断**: {s['stage']}")
        md.append(f"**信号数量**: {s['signal_count']}个\n")
        
        if s['signals']:
            md.append("**信号序列**:")
            for sig in s['signals'][-5:]:  # 最近 5 个信号
                md.append(f"- {sig}")
            md.append("")
        
        md.append("### 技术指标")
        summary = s['tech_indicators']['summary']
        md.append(f"- **趋势评分**: {summary.get('trend_score', 'N/A')}")
        md.append(f"- **动量评分**: {summary.get('momentum_score', 'N/A')}")
        md.append(f"- **总体评分**: {summary.get('score', 'N/A')}/100\n")
        
        md.append("### 量价关系")
        md.append(f"**判断**: {s['volume_price']}")
        if 'recent' in s['volume_analysis']:
            recent = s['volume_analysis']['recent']
            md.append(f"- 价格趋势：{recent.get('price_trend', 'N/A')}")
            md.append(f"- 成交量趋势：{recent.get('volume_trend', 'N/A')}")
        md.append("")
        
        md.append("### 关键位置")
        md.append(f"- **强阻力**: {s['resistance']:.2f}元")
        md.append(f"- **强支撑**: {s['support']:.2f}元\n")
        
        md.append("### 交易策略")
        md.append(f"- **操作建议**: {s['action']}")
        md.append(f"- **仓位建议**: {s['position']}")
        md.append(f"- **风险等级**: {s['risk']}")
        md.append(f"- **综合评分**: {s['final_score']}/100\n")
        
        md.append("---\n")
    
    # 总结
    md.append("## 💡 总结与建议\n")
    
    best = max(report_data['stocks'], key=lambda x: x['final_score'])
    worst = min(report_data['stocks'], key=lambda x: x['final_score'])
    
    md.append(f"🟢 **最强标的**: {best['name']} ({best['code']}) - {best['final_score']}分")
    md.append(f"   - 建议：{best['action']}，仓位{best['position']}")
    md.append(f"   - 风险等级：{best['risk']}\n")
    
    md.append(f"🔴 **最弱标的**: {worst['name']} ({worst['code']}) - {worst['final_score']}分")
    md.append(f"   - 建议：{worst['action']}，仓位{worst['position']}")
    md.append(f"   - 风险等级：{worst['risk']}\n")
    
    md.append("**配置建议**:")
    high_score = [s for s in report_data['stocks'] if s['final_score'] >= 70]
    mid_score = [s for s in report_data['stocks'] if 50 <= s['final_score'] < 70]
    low_score = [s for s in report_data['stocks'] if s['final_score'] < 50]
    
    if high_score:
        md.append(f"- 重点配置 ({len(high_score)}只): {', '.join([s['name'] for s in high_score])}")
    if mid_score:
        md.append(f"- 适度配置 ({len(mid_score)}只): {', '.join([s['name'] for s in mid_score])}")
    if low_score:
        md.append(f"- 规避/观望 ({len(low_score)}只): {', '.join([s['name'] for s in low_score])}")
    
    md.append("\n---\n")
    md.append("*报告由将军 v3.2 系统自动生成*")
    
    # 保存文件
    md_filename = f"general_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    with open(md_filename, 'w', encoding='utf-8') as f:
        f.write('\n'.join(md))
    
    json_filename = f"general_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(json_filename, 'w', encoding='utf-8') as f:
        json.dump(report_data, f, ensure_ascii=False, indent=2)
    
    # 输出摘要
    summary_lines = [
        f"报告生成完成!",
        f"Markdown: {md_filename}",
        f"JSON: {json_filename}",
        f"\n综合评分:",
    ]
    for s in report_data['stocks']:
        summary_lines.append(f"{s['code']} {s['name']}: {s['final_score']}/100 - {s['action']}")
    
    with open('analysis_summary.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(summary_lines))
    
    return md_filename, json_filename

if __name__ == '__main__':
    md_file, json_file = generate_full_report()
    print(f"OK|{md_file}|{json_file}")
