#!/usr/bin/env python3
import sys
from high_speed_data_source import HighSpeedDataSource

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

ds = HighSpeedDataSource()

print("=== 数据源检查 ===")
for code in ['300136', '600498', '000988', '601888']:
    k = ds.get_sina_kline_fast(code, 60)
    p = ds.get_tencent_price_fast(code)
    
    if k and p:
        k_close = k[-1]['close']
        p_price = p['price']
        diff = abs(k_close - p_price)
        diff_pct = (diff / k_close) * 100 if k_close > 0 else 0
        status = "OK" if diff_pct < 2 else "DIFF"
        print(f"{code}: K 线={k_close:.2f} 实时={p_price:.2f} 差异={diff_pct:.1f}% [{status}]")
    else:
        k_ok = "OK" if k else "FAIL"
        p_ok = "OK" if p else "FAIL"
        print(f"{code}: 数据获取失败 (K 线:{k_ok} 实时:{p_ok})")
