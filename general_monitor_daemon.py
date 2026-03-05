#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将军 v3.2 监控守护进程
每 15 分钟自动执行监控并保存报告
"""

import subprocess
import time
import sys
from datetime import datetime

# 设置 UTF-8 编码
sys.stdout.reconfigure(encoding='utf-8')

INTERVAL_MINUTES = 15

print(f"[START] 将军 v3.2 监控守护进程启动")
print(f"监控频率：每{INTERVAL_MINUTES}分钟")
print(f"启动时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("-" * 60)

run_count = 0
while True:
    try:
        run_count += 1
        print(f"\n[{run_count}] 执行监控：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # 执行监控脚本
        result = subprocess.run(['python', 'general_auto_monitor.py'], 
                              capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print("[OK] 监控完成")
        else:
            print(f"[ERR] 监控失败：{result.stderr}")
        
        # 等待下次执行
        next_run = datetime.now().timestamp() + (INTERVAL_MINUTES * 60)
        print(f"[NEXT] 下次执行：{datetime.fromtimestamp(next_run).strftime('%Y-%m-%d %H:%M:%S')}")
        
        time.sleep(INTERVAL_MINUTES * 60)
        
    except KeyboardInterrupt:
        print("\n[STOP] 守护进程被中断")
        break
    except Exception as e:
        print(f"[ERR] 错误：{e}")
        time.sleep(60)  # 等待 1 分钟后重试
