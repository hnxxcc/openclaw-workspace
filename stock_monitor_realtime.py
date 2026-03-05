#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票实时监控分析 - 威科夫深度分析
"""

import sys
import io
import json
import urllib.request
from datetime import datetime

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


class StockMonitor:
    """股票监控器"""
    
    def __init__(self):
        self.stocks = [
            {'code': '300136', 'name': '信维通信'},
            {'code': '600498', 'name': '烽火通信'},
            {'code': '000988', 'name': '华工科技'},
            {'code': '601888', 'name': '中国中免'},
        ]
    
    def fetch_data(self, code):
        """获取股票数据（多数据源 fallback）"""
        market = 'sh' if code.startswith('6') else 'sz'
        symbol = f"{market}{code}"
        
        # 尝试腾讯财经（快速）
        try:
            url = f"http://qt.gtimg.cn/q={symbol}"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            resp = urllib.request.urlopen(req, timeout=5)
            text = resp.read().decode('gbk')
            
            if text and '=' in text:
                parts = text.split('~')
                if len(parts) >= 50:
                    return {
                        'code': code,
                        'name': parts[1],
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
        except Exception as e:
            pass
        
        # 尝试新浪财经
        try:
            url = f"http://hq.sinajs.cn/list={symbol}"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            resp = urllib.request.urlopen(req, timeout=5)
            text = resp.read().decode('gbk')
            
            if text and '"' in text:
                data = text.split('"')[1].split(',')
                if len(data) >= 32:
                    price = float(data[3]) if data[3] else 0
                    prev_close = float(data[2]) if data[2] else 0
                    return {
                        'code': code,
                        'name': data[0],
                        'price': price,
                        'change': price - prev_close,
                        'change_pct': ((price / prev_close) - 1) * 100 if prev_close else 0,
                        'open': float(data[1]),
                        'high': float(data[4]),
                        'low': float(data[5]),
                        'prev_close': prev_close,
                        'volume': float(data[8]),
                        'amount': float(data[9]) / 10000,
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
        except Exception as e:
            pass
        
        return {'code': code, 'name': 'Unknown', 'error': 'Fetch failed'}
    
    def analyze_wyckoff(self, stock):
        """威科夫分析（简化版，基于实时数据）"""
        if 'error' in stock:
            return None
        
        price = stock['price']
        change_pct = stock['change_pct']
        volume = stock['volume']
        high = stock['high']
        low = stock['low']
        open_price = stock['open']
        prev_close = stock['prev_close']
        
        # 判断当日趋势
        if change_pct > 3:
            trend = "强势上涨"
            wyckoff_phase = "SOS (上涨信号) 或 UT (上冲)"
        elif change_pct > 0:
            trend = "温和上涨"
            wyckoff_phase = "LPS (最后支撑点) 或 积累中期"
        elif change_pct > -3:
            trend = "温和下跌"
            wyckoff_phase = "LPSY (最后供应点) 或 派发中期"
        else:
            trend = "强势下跌"
            wyckoff_phase = "SOW (下跌信号) 或 Spring (弹簧)"
        
        # 判断量价关系
        price_range = high - low
        mid_price = (high + low) / 2
        if price > mid_price and volume > 0:
            volume_price = "价升量增" if change_pct > 0 else "高位震荡"
        else:
            volume_price = "价跌量缩" if change_pct < 0 else "低位震荡"
        
        # 关键位置
        support1 = low * 0.98  # -2%
        support2 = low * 0.95  # -5%
        resistance1 = high * 1.02  # +2%
        resistance2 = high * 1.05  # +5%
        
        return {
            'trend': trend,
            'phase': wyckoff_phase,
            'volume_price': volume_price,
            'support1': round(support1, 2),
            'support2': round(support2, 2),
            'resistance1': round(resistance1, 2),
            'resistance2': round(resistance2, 2),
            'signal_strength': '强' if abs(change_pct) > 5 else '中' if abs(change_pct) > 2 else '弱'
        }
    
    def generate_report(self):
        """生成监控报告"""
        print("=" * 80)
        print(f"📊 股票实时监控分析 - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        print("=" * 80)
        
        for stock_info in self.stocks:
            code = stock_info['code']
            data = self.fetch_data(code)
            
            if 'error' not in data:
                analysis = self.analyze_wyckoff(data)
                
                print(f"\n{'='*80}")
                print(f"📈 {data['name']}({code})")
                print(f"{'='*80}")
                
                # 实时数据
                print(f"\n1️⃣ 实时数据")
                print(f"   最新价：{data['price']:.2f} 元")
                print(f"   涨跌幅：{data['change_pct']:+.2f}% ({data['change']:+.2f} 元)")
                print(f"   成交量：{data['volume']/10000:.1f} 万手")
                print(f"   成交额：{data['amount']:.1f} 万元")
                print(f"   最高：{data['high']:.2f} | 最低：{data['low']:.2f} | 开盘：{data['open']:.2f}")
                
                # 威科夫分析
                if analysis:
                    print(f"\n2️⃣ 🔄 威科夫深度分析")
                    print(f"   趋势判断：{analysis['trend']}")
                    print(f"   周期阶段：{analysis['phase']}")
                    print(f"   量价关系：{analysis['volume_price']}")
                    print(f"   信号强度：{analysis['signal_strength']}")
                    
                    print(f"\n3️⃣ 📍 关键位置")
                    print(f"   强支撑：{analysis['support2']:.2f} | 中支撑：{analysis['support1']:.2f}")
                    print(f"   阻力 1：{analysis['resistance1']:.2f} | 阻力 2：{analysis['resistance2']:.2f}")
                    
                    print(f"\n4️⃣ 📊 威科夫信号序列")
                    if 'SOS' in analysis['phase'] or 'LPS' in analysis['phase']:
                        print(f"   状态：偏多信号 ✅")
                    elif 'SOW' in analysis['phase'] or 'LPSY' in analysis['phase']:
                        print(f"   状态：偏空信号 ⚠️")
                    elif 'Spring' in analysis['phase']:
                        print(f"   状态：潜在反转 🔄")
                    elif 'UT' in analysis['phase']:
                        print(f"   状态：顶部风险 🔴")
                    else:
                        print(f"   状态：震荡整理 ⏸️")
                    
                    print(f"\n5️⃣ 💼 交易策略")
                    if analysis['signal_strength'] == '强':
                        print(f"   激进策略：关注{analysis['phase']}，可轻仓参与")
                        print(f"   止损位：{analysis['support1']:.2f}")
                        print(f"   目标位：{analysis['resistance1']:.2f}")
                    else:
                        print(f"   保守策略：观望为主，等待明确信号")
                        print(f"   关键位：突破{analysis['resistance1']:.2f}或跌破{analysis['support1']:.2f}")
                    
                    print(f"\n6️⃣ ⚖️ 风险收益比")
                    risk = data['price'] - analysis['support1']
                    reward = analysis['resistance1'] - data['price']
                    ratio = reward / risk if risk > 0 else 0
                    print(f"   风险：{risk:.2f} 元 | 收益：{reward:.2f} 元 | 比率：{ratio:.2f}")
                    print(f"   评估：{'✅ 良好' if ratio > 2 else '⚠️ 一般' if ratio > 1 else '❌ 较差'}")
                
                print(f"{'='*80}")
            else:
                print(f"\n❌ {stock_info['name']}({code}) - 数据获取失败")
        
        print(f"\n📝 报告完成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)


if __name__ == '__main__':
    monitor = StockMonitor()
    monitor.generate_report()
