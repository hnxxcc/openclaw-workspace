#!/usr/bin/env python3
import requests

code = '300136'
r = requests.get(f'http://qt.gtimg.cn/q=sz{code}', timeout=5)
data = r.text

# 解析腾讯行情数据
# 格式：v_sz300136="51~信维通信~300136~69.28~68.50~..."
# 字段：51~名称~代码~现价~昨收~开盘~成交量~...
parts = data.split('~')
if len(parts) > 10:
    name = parts[2]
    price = float(parts[3])  # 现价
    yesterday = float(parts[4])  # 昨收
    open_p = float(parts[5])  # 开盘
    high = float(parts[33])   # 最高
    low = float(parts[34])    # 最低
    volume = int(parts[6])   # 成交量
    change = price - yesterday
    change_pct = (change / yesterday) * 100
    
    print(f"信维通信 (sz{code})")
    print(f"价格：{price} 元")
    print(f"涨跌：{change:+.2f} 元 ({change_pct:+.2f}%)")
    print(f"开盘：{open_p} 元")
    print(f"最高：{high} 元")
    print(f"最低：{low} 元")
    print(f"成交量：{volume} 手")
    print(f"时间：2026-03-04 11:14")
else:
    print("解析失败")
    print(data[:200])
