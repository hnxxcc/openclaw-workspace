#!/usr/bin/env python3
import sys
import json
from datetime import datetime
from high_speed_data_source import HighSpeedDataSource
from signal_detection_v2 import SignalDetectorV2

code = '300136'
name = '信维通信'

ds = HighSpeedDataSource()
kline = ds.get_sina_kline_fast(code, 60)

if not kline:
    with open('v2_test_output.txt', 'w', encoding='utf-8') as f:
        f.write("数据获取失败")
    sys.exit(0)

detector = SignalDetectorV2(kline)
detector.scan_all_signals()
report = detector.generate_report()

lines = [
    f"=== {name} ({code}) 威科夫分析 v2 ===",
    f"时间：{report['timestamp']}",
    f"阶段：{report['stage']}",
    f"信号总数：{report['total_signals']}",
    f"\n关键信号:"
]
for sig in report['key_signals']:
    perf = sig.get('post_performance', {})
    perf_str = f" (后 10 日：{perf.get('final_change', 0):.1f}%, {perf.get('trend', 'N/A')})" if perf.get('status') == 'ok' else ""
    lines.append(f"  {sig['type']}: {sig['date']} - {sig['price']} 元{perf_str}")

lines.extend([
    f"\n技术指标:",
    f"  MA5: {report['indicators'].get('ma5', 0):.2f}",
    f"  MA10: {report['indicators'].get('ma10', 0):.2f}",
    f"  MA20: {report['indicators'].get('ma20', 0):.2f}",
    f"  RSI: {report['indicators'].get('rsi', 0):.2f}",
])

with open('v2_test_output.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

fn = f"xw_v2_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
with open(fn, 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

with open('v2_result.txt', 'w', encoding='utf-8') as f:
    f.write(f"OK:{fn}")
