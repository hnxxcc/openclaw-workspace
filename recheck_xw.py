#!/usr/bin/env python3
import sys
import json
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from signal_detection import SignalDetector

sys.stdout.reconfigure(encoding='utf-8')

code = '300136'
name = '信维通信'

ds = HighSpeedDataSource()
kline = ds.get_sina_kline_fast(code, 60)

if not kline:
    print("K 线获取失败")
    sys.exit(1)

detector = SignalDetector(kline)
detector.scan_all_signals()
stage = detector.determine_stage()

# 输出关键信息
print(f"=== {name} ({code}) 威科夫结构分析 ===")
print(f"分析时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"K 线数据：{len(kline)} 条")
print(f"最新收盘价：{kline[-1]['close']} 元")
print(f"阶段判断：{stage}")
print(f"\n=== 威科夫信号序列 ===")

for sig in detector.signals:
    print(f"{sig['type']}: {sig['date']} - {sig['price']} 元 ({sig.get('confidence', 'N/A')})")

# 保存到文件
result = {
    'code': code,
    'name': name,
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'stage': stage,
    'signals': detector.signals,
    'latest_price': kline[-1]['close'],
    'kline_summary': {
        'high_20d': max(k['high'] for k in kline[-20:]),
        'low_20d': min(k['low'] for k in kline[-20:]),
        'change_20d': f"{((kline[-1]['close'] / kline[0]['close']) - 1) * 100:.2f}%"
    }
}

with open(f'xw_wyckoff_check_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"\n详细数据已保存")
