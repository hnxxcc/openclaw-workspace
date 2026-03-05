#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
兼容性检查 - 静默版
"""

import sys
import importlib
import json
import os
from datetime import datetime

results = {
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'python_version': sys.version,
    'modules': {},
    'dependencies': {},
    'integration': {},
    'issues': []
}

# 1. 模块导入检查
modules = [
    'high_speed_data_source', 'technical_indicators', 'signal_detection',
    'volume_price_analysis', 'wyckoff_backtester', 'sector_analyzer',
    'wyckoff_visualizer', 'realtime_alert_system'
]

for m in modules:
    try:
        importlib.import_module(m)
        results['modules'][m] = 'OK'
    except Exception as e:
        results['modules'][m] = f'FAIL: {e}'
        results['issues'].append(f'Module {m}: {e}')

# 2. 依赖库检查
deps = ['numpy', 'matplotlib', 'json', 'urllib.request', 'datetime', 'time']
for d in deps:
    try:
        importlib.import_module(d)
        results['dependencies'][d] = 'OK'
    except Exception as e:
        results['dependencies'][d] = f'FAIL: {e}'
        results['issues'].append(f'Dependency {d}: {e}')

# 3. 文件检查
files = [
    'high_speed_data_source.py', 'technical_indicators.py', 'signal_detection.py',
    'volume_price_analysis.py', 'wyckoff_backtester.py', 'sector_analyzer.py',
    'wyckoff_visualizer.py', 'realtime_alert_system.py',
    '威科夫全功能分析系统模型.md'
]

for f in files:
    if os.path.exists(f):
        results['integration'][f] = f'OK ({os.path.getsize(f)} bytes)'
    else:
        results['integration'][f] = 'MISSING'
        results['issues'].append(f'File missing: {f}')

# 4. 集成测试
try:
    from high_speed_data_source import HighSpeedDataSource
    from technical_indicators import TechnicalIndicators
    from signal_detection import SignalDetector
    
    ds = HighSpeedDataSource()
    kline = ds.get_sina_kline_fast('600498', 10)
    
    if kline:
        tech = TechnicalIndicators.calculate_all_indicators(kline)
        detector = SignalDetector(kline)
        detector.scan_all_signals()
        results['integration']['data_flow'] = 'OK'
    else:
        results['issues'].append('Data fetch failed')
except Exception as e:
    results['issues'].append(f'Integration test: {e}')

# 统计
total = len(results['modules']) + len(results['dependencies'])
passed = sum(1 for v in results['modules'].values() if v == 'OK')
passed += sum(1 for v in results['dependencies'].values() if v == 'OK')
success_rate = (passed / total * 100) if total > 0 else 0

results['summary'] = {
    'total_checks': total,
    'passed': passed,
    'failed': total - passed,
    'success_rate': success_rate,
    'issues_count': len(results['issues'])
}

# 保存报告
with open('compatibility_report.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

# 打印简要结果
print(f'Compatibility check completed')
print(f'Total: {total}, Passed: {passed}, Success rate: {success_rate:.1f}%')
print(f'Issues: {len(results["issues"])}')
if results['issues']:
    for issue in results['issues']:
        print(f'  - {issue}')
print(f'Report saved to: compatibility_report.json')
