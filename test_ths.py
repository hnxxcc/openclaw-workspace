#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import requests
import sys
import io

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

code = 'sh600498'
url = f"http://hq.sinajs.cn/list={code}"
resp = requests.get(url, timeout=3)
resp.encoding = 'gbk'
print(resp.text)
