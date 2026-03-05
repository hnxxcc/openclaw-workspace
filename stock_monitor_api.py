#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""股票实时监控脚本 - 使用东方财富 API"""

import requests
import json
from datetime import datetime

def get_stock_data(stock_code, name):
    """使用东方财富 API 获取股票数据"""
    # 根据股票代码判断市场
    if stock_code.startswith('6'):
        market = '1'  # 沪市
    else:
        market = '0'  # 深市
    
    # 东方财富实时行情 API
    url = f'http://push2.eastmoney.com/api/qt/stock/get?secid={market}.{stock_code}&fields=f43,f44,f45,f46,f47,f117,f85,f57,f58,f169,f170,f152,f48,f168,f116,f167,f164,f163,f86,f166,f84,f87,f162,f13,f12,f14,f124,f125,f126,f127,f128,f129,f130,f131,f132,f133,f134,f135,f136,f137,f138,f139,f140,f141,f142,f143,f144,f145,f146,f147,f148,f149,f150,f151,f152,f153,f154,f155,f156,f157,f158,f159,f160,f161'
    
    try:
        response = requests.get(url, timeout=5)
        data = response.json()
        
        result = data.get('data', {})
        
        stock_data = {
            'code': stock_code,
            'name': name,
            'price': result.get('f43', 0) / 100 if result.get('f43') else None,  # 最新价
            'change': result.get('f169', 0) / 100 if result.get('f169') else None,  # 涨跌额
            'change_percent': result.get('f170', 0) / 100 if result.get('f170') else None,  # 涨跌幅
            'volume': result.get('f47', 0),  # 成交量（手）
            'amount': result.get('f48', 0),  # 成交额（元）
            'high': result.get('f44', 0) / 100 if result.get('f44') else None,  # 最高价
            'low': result.get('f45', 0) / 100 if result.get('f45') else None,  # 最低价
            'open': result.get('f46', 0) / 100 if result.get('f46') else None,  # 开盘价
            'prev_close': result.get('f60', 0) / 100 if result.get('f60') else None,  # 昨收
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        return stock_data
        
    except Exception as e:
        return {
            'code': stock_code,
            'name': name,
            'error': str(e),
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

def main():
    """主函数 - 监控多只股票"""
    stocks = [
        ('300136', '信维通信'),
        ('600498', '烽火通信'),
        ('000988', '华工科技'),
        ('601888', '中国中免')
    ]
    
    results = []
    for code, name in stocks:
        print(f"获取 {name} ({code}) 数据...")
        data = get_stock_data(code, name)
        results.append(data)
        print(f"  价格：{data.get('price', 'N/A')}, 涨跌幅：{data.get('change_percent', 'N/A')}%")
    
    # 输出详细结果
    print("\n" + "="*80)
    print("股票实时监控数据")
    print("="*80)
    
    for stock in results:
        print(f"\n【{stock['name']}】({stock['code']})")
        if 'error' in stock:
            print(f"  错误：{stock['error']}")
        else:
            print(f"  最新价：{stock.get('price', 'N/A')}")
            print(f"  涨跌额：{stock.get('change', 'N/A')}")
            print(f"  涨跌幅：{stock.get('change_percent', 'N/A')}%")
            print(f"  成交量：{stock.get('volume', 'N/A')} 手")
            print(f"  成交额：{stock.get('amount', 'N/A')} 元")
            print(f"  最高价：{stock.get('high', 'N/A')}")
            print(f"  最低价：{stock.get('low', 'N/A')}")
            print(f"  开盘价：{stock.get('open', 'N/A')}")
            print(f"  昨收价：{stock.get('prev_close', 'N/A')}")
        print(f"  时间：{stock.get('timestamp', 'N/A')}")
    
    # 输出 JSON 格式
    print("\n" + "="*80)
    print("JSON 格式输出:")
    print("="*80)
    print(json.dumps(results, ensure_ascii=False, indent=2))
    
    return results

if __name__ == '__main__':
    main()
