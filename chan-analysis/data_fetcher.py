# -*- coding: utf-8 -*-
"""
缠论股票分析系统 - 数据获取模块
支持 A 股、港股、美股数据获取
"""

import requests
import pandas as pd
from datetime import datetime, timedelta
import time

class StockDataFetcher:
    """股票数据获取器"""
    
    def __init__(self):
        self.base_url = "http://push2his.eastmoney.com/api/qt/stock/kline/get"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://quote.eastmoney.com/'
        }
    
    def get_stock_code(self, symbol: str) -> str:
        """
        将股票代码转换为 API 需要的格式
        A 股：0.000001 (深市), 1.600000 (沪市)
        港股：1.HK00700
        美股：0.AAPL
        """
        symbol = str(symbol).upper().strip()
        
        # 港股
        if symbol.startswith('HK') or symbol.startswith('0'):
            if len(symbol) == 6 and symbol.isdigit():
                return f"1.HK{symbol}"
            return f"1.{symbol}"
        
        # 美股
        if symbol.isalpha():
            return f"0.{symbol}"
        
        # A 股
        if symbol.isdigit():
            if len(symbol) == 6:
                if symbol.startswith('6') or symbol.startswith('9'):
                    return f"1.{symbol}"  # 沪市
                else:
                    return f"0.{symbol}"  # 深市
        
        raise ValueError(f"无法识别的股票代码格式：{symbol}")
    
    def fetch_klines(self, symbol: str, period: str = '101', 
                     start_date: str = None, end_date: str = None,
                     limit: int = 1000) -> pd.DataFrame:
        """
        获取 K 线数据
        
        Args:
            symbol: 股票代码 (如 600519, AAPL)
            period: K 线周期
                - 1: 1 分钟
                - 5: 5 分钟
                - 15: 15 分钟
                - 30: 30 分钟
                - 60: 60 分钟
                - 101: 日线
                - 102: 周线
                - 103: 月线
            start_date: 开始日期 (YYYYMMDD)
            end_date: 结束日期 (YYYYMMDD)
            limit: 最大返回条数
        
        Returns:
            DataFrame with columns: date, open, high, low, close, volume, amount
        """
        stock_code = self.get_stock_code(symbol)
        
        if not end_date:
            end_date = datetime.now().strftime('%Y%m%d')
        if not start_date:
            # 默认获取 2 年数据
            start = datetime.now() - timedelta(days=730)
            start_date = start.strftime('%Y%m%d')
        
        params = {
            'secid': stock_code,
            'klt': period,
            'fqt': 1,  # 前复权
            'beg': start_date,
            'end': end_date,
            'fields': 'f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13,f14,f15,f16,f17,f18,f19,f20,f21,f22,f23,f24,f25',
            'cnt': limit
        }
        
        try:
            response = requests.get(self.base_url, params=params, headers=self.headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if not data.get('data') or not data['data'].get('klines'):
                print(f"警告：未获取到 {symbol} 的 K 线数据")
                return pd.DataFrame()
            
            klines = data['data']['klines']
            
            # 解析数据
            records = []
            for kline in klines:
                fields = kline.split(',')
                if len(fields) >= 11:
                    records.append({
                        'date': fields[0],
                        'open': float(fields[1]) if fields[1] else 0,
                        'high': float(fields[2]) if fields[2] else 0,
                        'low': float(fields[3]) if fields[3] else 0,
                        'close': float(fields[4]) if fields[4] else 0,
                        'volume': float(fields[8]) if fields[8] else 0,
                        'amount': float(fields[9]) if fields[9] else 0,
                        'amplitude': float(fields[10]) if fields[10] else 0,
                    })
            
            df = pd.DataFrame(records)
            if not df.empty:
                df['date'] = pd.to_datetime(df['date'])
                df.set_index('date', inplace=True)
            
            return df
            
        except Exception as e:
            print(f"获取数据失败：{e}")
            return pd.DataFrame()
    
    def get_stock_info(self, symbol: str) -> dict:
        """获取股票基本信息"""
        stock_code = self.get_stock_code(symbol)
        
        url = "http://push2.eastmoney.com/api/qt/stock/get"
        params = {
            'secid': stock_code,
            'fields': 'f12,f14,f18,f20,f37,f38,f45,f46,f152'
        }
        
        try:
            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            data = response.json()
            
            if data.get('data'):
                info = data['data']
                return {
                    'code': info.get('f12', ''),
                    'name': info.get('f14', ''),
                    'pe_ratio': info.get('f9', 0),
                    'pb_ratio': info.get('f23', 0),
                    'market_cap': info.get('f20', 0),
                    'float_cap': info.get('f45', 0),
                }
        except Exception as e:
            print(f"获取股票信息失败：{e}")
        
        return {}


# 测试
if __name__ == '__main__':
    fetcher = StockDataFetcher()
    
    # 测试 A 股
    print("测试 A 股：600519 (贵州茅台)")
    df = fetcher.fetch_klines('600519', period='101')
    if not df.empty:
        print(f"获取到 {len(df)} 条数据")
        print(df.tail())
    
    print("\n" + "="*60 + "\n")
    
    # 测试美股
    print("测试美股：AAPL")
    df = fetcher.fetch_klines('AAPL', period='101')
    if not df.empty:
        print(f"获取到 {len(df)} 条数据")
        print(df.tail())
