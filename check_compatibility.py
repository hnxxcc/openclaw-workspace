#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统兼容性检查工具
检查所有模块的兼容性和集成问题
"""

import sys
import importlib
import json
from datetime import datetime

print("=" * 70)
print("威科夫全功能分析系统 - 兼容性检查")
print("=" * 70)
print(f"检查时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"Python 版本：{sys.version}")
print("=" * 70)

# 检查结果
results = {
    'modules': {},
    'dependencies': {},
    'integration': {},
    'issues': []
}

# 1. 检查核心模块导入
print("\n[1] 检查核心模块导入...")
print("-" * 70)

modules = [
    'high_speed_data_source',
    'technical_indicators',
    'signal_detection',
    'volume_price_analysis',
    'wyckoff_backtester',
    'sector_analyzer',
    'wyckoff_visualizer',
    'realtime_alert_system'
]

for module_name in modules:
    try:
        module = importlib.import_module(module_name)
        results['modules'][module_name] = {'status': 'OK', 'error': None}
        print(f"[OK] {module_name}")
    except Exception as e:
        results['modules'][module_name] = {'status': 'FAIL', 'error': str(e)}
        results['issues'].append(f"Module import failed: {module_name} - {e}")
        print(f"[FAIL] {module_name}: {e}")

# 2. 检查依赖库
print("\n[2] 检查依赖库...")
print("-" * 70)

dependencies = [
    ('numpy', 'np'),
    ('matplotlib', 'plt'),
    ('json', None),
    ('urllib.request', None),
    ('datetime', None),
    ('time', None),
    ('concurrent.futures', None)
]

for lib_name, lib_alias in dependencies:
    try:
        lib = importlib.import_module(lib_name)
        results['dependencies'][lib_name] = {'status': 'OK', 'error': None}
        print(f"[OK] {lib_name}")
    except Exception as e:
        results['dependencies'][lib_name] = {'status': 'FAIL', 'error': str(e)}
        results['issues'].append(f"Dependency missing: {lib_name} - {e}")
        print(f"[FAIL] {lib_name}: {e}")

# 3. 检查类和方法
print("\n[3] 检查核心类和方法...")
print("-" * 70)

class_checks = [
    ('high_speed_data_source', 'HighSpeedDataSource', ['get_sina_kline_fast', 'get_tencent_price_fast']),
    ('technical_indicators', 'TechnicalIndicators', ['calculate_ma', 'calculate_macd', 'calculate_rsi', 'calculate_kdj']),
    ('signal_detection', 'SignalDetector', ['detect_sc', 'detect_sos', 'scan_all_signals']),
    ('volume_price_analysis', 'VolumePriceAnalyzer', ['analyze_volume_trend', 'generate_volume_price_report']),
    ('wyckoff_backtester', 'WyckoffBacktester', ['backtest_signals', 'optimize_parameters']),
    ('sector_analyzer', 'SectorAnalyzer', ['analyze_sector', 'compare_sectors']),
    ('wyckoff_visualizer', 'WyckoffVisualizer', ['plot_kline_with_signals', 'plot_multi_indicator']),
    ('realtime_alert_system', 'AlertSystem', ['check_price_breakout', 'monitor_stocks'])
]

for module_name, class_name, methods in class_checks:
    try:
        module = importlib.import_module(module_name)
        cls = getattr(module, class_name)
        
        # 检查方法
        missing_methods = []
        for method in methods:
            if not hasattr(cls, method):
                missing_methods.append(method)
        
        if missing_methods:
            results['issues'].append(f"{class_name} missing methods: {missing_methods}")
            print(f"[WARN] {class_name}: Missing {missing_methods}")
        else:
            print(f"[OK] {class_name}: All methods exist")
            
    except Exception as e:
        results['issues'].append(f"{class_name} 检查失败：{e}")
        print(f"❌ {class_name}: {e}")

# 4. 检查模块间集成
print("\n[4] 检查模块间集成...")
print("-" * 70)

# 测试数据流集成
try:
    from high_speed_data_source import HighSpeedDataSource
    from technical_indicators import TechnicalIndicators
    from signal_detection import SignalDetector
    
    # 创建测试数据
    ds = HighSpeedDataSource()
    
    # 测试数据获取
    test_code = '600498'
    kline = ds.get_sina_kline_fast(test_code, 10)
    
    if kline:
        print(f"[OK] Data fetch normal ({len(kline)} K-lines)")
        
        # 测试技术指标
        tech = TechnicalIndicators.calculate_all_indicators(kline)
        if tech and 'ma' in tech:
            print("[OK] Technical indicators normal")
        else:
            results['issues'].append("Technical indicators calculation failed")
            print("[FAIL] Technical indicators calculation failed")
        
        # 测试信号识别
        detector = SignalDetector(kline)
        detector.scan_all_signals()
        print(f"[OK] Signal detection normal ({len(detector.signals)} signals)")
    else:
        results['issues'].append("Data fetch failed")
        print("[FAIL] Data fetch failed")
        
except Exception as e:
    results['issues'].append(f"集成测试失败：{e}")
    print(f"❌ 集成测试失败：{e}")

# 5. 检查文件完整性
print("\n[5] 检查文件完整性...")
print("-" * 70)

import os
required_files = [
    'high_speed_data_source.py',
    'technical_indicators.py',
    'signal_detection.py',
    'volume_price_analysis.py',
    'wyckoff_backtester.py',
    'sector_analyzer.py',
    'wyckoff_visualizer.py',
    'realtime_alert_system.py',
    '威科夫全功能分析系统模型.md'
]

for filename in required_files:
    if os.path.exists(filename):
        size = os.path.getsize(filename)
        print(f"[OK] {filename} ({size} bytes)")
    else:
        results['issues'].append(f"File missing: {filename}")
        print(f"[FAIL] {filename} missing")

# 6. 检查缓存目录
print("\n[6] 检查缓存目录...")
print("-" * 70)

cache_dirs = ['cache', 'cache_fast']
for cache_dir in cache_dirs:
    if os.path.exists(cache_dir):
        files = os.listdir(cache_dir)
        print(f"[OK] {cache_dir}/ ({len(files)} files)")
    else:
        print(f"[INFO] {cache_dir}/ not exists (will auto-create)")

# 7. 生成检查报告
print("\n[7] 生成检查报告...")
print("-" * 70)

total_checks = len(results['modules']) + len(results['dependencies'])
passed_checks = sum(1 for v in results['modules'].values() if v['status'] == 'OK')
passed_checks += sum(1 for v in results['dependencies'].values() if v['status'] == 'OK')

success_rate = (passed_checks / total_checks * 100) if total_checks > 0 else 0

print(f"\nCheck result summary:")
print(f"  Total checks: {total_checks}")
print(f"  Passed: {passed_checks}")
print(f"  Failed: {total_checks - passed_checks}")
print(f"  Success rate: {success_rate:.1f}%")
print(f"  Issues found: {len(results['issues'])}")

if results['issues']:
    print(f"\nIssue list:")
    for i, issue in enumerate(results['issues'], 1):
        print(f"  {i}. {issue}")
else:
    print(f"\n[OK] No compatibility issues found!")

# 保存检查报告
report = {
    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'python_version': sys.version,
    'modules': results['modules'],
    'dependencies': results['dependencies'],
    'issues': results['issues'],
    'success_rate': success_rate
}

with open('compatibility_check_report.json', 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

print(f"\n[OK] 检查报告已保存：compatibility_check_report.json")
print("=" * 70)

# Final conclusion
if success_rate >= 95 and len(results['issues']) == 0:
    print("\n[OK] System compatibility is good, ready to use!")
elif success_rate >= 80:
    print("\n[WARN] System is basically normal, some minor issues need to be fixed")
else:
    print("\n[FAIL] System has serious compatibility issues, need to fix before use")

print("=" * 70)
