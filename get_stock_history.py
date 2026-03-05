#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
获取股票历史 K 线数据 - 直接 API 版
"""

import sys
import io
import json
import urllib.request
from datetime import datetime

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


def get_stock_history(code, start_date='20250901', end_date='20260302'):
    """获取股票历史 K 线数据"""
    
    market = '1' if code.startswith('6') else '0'
    secid = f"{market}.{code}"
    
    url = f"http://push2his.eastmoney.com/api/qt/stock/kline/get?secid={secid}&klt=101&fqt=1&beg={start_date}&end={end_date}&fields=f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13,f14,f15,f16,f17,f18,f19,f20,f21,f22,f23,f24,f25"
    
    print(f"\n📊 获取 {secid} 历史数据...")
    print(f"时间范围：{start_date} - {end_date}")
    
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        resp = urllib.request.urlopen(req, timeout=10)
        data = json.loads(resp.read().decode('utf-8'))
        
        if data.get('data') and data['data'].get('klines'):
            klines = data['data']['klines']
            print(f"✅ 成功获取 {len(klines)} 条 K 线数据")
            
            # 解析 K 线数据
            parsed_data = []
            for kl in klines:
                parts = kl.split(',')
                if len(parts) >= 12:
                    parsed_data.append({
                        'date': parts[0],
                        'open': float(parts[1]),
                        'close': float(parts[2]),
                        'high': float(parts[3]),
                        'low': float(parts[4]),
                        'volume': float(parts[5]),
                        'amount': float(parts[6]),
                        'change_pct': float(parts[7]) if parts[7] else 0,
                        'change': float(parts[8]) if parts[8] else 0,
                        'turnover': float(parts[9]) if len(parts) > 9 else 0
                    })
            
            return {
                'code': code,
                'name': data['data'].get('name', ''),
                'klines': parsed_data,
                'total': len(klines)
            }
        else:
            return {'error': '无数据', 'code': code}
            
    except Exception as e:
        return {'error': str(e), 'code': code}


def analyze_trend(klines):
    """分析趋势"""
    
    if not klines:
        return None
    
    # 分阶段统计
    recent_5d = klines[-5:] if len(klines) >= 5 else klines
    recent_20d = klines[-20:] if len(klines) >= 20 else klines
    recent_60d = klines[-60:] if len(klines) >= 60 else klines
    
    def calc_stats(data, name):
        prices = [k['close'] for k in data]
        volumes = [k['volume'] for k in data]
        return {
            'period': name,
            'start_price': prices[0],
            'end_price': prices[-1],
            'change_pct': ((prices[-1] - prices[0]) / prices[0]) * 100,
            'high': max(prices),
            'low': min(prices),
            'avg_volume': sum(volumes) / len(volumes)
        }
    
    return {
        'recent_5d': calc_stats(recent_5d, '近 5 日'),
        'recent_20d': calc_stats(recent_20d, '近 20 日'),
        'recent_60d': calc_stats(recent_60d, '近 60 日'),
        'total_days': len(klines)
    }


def print_analysis(data, trend):
    """打印分析结果"""
    
    if 'error' in data:
        print(f"❌ 分析失败：{data['error']}")
        return
    
    klines = data['klines']
    current_price = klines[-1]['close']
    
    print("\n" + "=" * 70)
    print(f"📈 {data['name']}({data['code']}) - 半年度深度分析")
    print("=" * 70)
    
    print(f"\n📊 数据概览:")
    print(f"   交易日数：{trend['total_days']}天")
    print(f"   当前价：{current_price:.2f}元")
    
    print(f"\n📈 分阶段表现:")
    for period in ['recent_5d', 'recent_20d', 'recent_60d']:
        stats = trend[period]
        change_symbol = '🟢' if stats['change_pct'] > 0 else '🔴'
        print(f"\n   {stats['period']}:")
        print(f"      涨跌幅：{change_symbol} {stats['change_pct']:+.2f}%")
        print(f"      最高：{stats['high']:.2f}元")
        print(f"      最低：{stats['low']:.2f}元")
        print(f"      均量：{stats['avg_volume']/10000:.1f}万手")
    
    # 找出关键点位
    all_prices = [k['close'] for k in klines]
    all_highs = [k['high'] for k in klines]
    all_lows = [k['low'] for k in klines]
    
    print(f"\n📍 关键位置:")
    print(f"   半年最高：{max(all_highs):.2f}元")
    print(f"   半年最低：{min(all_lows):.2f}元")
    print(f"   平均价格：{sum(all_prices)/len(all_prices):.2f}元")
    
    # 找出涨停日
    limit_up_days = [k for k in klines if k['change_pct'] >= 9.5]
    limit_down_days = [k for k in klines if k['change_pct'] <= -9.5]
    
    print(f"\n🔥 极端行情:")
    print(f"   涨停天数：{len(limit_up_days)}")
    print(f"   跌停天数：{len(limit_down_days)}")
    
    if limit_up_days:
        print(f"   最近涨停：{limit_up_days[-1]['date']} (+{limit_up_days[-1]['change_pct']:.2f}%)")
    
    # 成交量分析
    all_volumes = [k['volume'] for k in klines]
    avg_volume = sum(all_volumes) / len(all_volumes)
    recent_volume = sum([k['volume'] for k in klines[-10:]]) / 10
    
    print(f"\n📊 成交量分析:")
    print(f"   半年均量：{avg_volume/10000:.1f}万手")
    print(f"   近期均量：{recent_volume/10000:.1f}万手")
    print(f"   量能变化：{'🟢 放量' if recent_volume > avg_volume * 1.2 else '🔴 缩量' if recent_volume < avg_volume * 0.8 else '🟡 正常'}")
    
    print("\n" + "=" * 70)


def main():
    """主函数"""
    
    if len(sys.argv) < 2:
        code = '300136'  # 信维通信
    else:
        code = sys.argv[1]
    
    print("=" * 70)
    print("📊 股票历史数据分析")
    print("=" * 70)
    
    # 获取历史数据（近半年）
    data = get_stock_history(code, '20250901', '20260302')
    
    if 'error' in data:
        print(f"❌ 获取数据失败：{data['error']}")
        return
    
    # 分析趋势
    trend = analyze_trend(data['klines'])
    
    # 打印分析结果
    print_analysis(data, trend)
    
    # 保存数据
    output_file = f"{code}_history.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"\n💾 数据已保存：{output_file}")


if __name__ == '__main__':
    main()
