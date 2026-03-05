#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
股市新闻获取脚本 - 使用 AKShare
"""

import akshare as ak
import pandas as pd
from datetime import datetime
import sys
import io

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def get_stock_news(symbol="600498", page_size=10):
    """获取个股新闻"""
    try:
        df = ak.stock_news_em(symbol=symbol)
        print(f"\n=== {symbol} 最新新闻 ===")
        # 列名索引：0=关键词，1=新闻标题，2=内容摘要，3=发布时间，4=新闻来源，5=新闻链接
        for i, row in df.head(page_size).iterrows():
            print(f"{row.iloc[3]} | {row.iloc[1]}")
            print(f"  来源：{row.iloc[4]}")
        return df
    except Exception as e:
        print(f"获取新闻失败：{e}")
        return None

def get_stock_history(symbol="600498"):
    """获取个股历史行情"""
    try:
        df = ak.stock_zh_a_hist(symbol=symbol, period='daily', start_date='20260201')
        print(f"\n=== {symbol} 历史行情 (最近 5 日) ===")
        # 列名：日期、开盘、收盘、最高、最低、成交量、成交额、振幅、涨跌幅
        print(df[['日期', '收盘', '涨跌幅', '成交量']].tail(5))
        return df
    except Exception as e:
        print(f"获取历史行情失败：{e}")
        return None

def get_stock_minute(symbol="600498"):
    """获取个股分时数据"""
    try:
        df = ak.stock_zh_a_hist_min_em(symbol=symbol, period='1')
        print(f"\n=== {symbol} 分时数据 (最后 5 分钟) ===")
        print(df[['时间', '价格', '成交量']].tail(5))
        return df
    except Exception as e:
        print(f"获取分时数据失败：{e}")
        return None

if __name__ == "__main__":
    print(f"AKShare 版本：{ak.__version__}")
    print(f"更新时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 获取烽火通信数据
    get_stock_news("600498")
    get_stock_history("600498")
    get_stock_minute("600498")
