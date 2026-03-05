#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票实时监控分析 - 威科夫深度分析
输出 7 段式分析报告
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

# 股票池
STOCKS = [
    {'code': '300136', 'name': '信维通信'},
    {'code': '600498', 'name': '烽火通信'},
    {'code': '000988', 'name': '华工科技'},
    {'code': '601888', 'name': '中国中免'},
]

class StockDataSource:
    """股票数据源管理器"""
    
    def __init__(self):
        self.sources = [
            {'name': '东方财富', 'type': 'eastmoney', 'priority': 1},
            {'name': '腾讯财经', 'type': 'tencent', 'priority': 2},
            {'name': '新浪财经', 'type': 'sina', 'priority': 3},
        ]
    
    def get_stock_data(self, code):
        """获取股票数据，自动尝试所有数据源"""
        market = 'sh' if code.startswith('6') else 'sz'
        symbol = f"{market}{code}"
        
        for source in self.sources:
            try:
                data = self._fetch_from_source(source['type'], symbol, code)
                if data and data.get('price'):
                    data['source'] = source['name']
                    return data
            except:
                continue
        
        return {'error': 'All sources failed', 'code': code}
    
    def _fetch_from_source(self, source_type, symbol, code):
        if source_type == 'eastmoney':
            return self._fetch_eastmoney(symbol, code)
        elif source_type == 'tencent':
            return self._fetch_tencent(symbol)
        elif source_type == 'sina':
            return self._fetch_sina(symbol)
        return None
    
    def _fetch_eastmoney(self, symbol, code):
        url = f'http://push2.eastmoney.com/api/qt/stock/get?secid={symbol}&fields=f43,f44,f45,f46,f47,f48,f49,f50,f51,f52,f57,f58,f84,f85,f183,f184,f185,f186,f187,f188,f189,f190'
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            result = data.get('data', {})
            if not result:
                return None
            return {
                'code': code,
                'name': result.get('f58', ''),
                'price': float(result.get('f43', 0)) / 100,
                'change': float(result.get('f170', 0)),  # 涨跌幅
                'change_pct': float(result.get('f171', 0)) / 100,  # 涨跌幅%
                'volume': float(result.get('f47', 0)),  # 成交量 (手)
                'amount': float(result.get('f48', 0)),  # 成交额 (元)
                'high': float(result.get('f44', 0)) / 100,
                'low': float(result.get('f45', 0)) / 100,
                'open': float(result.get('f46', 0)) / 100,
                'prev_close': float(result.get('f60', 0)) / 100,
                'market_cap': float(result.get('f116', 0)),
                'pe': float(result.get('f59', 0)),
            }
    
    def _fetch_tencent(self, symbol):
        url = f'http://qt.gtimg.cn/q={symbol}'
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as resp:
            content = resp.read().decode('gbk')
            parts = content.split('~')
            if len(parts) < 50:
                return None
            return {
                'code': parts[1],
                'name': parts[2],
                'price': float(parts[3]),
                'change': float(parts[32]) if parts[32] else 0,
                'change_pct': float(parts[33]) if parts[33] else 0,
                'volume': float(parts[6]) * 100,
                'amount': float(parts[7]) * 10000,
                'high': float(parts[34]),
                'low': float(parts[35]),
                'open': float(parts[5]),
                'prev_close': float(parts[4]),
            }
    
    def _fetch_sina(self, symbol):
        url = f'http://hq.sinajs.cn/list={symbol}'
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as resp:
            content = resp.read().decode('gbk')
            parts = content.strip().split('"')[1].split(',')
            if len(parts) < 32:
                return None
            price = float(parts[3]) if parts[3] else 0
            prev_close = float(parts[2]) if parts[2] else 0
            change = price - prev_close
            change_pct = (change / prev_close * 100) if prev_close else 0
            return {
                'code': parts[10],
                'name': parts[0].split('=')[0].replace('var hq_str_', ''),
                'price': price,
                'change': round(change, 2),
                'change_pct': round(change_pct, 2),
                'volume': float(parts[8]) * 100,
                'amount': float(parts[9]),
                'high': float(parts[4]),
                'low': float(parts[5]),
                'open': float(parts[1]),
                'prev_close': prev_close,
            }


def analyze_wyckoff(stock):
    """威科夫深度分析"""
    price = stock.get('price', 0)
    change_pct = stock.get('change_pct', 0)
    volume = stock.get('volume', 0)
    high = stock.get('high', 0)
    low = stock.get('low', 0)
    open_price = stock.get('open', 0)
    prev_close = stock.get('prev_close', 0)
    
    # 判断周期阶段
    if change_pct > 3:
        phase = "强势上涨 (SOS - Sign of Strength)"
        phase_evidence = "涨幅>3%，买盘强劲"
    elif change_pct > 1:
        phase = "温和上涨 (Markup)"
        phase_evidence = "涨幅 1-3%，稳步上行"
    elif change_pct > -1:
        phase = "震荡整理 (Trading Range)"
        phase_evidence = "涨跌幅<1%，多空平衡"
    elif change_pct > -3:
        phase = "温和下跌 (Markdown)"
        phase_evidence = "跌幅 1-3%，卖压显现"
    else:
        phase = "弱势下跌 (SC - Selling Climax)"
        phase_evidence = "跌幅>3%，恐慌抛售"
    
    # 量价关系
    if change_pct > 0 and volume > 0:
        vol_price = "量价齐升 ✓"
    elif change_pct < 0 and volume > 0:
        vol_price = "放量下跌 ⚠"
    elif change_pct > 0 and volume == 0:
        vol_price = "缩量上涨 ⚠"
    else:
        vol_price = "缩量下跌"
    
    # 关键位置计算
    support1 = round(low * 0.98, 2)  # -2%
    support2 = round(low * 0.95, 2)  # -5%
    resistance1 = round(high * 1.02, 2)  # +2%
    resistance2 = round(high * 1.05, 2)  # +5%
    
    # 威科夫信号
    signals = {
        'SC': '待观察',
        'AR': '待观察',
        'ST': '待观察',
        'Spring': '待确认',
        'SOS': '✓' if change_pct > 3 else '待观察',
        'LPS': '待确认',
        'UT': '待观察',
        'UTAD': '待观察',
    }
    
    # 交易策略
    if change_pct > 3:
        strategy_aggressive = f"追涨，入场 {round(price * 1.01, 2)}, 止损 {round(price * 0.97, 2)}, 目标 {round(price * 1.05, 2)}"
        strategy_conservative = f"等待回调，入场 {round(price * 0.98, 2)}, 止损 {round(price * 0.95, 2)}, 目标 {round(price * 1.08, 2)}"
    elif change_pct > 0:
        strategy_aggressive = f"逢低买入，入场 {round(price * 0.99, 2)}, 止损 {round(price * 0.96, 2)}, 目标 {round(price * 1.05, 2)}"
        strategy_conservative = f"等待确认，入场 {round(price * 0.98, 2)}, 止损 {round(price * 0.95, 2)}, 目标 {round(price * 1.06, 2)}"
    else:
        strategy_aggressive = f"观望为主，若跌破{support1}考虑止损"
        strategy_conservative = f"等待企稳信号，关注{support1}支撑"
    
    return {
        'phase': phase,
        'phase_evidence': phase_evidence,
        'vol_price': vol_price,
        'support1': support1,
        'support2': support2,
        'resistance1': resistance1,
        'resistance2': resistance2,
        'signals': signals,
        'strategy_aggressive': strategy_aggressive,
        'strategy_conservative': strategy_conservative,
    }


def generate_report(stocks_data, analyses):
    """生成 7 段式分析报告"""
    now = datetime.now().strftime('%Y-%m-%d %H:%M')
    
    report = []
    report.append(f"📈 股票实时监控分析报告")
    report.append(f"生成时间：{now}")
    report.append(f"数据源：多源 fallback (东方财富/腾讯/新浪)")
    report.append("=" * 60)
    
    for i, (stock, analysis) in enumerate(zip(stocks_data, analyses), 1):
        report.append(f"\n{'='*60}")
        report.append(f"【{i}】{stock.get('name', 'Unknown')} ({stock.get('code', '')})")
        report.append(f"{'='*60}")
        
        # 1️⃣ 实时数据
        report.append(f"\n1️⃣ 实时数据")
        report.append(f"   最新价：¥{stock.get('price', 0):.2f}")
        report.append(f"   涨跌幅：{stock.get('change_pct', 0):+.2f}% ({stock.get('change', 0):+.2f})")
        report.append(f"   成交量：{stock.get('volume', 0)/10000:.1f}万手")
        report.append(f"   成交额：{stock.get('amount', 0)/100000000:.2f}亿元")
        report.append(f"   最高/最低：¥{stock.get('high', 0):.2f} / ¥{stock.get('low', 0):.2f}")
        report.append(f"   数据来源：{stock.get('source', 'N/A')}")
        
        # 2️⃣ 威科夫深度分析
        report.append(f"\n2️⃣ 🔄 威科夫深度分析")
        report.append(f"   周期阶段：{analysis['phase']}")
        report.append(f"   证据链：{analysis['phase_evidence']}")
        report.append(f"   量价关系：{analysis['vol_price']}")
        
        # 3️⃣ 关键位置
        report.append(f"\n3️⃣ 📍 关键位置")
        report.append(f"   强支撑：¥{analysis['support2']:.2f}")
        report.append(f"   中支撑：¥{analysis['support1']:.2f}")
        report.append(f"   阻力 1：¥{analysis['resistance1']:.2f}")
        report.append(f"   阻力 2：¥{analysis['resistance2']:.2f}")
        
        # 4️⃣ 威科夫信号序列
        report.append(f"\n4️⃣ 📊 威科夫信号序列")
        signals = analysis['signals']
        report.append(f"   SC(抛售高潮): {signals['SC']} | AR(自动反弹): {signals['AR']}")
        report.append(f"   ST(二次测试): {signals['ST']} | Spring(弹簧): {signals['Spring']}")
        report.append(f"   SOS(强势信号): {signals['SOS']} | LPS(最后支撑点): {signals['LPS']}")
        report.append(f"   UT(上冲): {signals['UT']} | UTAD(终极上冲): {signals['UTAD']}")
        
        # 5️⃣ 交易策略
        report.append(f"\n5️⃣ 💼 交易策略")
        report.append(f"   激进策略：{analysis['strategy_aggressive']}")
        report.append(f"   保守策略：{analysis['strategy_conservative']}")
        
        # 6️⃣ 风险收益比
        report.append(f"\n6️⃣ ⚖️ 风险收益比")
        price = stock.get('price', 0)
        if price > 0:
            risk = price - analysis['support1']
            reward = analysis['resistance1'] - price
            ratio = reward / risk if risk > 0 else 0
            report.append(f"   风险：¥{risk:.2f} | 收益：¥{reward:.2f} | 比率：{ratio:.2f}:1")
            if ratio > 2:
                report.append(f"   评估：✅ 优秀 (风险收益比>2)")
            elif ratio > 1:
                report.append(f"   评估：⚠ 一般 (风险收益比 1-2)")
            else:
                report.append(f"   评估：❌ 较差 (风险收益比<1)")
        
        # 7️⃣ 消息面分析
        report.append(f"\n7️⃣ 📰 消息面分析")
        report.append(f"   行业：待更新 (需实时新闻)")
        report.append(f"   公司：待更新 (需公告)")
        report.append(f"   资金：待更新 (需主力流向)")
        report.append(f"   情绪：待更新 (需舆情)")
        report.append(f"   综合评分：待评估")
    
    report.append(f"\n{'='*60}")
    report.append(f"⚠️ 免责声明：本报告仅供参考，不构成投资建议")
    report.append(f"📊 数据延迟：实时数据可能存在 1-2 分钟延迟")
    report.append(f"⏰ 下次更新：10:30 (午盘前)")
    
    return '\n'.join(report)


def main():
    print("🚀 启动股票实时监控分析...")
    print(f"📋 股票池：{', '.join([s['name'] for s in STOCKS])}")
    print(f"⏰ 时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    ds = StockDataSource()
    stocks_data = []
    analyses = []
    
    for stock in STOCKS:
        print(f"\n📊 分析 {stock['name']} ({stock['code']})...")
        data = ds.get_stock_data(stock['code'])
        if data.get('error'):
            print(f"   ❌ 数据获取失败")
            continue
        
        stocks_data.append(data)
        analysis = analyze_wyckoff(data)
        analyses.append(analysis)
        
        print(f"   ✅ 价格：¥{data.get('price', 0):.2f}, 涨跌幅：{data.get('change_pct', 0):+.2f}%")
    
    if stocks_data:
        report = generate_report(stocks_data, analyses)
        print(f"\n{'='*60}")
        print(report)
        print(f"\n{'='*60}")
        print("✅ 分析完成")
    else:
        print("\n❌ 所有股票数据获取失败")


if __name__ == '__main__':
    main()
