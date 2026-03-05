#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票收盘深度分析报告生成器
生成威科夫分析、技术指标、交易策略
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


class StockAnalyzer:
    """股票深度分析器"""
    
    def __init__(self):
        self.stocks = {
            '信维通信': '300136',
            '烽火通信': '600498',
            '华工科技': '000988',
            '中国中免': '601888'
        }
        self.results = {}
    
    def fetch_stock_data(self, code):
        """获取股票数据（多数据源 fallback）"""
        market = 'sh' if code.startswith('6') else 'sz'
        symbol = f"{market}{code}"
        
        # 优先使用腾讯财经（最快最稳定）
        try:
            url = f"http://qt.gtimg.cn/q={symbol}"
            req = urllib.request.Request(url, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            resp = urllib.request.urlopen(req, timeout=5)
            text = resp.read().decode('gbk')
            
            if text and '=' in text:
                parts = text.split('~')
                if len(parts) >= 50:
                    price = float(parts[3])
                    prev_close = float(parts[4])
                    return {
                        'name': parts[1],
                        'code': code,
                        'price': price,
                        'change': price - prev_close,
                        'change_pct': float(parts[32]) if parts[32] else 0,
                        'open': float(parts[5]),
                        'high': float(parts[33]),
                        'low': float(parts[34]),
                        'prev_close': prev_close,
                        'volume': float(parts[36]),
                        'amount': float(parts[37]) / 10000,
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
        except Exception as e:
            pass
        
        # fallback 到东方财富
        try:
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
        except Exception as e:
            pass
        
        return {'error': 'Fetch failed', 'code': code}
    
    def wyckoff_analysis(self, data):
        """威科夫分析"""
        price = data['price']
        open_p = data['open']
        high = data['high']
        low = data['low']
        prev_close = data['prev_close']
        volume = data['volume']
        
        # 判断 K 线形态
        body = price - open_p
        range_hl = high - low
        body_ratio = abs(body) / range_hl if range_hl > 0 else 0
        
        # 判断趋势
        if price > prev_close:
            trend = "上涨"
            candle_type = "阳线" if body > 0 else "假阴真阳"
        else:
            trend = "下跌"
            candle_type = "阴线" if body < 0 else "假阳真阴"
        
        # 威科夫阶段判断（简化版）
        if body_ratio > 0.7 and price > prev_close:
            wyckoff_phase = "强势突破 (Breakout)"
            wyckoff_signal = "SC/AR"
        elif body_ratio > 0.7 and price < prev_close:
            wyckoff_phase = "弱势破位 (Breakdown)"
            wyckoff_signal = "UT/UTAD"
        elif body_ratio < 0.3:
            wyckoff_phase = "震荡整理 (Trading Range)"
            wyckoff_signal = "Spring/SOS 或 LPS"
        else:
            wyckoff_phase = "趋势延续"
            wyckoff_signal = "正常波动"
        
        # 量价关系
        avg_volume = 5000000  # 假设平均成交量
        volume_ratio = volume / avg_volume if avg_volume > 0 else 1
        
        if volume_ratio > 1.5 and price > prev_close:
            volume_analysis = "放量上涨 ✅"
        elif volume_ratio > 1.5 and price < prev_close:
            volume_analysis = "放量下跌 ⚠️"
        elif volume_ratio < 0.8:
            volume_analysis = "缩量整理"
        else:
            volume_analysis = "正常成交量"
        
        return {
            'trend': trend,
            'candle_type': candle_type,
            'wyckoff_phase': wyckoff_phase,
            'wyckoff_signal': wyckoff_signal,
            'volume_analysis': volume_analysis,
            'volume_ratio': f"{volume_ratio:.2f}x",
            'body_ratio': f"{body_ratio:.2f}"
        }
    
    def technical_levels(self, data):
        """计算关键技术位"""
        price = data['price']
        high = data['high']
        low = data['low']
        prev_close = data['prev_close']
        
        # 支撑阻力位（简化版）
        support1 = low * 0.98  # 第一支撑
        support2 = low * 0.95  # 第二支撑
        resistance1 = high * 1.02  # 第一阻力
        resistance2 = high * 1.05  # 第二阻力
        
        # 强弱判断
        if price > prev_close:
            strength = "偏强"
        elif price < prev_close:
            strength = "偏弱"
        else:
            strength = "中性"
        
        return {
            'support1': round(support1, 2),
            'support2': round(support2, 2),
            'resistance1': round(resistance1, 2),
            'resistance2': round(resistance2, 2),
            'strength': strength
        }
    
    def trading_strategy(self, data, wyckoff, tech):
        """生成交易策略"""
        price = data['price']
        change_pct = data['change_pct']
        
        # 激进策略
        if wyckoff['wyckoff_phase'].find("突破") >= 0:
            aggressive_action = "追涨买入"
            aggressive_entry = round(price * 1.005, 2)
            aggressive_stop = round(price * 0.97, 2)
            aggressive_target = round(price * 1.05, 2)
        elif wyckoff['wyckoff_phase'].find("破位") >= 0:
            aggressive_action = "观望/减仓"
            aggressive_entry = None
            aggressive_stop = None
            aggressive_target = None
        else:
            aggressive_action = "区间操作"
            aggressive_entry = round(tech['support1'], 2)
            aggressive_stop = round(tech['support2'], 2)
            aggressive_target = round(tech['resistance1'], 2)
        
        # 保守策略
        if change_pct > 3:
            conservative_action = "等待回调"
        elif change_pct < -3:
            conservative_action = "等待反弹"
        else:
            conservative_action = "逢低吸纳"
        
        # 风险收益比
        if aggressive_entry and aggressive_stop and aggressive_target:
            risk = aggressive_entry - aggressive_stop
            reward = aggressive_target - aggressive_entry
            risk_reward_ratio = reward / risk if risk > 0 else 0
        else:
            risk_reward_ratio = 0
        
        return {
            'aggressive': {
                'action': aggressive_action,
                'entry': aggressive_entry,
                'stop': aggressive_stop,
                'target': aggressive_target
            },
            'conservative': {
                'action': conservative_action
            },
            'risk_reward_ratio': round(risk_reward_ratio, 2)
        }
    
    def generate_report(self):
        """生成完整报告"""
        report = []
        report.append("=" * 80)
        report.append("📊 股票收盘深度分析报告")
        report.append(f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("=" * 80)
        report.append("")
        
        for name, code in self.stocks.items():
            print(f"正在分析 {name}({code})...")
            data = self.fetch_stock_data(code)
            
            if 'error' in data:
                report.append(f"❌ {name}({code}): 数据获取失败")
                continue
            
            self.results[code] = data
            wyckoff = self.wyckoff_analysis(data)
            tech = self.technical_levels(data)
            strategy = self.trading_strategy(data, wyckoff, tech)
            
            # 个股报告
            report.append(f"{'='*80}")
            report.append(f"📈 {name}({data['code']})")
            report.append(f"{'='*80}")
            report.append("")
            
            # 1. 实时数据
            report.append("1️⃣ 【实时数据】")
            report.append(f"   最新价：{data['price']} 元 | 涨跌幅：{data['change_pct']:+.2f}% | 涨跌额：{data['change']:+.2f} 元")
            report.append(f"   开盘：{data['open']} 元 | 最高：{data['high']} 元 | 最低：{data['low']} 元")
            report.append(f"   成交量：{data['volume']/10000:.1f} 万手 | 成交额：{data['amount']:.1f} 万元")
            report.append("")
            
            # 2. 威科夫分析
            report.append("2️⃣ 【🔄 威科夫深度分析】")
            report.append(f"   趋势：{wyckoff['trend']} | K 线：{wyckoff['candle_type']}")
            report.append(f"   阶段：{wyckoff['wyckoff_phase']}")
            report.append(f"   信号：{wyckoff['wyckoff_signal']}")
            report.append(f"   量价：{wyckoff['volume_analysis']} (量比：{wyckoff['volume_ratio']})")
            report.append("")
            
            # 3. 关键位置
            report.append("3️⃣ 【📍 关键位置】")
            report.append(f"   强度：{tech['strength']}")
            report.append(f"   阻力 2: {tech['resistance2']} 元 | 阻力 1: {tech['resistance1']} 元")
            report.append(f"   当前价：{data['price']} 元")
            report.append(f"   支撑 1: {tech['support1']} 元 | 支撑 2: {tech['support2']} 元")
            report.append("")
            
            # 4. 交易策略
            report.append("4️⃣ 【💼 交易策略】")
            report.append(f"   激进策略：{strategy['aggressive']['action']}")
            if strategy['aggressive']['entry']:
                report.append(f"     入场：{strategy['aggressive']['entry']} 元 | 止损：{strategy['aggressive']['stop']} 元 | 目标：{strategy['aggressive']['target']} 元")
            report.append(f"   保守策略：{strategy['conservative']['action']}")
            report.append(f"   风险收益比：{strategy['risk_reward_ratio']:.2f}")
            report.append("")
            
            report.append("")
        
        report.append("=" * 80)
        report.append("⚠️ 免责声明：本报告仅供参考，不构成投资建议。股市有风险，入市需谨慎。")
        report.append("=" * 80)
        
        return "\n".join(report)


def main():
    """主函数"""
    analyzer = StockAnalyzer()
    report = analyzer.generate_report()
    
    # 输出报告
    print("\n" + report)
    
    # 保存到文件
    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
    filename = f"C:/Users/73483/.openclaw/workspace/stock_report_{timestamp}.txt"
    
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\n✅ 报告已保存至：{filename}")
    except Exception as e:
        print(f"\n❌ 保存失败：{e}")


if __name__ == '__main__':
    main()
