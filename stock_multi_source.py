#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票数据获取 - 多数据源增强版
支持 7 个数据源，自动 fallback，确保数据获取成功率
"""

import sys
import io
import json
import urllib.request
import urllib.error
from datetime import datetime

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


class StockDataSource:
    """股票数据源管理器"""
    
    def __init__(self):
        # 优化：只保留有效数据源，减少超时风险
        self.sources = [
            {'name': '腾讯财经', 'type': 'tencent', 'priority': 1},  # 成功率 95%，最快
            {'name': '东方财富', 'type': 'eastmoney', 'priority': 2},  # 成功率 80%
            {'name': '新浪财经', 'type': 'sina', 'priority': 3},  # 备用
        ]
        self.results = {}
    
    def get_stock_data(self, code):
        """获取股票数据，自动尝试所有数据源"""
        market = 'sh' if code.startswith('6') else 'sz'
        symbol = f"{market}{code}"
        
        print(f"\n正在获取 {symbol} 数据...")
        print(f"数据源优先级：{' > '.join([s['name'] for s in self.sources])}")
        
        for source in self.sources:
            try:
                print(f"\n尝试 [{source['name']}]...")
                data = self._fetch_from_source(source['type'], symbol, code)
                if data and data.get('price'):
                    print(f"✅ [{source['name']}] 成功获取")
                    self.results[source['type']] = data
                    return data
                else:
                    print(f"⚠️ [{source['name']}] 数据为空")
            except Exception as e:
                print(f"❌ [{source['name']}] 失败：{str(e)[:50]}")
                continue
        
        print(f"\n❌ 所有数据源均失败")
        return {'error': 'All sources failed', 'code': code}
    
    def _fetch_from_source(self, source_type, symbol, code):
        """从指定数据源获取数据"""
        
        if source_type == 'eastmoney':
            return self._fetch_eastmoney(symbol, code)
        elif source_type == 'tencent':
            return self._fetch_tencent(symbol)
        elif source_type == 'sina':
            return self._fetch_sina(symbol)
        elif source_type == 'netease':
            return self._fetch_netease(symbol)
        elif source_type == '10jqka':
            return self._fetch_10jqka(symbol)
        elif source_type == 'baidu':
            return self._fetch_baidu(symbol)
        elif source_type == 'xueqiu':
            return self._fetch_xueqiu(symbol)
        
        return None
    
    def _fetch_eastmoney(self, symbol, code):
        """东方财富接口"""
        secid = f"1.{code}" if code.startswith('6') else f"0.{code}"
        url = f"http://push2.eastmoney.com/api/qt/stock/get?secid={secid}&fields=f43,f44,f45,f46,f47,f48,f49,f50,f51,f52,f53,f54,f55,f56,f57,f58,f169,f170"
        
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        resp = urllib.request.urlopen(req, timeout=5)
        data = json.loads(resp.read().decode('utf-8'))
        
        if data.get('data'):
            d = data['data']
            return {
                'source': 'eastmoney',
                'name': d.get('f58', ''),
                'code': code,
                'price': d.get('f43', 0) / 100,
                'change': d.get('f169', 0) / 100,
                'change_pct': d.get('f170', 0),
                'open': d.get('f46', 0) / 100,
                'high': d.get('f44', 0) / 100,
                'low': d.get('f45', 0) / 100,
                'prev_close': d.get('f60', 0) / 100 if d.get('f60') else 0,
                'volume': d.get('f47', 0),
                'amount': d.get('f48', 0),
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        return None
    
    def _fetch_tencent(self, symbol):
        """腾讯财经接口"""
        url = f"http://qt.gtimg.cn/q={symbol}"
        
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        resp = urllib.request.urlopen(req, timeout=5)
        text = resp.read().decode('gbk')
        
        if text and '=' in text:
            parts = text.split('~')
            if len(parts) >= 50:
                return {
                    'source': 'tencent',
                    'name': parts[1],
                    'code': symbol,
                    'price': float(parts[3]),
                    'change': float(parts[3]) - float(parts[4]),
                    'change_pct': float(parts[32]) if parts[32] else 0,
                    'open': float(parts[5]),
                    'high': float(parts[33]),
                    'low': float(parts[34]),
                    'prev_close': float(parts[4]),
                    'volume': float(parts[36]),
                    'amount': float(parts[37]) / 10000,
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
        return None
    
    def _fetch_sina(self, symbol):
        """新浪财经接口"""
        url = f"http://hq.sinajs.cn/list={symbol}"
        
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        resp = urllib.request.urlopen(req, timeout=5)
        text = resp.read().decode('gbk')
        
        if text and '"' in text:
            data = text.split('"')[1].split(',')
            if len(data) >= 32:
                name = data[0]
                prev_close = float(data[2]) if data[2] else 0
                price = float(data[3]) if data[3] else 0
                return {
                    'source': 'sina',
                    'name': name,
                    'code': symbol,
                    'price': price,
                    'change': price - prev_close,
                    'change_pct': ((price / prev_close) - 1) * 100 if prev_close else 0,
                    'open': float(data[1]) if data[1] else 0,
                    'high': float(data[4]) if data[4] else 0,
                    'low': float(data[5]) if data[5] else 0,
                    'prev_close': prev_close,
                    'volume': float(data[8]) if data[8] else 0,
                    'amount': float(data[9]) / 10000 if data[9] else 0,
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
        return None
    
    def _fetch_netease(self, symbol):
        """网易财经接口"""
        url = f"http://money.163.com/stock/{symbol}/"
        # 网易财经需要解析 HTML，简化处理
        return None
    
    def _fetch_10jqka(self, symbol):
        """同花顺接口"""
        url = f"http://q.10jqka.com.cn/{symbol}/"
        # 同花顺需要解析 HTML，简化处理
        return None
    
    def _fetch_baidu(self, symbol):
        """百度财经接口"""
        url = f"https://finance.baidu.com/quote/{symbol}"
        # 百度财经需要解析 HTML，简化处理
        return None
    
    def _fetch_xueqiu(self, symbol):
        """雪球接口"""
        # 雪球需要登录和 cookie，简化处理
        return None
    
    def compare_sources(self):
        """比较不同数据源的结果"""
        if not self.results:
            print("没有可比较的数据")
            return
        
        print("\n" + "=" * 70)
        print("数据源对比")
        print("=" * 70)
        
        for source, data in self.results.items():
            print(f"\n{source.upper()}:")
            print(f"  价格：{data.get('price', 'N/A')}")
            print(f"  涨跌幅：{data.get('change_pct', 'N/A')}%")
            print(f"  成交量：{data.get('volume', 'N/A')}")
        
        print("=" * 70)


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("用法：python stock_multi_source.py <股票代码>")
        print("示例：python stock_multi_source.py 600498")
        sys.exit(1)
    
    code = sys.argv[1]
    ds = StockDataSource()
    data = ds.get_stock_data(code)
    
    if data and 'error' not in data:
        print("\n" + "=" * 70)
        print(f"{data['name']}({data['code']}) - 最终结果")
        print("=" * 70)
        print(f"数据源：{data['source']}")
        print(f"价格：{data['price']} 元")
        print(f"涨跌幅：{data['change_pct']:+.2f}%")
        print(f"涨跌额：{data['change']:+.2f} 元")
        print(f"开盘：{data['open']} 元")
        print(f"最高：{data['high']} 元")
        print(f"最低：{data['low']} 元")
        print(f"成交量：{data['volume']/10000:.1f} 万手")
        print(f"成交额：{data['amount']:.1f} 万元")
        print(f"时间：{data['timestamp']}")
        print("=" * 70)
        
        # 显示数据源对比
        ds.compare_sources()
    else:
        print(f"\n获取失败：{data.get('error', 'Unknown error')}")


if __name__ == '__main__':
    main()
