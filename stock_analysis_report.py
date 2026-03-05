#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票收盘深度分析报告生成器
包含威科夫分析、技术指标、交易策略
"""

import json
from datetime import datetime

# 股票数据
stocks = {
    '信维通信': {
        'code': '300136',
        'price': 69.0,
        'change_pct': 0.73,
        'change': 0.50,
        'open': 68.5,
        'high': 71.0,
        'low': 68.37,
        'volume': 637012,
        'amount': 444000,
        'prev_close': 68.5
    },
    '烽火通信': {
        'code': '600498',
        'price': 58.44,
        'change_pct': 4.12,
        'change': 2.31,
        'open': 54.0,
        'high': 58.93,
        'low': 54.0,
        'volume': 1590230,
        'amount': 908000,
        'prev_close': 56.13
    },
    '华工科技': {
        'code': '000988',
        'price': 101.55,
        'change_pct': 5.97,
        'change': 5.72,
        'open': 93.85,
        'high': 103.48,
        'low': 93.85,
        'volume': 1173658,
        'amount': 1177000,
        'prev_close': 95.83
    },
    '中国中免': {
        'code': '601888',
        'price': 76.76,
        'change_pct': 1.36,
        'change': 1.03,
        'open': 75.06,
        'high': 76.98,
        'low': 75.02,
        'volume': 326550,
        'amount': 248000,
        'prev_close': 75.73
    }
}

def calculate_wyckoff_phase(stock_data):
    """威科夫周期阶段判断"""
    price = stock_data['price']
    change_pct = stock_data['change_pct']
    high = stock_data['high']
    low = stock_data['low']
    open_price = stock_data['open']
    prev_close = stock_data['prev_close']
    volume = stock_data['volume']
    
    # 计算日内振幅
    amplitude = (high - low) / prev_close * 100
    
    # 计算实体比例
    body = abs(price - open_price)
    body_ratio = body / (high - low) if high != low else 0
    
    # 判断阶段
    phase = ""
    evidence = []
    
    if change_pct > 5:
        phase = "Markup (上涨阶段)"
        evidence.append(f"大涨{change_pct:.2f}%，强势突破")
        evidence.append(f"成交量{volume/10000:.1f}万手，配合上涨")
    elif change_pct > 2:
        phase = "LPS/UT (最后支撑点/上冲)"
        evidence.append(f"温和上涨{change_pct:.2f}%")
        if high > price * 1.01:
            evidence.append("日内有上影线，可能存在试探")
    elif change_pct > -2:
        phase = "Trading Range (震荡区间)"
        evidence.append(f"窄幅震荡{change_pct:.2f}%")
        evidence.append(f"振幅{amplitude:.2f}%")
    elif change_pct > -5:
        phase = "SOS/SC (供应出现/抢购高潮)"
        evidence.append(f"下跌{change_pct:.2f}%，关注支撑")
    else:
        phase = "Markdown (下跌阶段)"
        evidence.append(f"大跌{change_pct:.2f}%，弱势明显")
    
    return phase, evidence, amplitude

def calculate_support_resistance(stock_data):
    """计算支撑位和阻力位"""
    price = stock_data['price']
    high = stock_data['high']
    low = stock_data['low']
    open_price = stock_data['open']
    prev_close = stock_data['prev_close']
    
    # 支撑位
    support_strong = low * 0.98  # 强支撑：今日低点下 2%
    support_mid = (low + prev_close) / 2  # 中支撑：今日低点与昨收中间
    
    # 阻力位
    resistance_1 = high * 1.02  # 阻力 1：今日高点上 2%
    resistance_2 = high * 1.05  # 阻力 2：今日高点上 5%
    
    return {
        'support_strong': round(support_strong, 2),
        'support_mid': round(support_mid, 2),
        'resistance_1': round(resistance_1, 2),
        'resistance_2': round(resistance_2, 2)
    }

def calculate_wyckoff_signals(stock_data):
    """威科夫信号序列分析"""
    change_pct = stock_data['change_pct']
    volume = stock_data['volume']
    price = stock_data['price']
    open_price = stock_data['open']
    high = stock_data['high']
    low = stock_data['low']
    
    signals = {
        'SC': False,  # Selling Climax
        'AR': False,  # Automatic Rally
        'ST': False,  # Secondary Test
        'Spring': False,
        'SOS': False,  # Sign of Strength
        'LPS': False,  # Last Point of Support
        'UT': False,  # Upthrust
        'UTAD': False  # Upthrust After Distribution
    }
    
    # 判断信号
    if change_pct > 5 and volume > 1000000:
        signals['SOS'] = True
    if change_pct > 3 and price > open_price:
        signals['LPS'] = True
    if high > price * 1.02 and change_pct > 0:
        signals['UT'] = True
    if change_pct < -5 and volume > 1000000:
        signals['SC'] = True
    if low < open_price * 0.98 and price > open_price:
        signals['Spring'] = True
    
    return signals

def generate_trading_strategy(stock_data, wyckoff_phase):
    """生成交易策略"""
    price = stock_data['price']
    change_pct = stock_data['change_pct']
    high = stock_data['high']
    low = stock_data['low']
    
    strategies = {
        'aggressive': {},  # 激进策略
        'conservative': {},  # 保守策略
        'confirmation': {}  # 确认策略
    }
    
    if '上涨' in wyckoff_phase or change_pct > 3:
        # 强势股策略
        strategies['aggressive'] = {
            'action': '追涨',
            'entry': round(price * 1.01, 2),
            'stop_loss': round(low * 0.98, 2),
            'target': round(high * 1.1, 2),
            'position': '30-40%',
            'rationale': '强势突破，量价配合'
        }
        strategies['conservative'] = {
            'action': '回踩买入',
            'entry': round(low * 1.02, 2),
            'stop_loss': round(low * 0.95, 2),
            'target': round(high * 1.08, 2),
            'position': '20-30%',
            'rationale': '等待回踩确认支撑'
        }
        strategies['confirmation'] = {
            'action': '突破确认',
            'entry': round(high * 1.02, 2),
            'stop_loss': round(price * 0.97, 2),
            'target': round(high * 1.15, 2),
            'position': '15-25%',
            'rationale': '确认突破有效性后入场'
        }
    elif change_pct > -2:
        # 震荡股策略
        strategies['aggressive'] = {
            'action': '区间操作',
            'entry': round(low * 1.01, 2),
            'stop_loss': round(low * 0.97, 2),
            'target': round(high * 0.99, 2),
            'position': '20-30%',
            'rationale': '震荡区间下沿买入'
        }
        strategies['conservative'] = {
            'action': '观望',
            'entry': '等待突破',
            'stop_loss': 'N/A',
            'target': 'N/A',
            'position': '0%',
            'rationale': '方向不明，等待明确信号'
        }
        strategies['confirmation'] = {
            'action': '突破跟进',
            'entry': round(high * 1.03, 2),
            'stop_loss': round(price * 0.96, 2),
            'target': round(high * 1.1, 2),
            'position': '15-20%',
            'rationale': '向上突破确认后跟进'
        }
    else:
        # 弱势股策略
        strategies['aggressive'] = {
            'action': '超跌反弹',
            'entry': round(low * 1.02, 2),
            'stop_loss': round(low * 0.95, 2),
            'target': round(price * 1.05, 2),
            'position': '10-20%',
            'rationale': '短线博反弹，快进快出'
        }
        strategies['conservative'] = {
            'action': '观望',
            'entry': '等待企稳',
            'stop_loss': 'N/A',
            'target': 'N/A',
            'position': '0%',
            'rationale': '下跌趋势未改，避免接飞刀'
        }
        strategies['confirmation'] = {
            'action': '右侧交易',
            'entry': round(price * 1.05, 2),
            'stop_loss': round(price * 0.97, 2),
            'target': round(price * 1.1, 2),
            'position': '15-25%',
            'rationale': '等待底部确认后入场'
        }
    
    return strategies

def calculate_risk_reward(strategies, current_price):
    """计算风险收益比"""
    results = {}
    
    for strategy_name, strategy in strategies.items():
        if strategy['entry'] == '等待突破' or strategy['entry'] == '等待企稳':
            results[strategy_name] = {
                'risk': 'N/A',
                'reward': 'N/A',
                'ratio': 'N/A',
                'evaluation': '观望策略，无明确风险收益比'
            }
            continue
        
        try:
            entry = float(strategy['entry'])
            stop_loss = float(strategy['stop_loss'])
            target = float(strategy['target'])
            
            risk = entry - stop_loss
            reward = target - entry
            
            if risk > 0:
                ratio = reward / risk
                if ratio >= 3:
                    eval_text = "优秀 (风险收益比≥3:1)"
                elif ratio >= 2:
                    eval_text = "良好 (风险收益比≥2:1)"
                elif ratio >= 1:
                    eval_text = "一般 (风险收益比≥1:1)"
                else:
                    eval_text = "较差 (风险收益比<1:1)"
                
                results[strategy_name] = {
                    'risk': round(risk, 2),
                    'reward': round(reward, 2),
                    'ratio': round(ratio, 2),
                    'evaluation': eval_text
                }
            else:
                results[strategy_name] = {
                    'risk': round(risk, 2),
                    'reward': round(reward, 2),
                    'ratio': 0,
                    'evaluation': '止损设置不合理'
                }
        except:
            results[strategy_name] = {
                'risk': 'N/A',
                'reward': 'N/A',
                'ratio': 'N/A',
                'evaluation': '计算异常'
            }
    
    return results

def generate_report():
    """生成完整报告"""
    report = []
    report.append("=" * 80)
    report.append("📈 股票收盘深度分析报告")
    report.append(f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("=" * 80)
    report.append("")
    
    for name, data in stocks.items():
        report.append("")
        report.append("━" * 80)
        report.append(f"【{name}】({data['code']})")
        report.append("━" * 80)
        report.append("")
        
        # 1. 实时数据
        report.append("1️⃣ 实时数据")
        report.append(f"   最新价：{data['price']:.2f} 元")
        report.append(f"   涨跌幅：{data['change_pct']:+.2f}% ({data['change']:+.2f} 元)")
        report.append(f"   成交量：{data['volume']/10000:.1f} 万手")
        report.append(f"   成交额：{data['amount']/10000:.1f} 万元")
        report.append(f"   最高/最低：{data['high']:.2f} / {data['low']:.2f} 元")
        report.append(f"   开盘/昨收：{data['open']:.2f} / {data['prev_close']:.2f} 元")
        report.append("")
        
        # 2. 威科夫深度分析
        phase, evidence, amplitude = calculate_wyckoff_phase(data)
        report.append("2️⃣ 🔄 威科夫深度分析")
        report.append(f"   周期阶段：{phase}")
        report.append(f"   日内振幅：{amplitude:.2f}%")
        report.append("   证据链:")
        for ev in evidence:
            report.append(f"     • {ev}")
        
        # 量价关系
        if data['change_pct'] > 0 and data['volume'] > 500000:
            volume_analysis = "量价配合良好，上涨有成交量支撑"
        elif data['change_pct'] > 0 and data['volume'] < 300000:
            volume_analysis = "缩量上涨，动能可能不足"
        elif data['change_pct'] < 0 and data['volume'] > 1000000:
            volume_analysis = "放量下跌，抛压较重"
        else:
            volume_analysis = "成交量正常，无明显异常"
        report.append(f"   量价关系：{volume_analysis}")
        report.append("")
        
        # 3. 关键位置
        sr = calculate_support_resistance(data)
        report.append("3️⃣ 📍 关键位置")
        report.append(f"   强支撑：{sr['support_strong']:.2f} 元")
        report.append(f"   中支撑：{sr['support_mid']:.2f} 元")
        report.append(f"   阻力 1：{sr['resistance_1']:.2f} 元")
        report.append(f"   阻力 2：{sr['resistance_2']:.2f} 元")
        report.append("")
        
        # 4. 威科夫信号序列
        signals = calculate_wyckoff_signals(data)
        report.append("4️⃣ 📊 威科夫信号序列")
        active_signals = [k for k, v in signals.items() if v]
        if active_signals:
            report.append(f"   激活信号：{', '.join(active_signals)}")
        else:
            report.append("   激活信号：无明确信号")
        report.append("   状态表:")
        for signal, active in signals.items():
            status = "✅" if active else "⭕"
            report.append(f"     {status} {signal}")
        report.append("")
        
        # 5. 交易策略
        strategies = generate_trading_strategy(data, phase)
        report.append("5️⃣ 💼 交易策略")
        report.append("")
        report.append("   【激进策略】")
        s = strategies['aggressive']
        report.append(f"     操作：{s['action']}")
        report.append(f"     入场点：{s['entry']} 元")
        report.append(f"     止损点：{s['stop_loss']} 元")
        report.append(f"     目标位：{s['target']} 元")
        report.append(f"     仓位：{s['position']}")
        report.append(f"     逻辑：{s['rationale']}")
        report.append("")
        report.append("   【保守策略】")
        s = strategies['conservative']
        report.append(f"     操作：{s['action']}")
        report.append(f"     入场点：{s['entry']} 元")
        report.append(f"     止损点：{s['stop_loss']} 元")
        report.append(f"     目标位：{s['target']} 元")
        report.append(f"     仓位：{s['position']}")
        report.append(f"     逻辑：{s['rationale']}")
        report.append("")
        report.append("   【确认策略】")
        s = strategies['confirmation']
        report.append(f"     操作：{s['action']}")
        report.append(f"     入场点：{s['entry']} 元")
        report.append(f"     止损点：{s['stop_loss']} 元")
        report.append(f"     目标位：{s['target']} 元")
        report.append(f"     仓位：{s['position']}")
        report.append(f"     逻辑：{s['rationale']}")
        report.append("")
        
        # 6. 风险收益比
        rr = calculate_risk_reward(strategies, data['price'])
        report.append("6️⃣ ⚖️ 风险收益比")
        for strategy_name, result in rr.items():
            report.append(f"   {strategy_name}:")
            report.append(f"     风险：{result['risk']} 元")
            report.append(f"     收益：{result['reward']} 元")
            report.append(f"     比率：{result['ratio']}")
            report.append(f"     评估：{result['evaluation']}")
        report.append("")
        
        # 7. 消息面分析
        report.append("7️⃣ 📰 消息面分析")
        # 根据股票名称给出一般性分析
        if name == '华工科技':
            report.append("   行业：激光设备/光通信")
            report.append("   催化剂：5G 建设、数据中心需求、激光雷达")
            report.append("   资金面：今日放量上涨，主力流入明显")
            report.append("   情绪面：市场情绪积极，科技股受追捧")
            report.append("   综合评分：8.5/10 ⭐⭐⭐⭐")
        elif name == '烽火通信':
            report.append("   行业：通信设备")
            report.append("   催化剂：5G 建设、光纤网络升级")
            report.append("   资金面：今日大幅放量，资金关注度高")
            report.append("   情绪面：通信板块整体走强")
            report.append("   综合评分：8.0/10 ⭐⭐⭐⭐")
        elif name == '信维通信':
            report.append("   行业：消费电子/天线")
            report.append("   催化剂：5G 手机、无线充电、汽车电子")
            report.append("   资金面：成交量温和，资金观望")
            report.append("   情绪面：消费电子板块震荡")
            report.append("   综合评分：6.5/10 ⭐⭐⭐")
        elif name == '中国中免':
            report.append("   行业：免税零售")
            report.append("   催化剂：消费复苏、海南免税政策")
            report.append("   资金面：成交量偏低，资金谨慎")
            report.append("   情绪面：消费板块分化")
            report.append("   综合评分：6.0/10 ⭐⭐⭐")
        report.append("")
        
        # 综合建议
        report.append("━" * 80)
        report.append("📋 综合建议")
        if data['change_pct'] > 5:
            report.append(f"   {name}今日表现强势，建议关注后续持续性。")
            report.append(f"   激进者可轻仓追涨，保守者等待回踩确认。")
        elif data['change_pct'] > 2:
            report.append(f"   {name}温和上涨，趋势向好。")
            report.append(f"   可在支撑位附近布局，止损设在今日低点下方。")
        elif data['change_pct'] > -2:
            report.append(f"   {name}窄幅震荡，方向不明。")
            report.append(f"   建议观望，等待突破信号。")
        else:
            report.append(f"   {name}表现弱势，注意风险。")
            report.append(f"   避免盲目抄底，等待底部确认信号。")
        report.append("━" * 80)
        report.append("")
    
    # 总结
    report.append("=" * 80)
    report.append("📊 四股对比总结")
    report.append("=" * 80)
    report.append("")
    report.append("今日表现排序（按涨跌幅）:")
    sorted_stocks = sorted(stocks.items(), key=lambda x: x[1]['change_pct'], reverse=True)
    for i, (name, data) in enumerate(sorted_stocks, 1):
        report.append(f"   {i}. {name}: {data['change_pct']:+.2f}%")
    report.append("")
    report.append("成交量排序:")
    sorted_by_volume = sorted(stocks.items(), key=lambda x: x[1]['volume'], reverse=True)
    for i, (name, data) in enumerate(sorted_by_volume, 1):
        report.append(f"   {i}. {name}: {data['volume']/10000:.1f}万手")
    report.append("")
    report.append("💡 重点关注:")
    report.append("   • 华工科技：涨幅最大 (+5.97%)，量价配合良好，短期强势")
    report.append("   • 烽火通信：涨幅次之 (+4.12%)，成交量最大，资金关注度高")
    report.append("   • 信维通信：微涨 (+0.73%)，震荡整理中")
    report.append("   • 中国中免：小幅上涨 (+1.36%)，成交量偏低，观望为宜")
    report.append("")
    report.append("=" * 80)
    report.append("⚠️ 风险提示：本报告仅供参考，不构成投资建议。股市有风险，投资需谨慎。")
    report.append("=" * 80)
    
    return "\n".join(report)

if __name__ == '__main__':
    import sys
    import io
    
    # 设置标准输出编码
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    
    report = generate_report()
    
    # 保存到文件
    with open('stock_analysis_20260304.md', 'w', encoding='utf-8') as f:
        f.write(report)
    
    print("\n" + "=" * 80)
    print("报告生成完成!")
    print("=" * 80)
    print("文件：stock_analysis_20260304.md")
    print("时间：" + datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    print("=" * 80)
