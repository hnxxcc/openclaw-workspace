#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从腾讯财经 API 获取真实 K 线数据
"""

import urllib.request
import json
from datetime import datetime

def get_kline_data(code: str, count: int = 60):
    """
    从腾讯财经获取 K 线数据
    
    Args:
        code: 股票代码
        count: K 线数量
    
    Returns:
        K 线数据列表
    """
    market = 'sh' if code.startswith('6') else 'sz'
    
    # 腾讯财经 K 线 API (日线) - 修正参数
    url = f"http://data.gtimg.cn/flashdata/hushen/minute/{market}{code}.js?maxcnt={count}&datatype=100"
    
    print(f"获取 {code} K 线数据...")
    print(f"URL: {url}")
    
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        resp = urllib.request.urlopen(req, timeout=10)
        text = resp.read().decode('utf-8')
        
        # 解析 JSON
        data = json.loads(text)
        
        if data.get('code') == 0 and data.get('data'):
            stock_data = data['data'].get(f'{market}{code}', {})
            
            # 获取日线数据 [日期，开盘，收盘，最高，最低，成交量，成交额]
            if 'qfqday' in stock_data:
                klines = stock_data['qfqday']
                
                kline_data = []
                for kl in klines[-count:]:
                    kline_data.append({
                        'date': kl[0],
                        'open': float(kl[1]),
                        'close': float(kl[2]),
                        'high': float(kl[3]),
                        'low': float(kl[4]),
                        'volume': float(kl[5]) if len(kl) > 5 else 0,
                        'amount': float(kl[6]) if len(kl) > 6 else 0,
                        'change_pct': ((float(kl[2]) - float(kl[1])) / float(kl[1])) * 100
                    })
                
                print(f"[OK] 成功获取 {len(kline_data)} 条 K 线")
                print(f"[OK] 日期范围：{kline_data[0]['date']} 至 {kline_data[-1]['date']}")
                print(f"[OK] 当前价：{kline_data[-1]['close']:.2f}元")
                
                return kline_data
            else:
                print(f"[FAIL] 未找到 K 线数据")
                print(f"返回数据：{list(stock_data.keys())}")
                return None
        else:
            print(f"[FAIL] API 返回错误：{data}")
            return None
            
    except Exception as e:
        print(f"[FAIL] 获取失败：{e}")
        return None


def get_current_price(code: str):
    """获取当前实时价格"""
    market = 'sh' if code.startswith('6') else 'sz'
    url = f"http://qt.gtimg.cn/q={market}{code}"
    
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
        })
        resp = urllib.request.urlopen(req, timeout=5)
        text = resp.read().decode('gbk')
        
        # 解析：v_sh600498~51~名称~600498~56.71~...
        parts = text.split('~')
        if len(parts) >= 60:
            return {
                'name': parts[1],
                'code': parts[2],
                'price': float(parts[3]),
                'change_pct': float(parts[32]) if parts[32] else 0,
                'high': float(parts[33]) if parts[33] else 0,
                'low': float(parts[34]) if parts[34] else 0,
                'volume': float(parts[36]) if parts[36] else 0
            }
    except:
        pass
    
    return None


if __name__ == '__main__':
    # 测试信维通信
    code = '300136'
    
    print("=" * 70)
    print("获取真实 K 线数据")
    print("=" * 70)
    
    # 1. 获取当前价格
    print("\n[1] 获取实时价格...")
    current = get_current_price(code)
    if current:
        print(f"[OK] {current['name']} - {current['price']:.2f}元 ({current['change_pct']:+.2f}%)")
        print(f"    最高：{current['high']:.2f}元，最低：{current['low']:.2f}元")
    else:
        print("[FAIL] 获取失败")
    
    # 2. 获取 K 线数据
    print("\n[2] 获取 K 线数据...")
    kline_data = get_kline_data(code, count=60)
    
    if kline_data:
        # 保存数据
        with open(f'{code}_real_kline.json', 'w', encoding='utf-8') as f:
            json.dump({
                'code': code,
                'current': current,
                'kline': kline_data,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }, f, ensure_ascii=False, indent=2)
        
        print(f"\n[OK] 数据已保存：{code}_real_kline.json")
        
        # 显示最近 5 条
        print("\n最近 5 日 K 线:")
        for kl in kline_data[-5:]:
            print(f"  {kl['date']}: {kl['close']:.2f}元 ({kl['change_pct']:+.2f}%)")
