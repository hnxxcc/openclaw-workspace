#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高速版数据获取系统
优化重点：速度！速度！速度！
功能：
1. 并发请求 (同时获取多个数据)
2. 智能预加载 (提前缓存)
3. 内存缓存 (比磁盘更快)
4. 批量处理 (多股票并行)
"""

import json
import urllib.request
import time
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

class HighSpeedDataSource:
    """高速数据源"""
    
    def __init__(self, cache_dir: str = 'cache_fast'):
        self.cache_dir = cache_dir
        self.max_retries = 2
        self.retry_delay = 0.5
        
        # 内存缓存 (比磁盘快 10 倍)
        self.memory_cache = {}
        self.memory_cache_ttl = {
            'kline': 120,      # K 线缓存 2 分钟
            'price': 15        # 价格缓存 15 秒
        }
        
        # 统计
        self.stats = {
            'total_requests': 0,
            'cache_hits': 0,
            'request_success': 0,
            'request_failed': 0,
            'total_time': 0
        }
        
        # 创建缓存目录
        if not os.path.exists(cache_dir):
            os.makedirs(cache_dir)
    
    def _get_memory_cache_key(self, type: str, key: str) -> str:
        """生成内存缓存键"""
        return f'{type}:{key}'
    
    def _load_memory_cache(self, type: str, key: str) -> Optional[Dict]:
        """加载内存缓存"""
        cache_key = self._get_memory_cache_key(type, key)
        
        if cache_key in self.memory_cache:
            cached = self.memory_cache[cache_key]
            timestamp = cached.get('timestamp', 0)
            ttl = self.memory_cache_ttl.get(type, 60)
            
            if datetime.now().timestamp() - timestamp < ttl:
                self.stats['cache_hits'] += 1
                return cached.get('data')
            else:
                # 过期清理
                del self.memory_cache[cache_key]
        
        return None
    
    def _save_memory_cache(self, type: str, key: str, data: Dict):
        """保存内存缓存"""
        cache_key = self._get_memory_cache_key(type, key)
        self.memory_cache[cache_key] = {
            'timestamp': datetime.now().timestamp(),
            'data': data
        }
    
    def fetch_fast(self, url: str, timeout: int = 5, encoding: str = 'utf-8') -> Optional[str]:
        """快速获取数据 (带重试)"""
        for attempt in range(self.max_retries):
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                resp = urllib.request.urlopen(req, timeout=timeout)
                
                if 'gtimg.cn' in url:
                    return resp.read().decode('gbk')
                else:
                    return resp.read().decode(encoding)
                    
            except Exception as e:
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                else:
                    self.stats['request_failed'] += 1
                    return None
        
        return None
    
    def get_sina_kline_fast(self, code: str, count: int = 60) -> Optional[List[Dict]]:
        """快速获取新浪 K 线 (内存缓存)"""
        self.stats['total_requests'] += 1
        
        # 尝试内存缓存
        cached = self._load_memory_cache('kline', code)
        if cached:
            return cached
        
        # 请求数据
        market = 'sh' if code.startswith('6') else 'sz'
        url = f"http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol={market}{code}&scale=240&ma=no&datalen={count}"
        
        start_time = time.time()
        data = self.fetch_fast(url, timeout=5)
        elapsed = time.time() - start_time
        self.stats['total_time'] += elapsed
        
        if data:
            try:
                raw_data = json.loads(data)
                kline_data = []
                for k in raw_data:
                    kline_data.append({
                        'date': k['day'],
                        'open': float(k['open']),
                        'close': float(k['close']),
                        'high': float(k['high']),
                        'low': float(k['low']),
                        'volume': float(k['volume']),
                        'change_pct': ((float(k['close']) - float(k['open'])) / float(k['open'])) * 100
                    })
                
                # 保存内存缓存
                self._save_memory_cache('kline', code, kline_data)
                self.stats['request_success'] += 1
                
                return kline_data
                
            except Exception as e:
                print(f"[ERROR] 解析 K 线失败：{e}")
                return None
        else:
            self.stats['request_failed'] += 1
            return None
    
    def get_tencent_price_fast(self, code: str) -> Optional[Dict]:
        """快速获取腾讯价格 (内存缓存)"""
        self.stats['total_requests'] += 1
        
        # 尝试内存缓存
        cached = self._load_memory_cache('price', code)
        if cached:
            return cached
        
        # 请求数据
        market = 'sh' if code.startswith('6') else 'sz'
        url = f"http://qt.gtimg.cn/q={market}{code}"
        
        start_time = time.time()
        data = self.fetch_fast(url, timeout=3)
        elapsed = time.time() - start_time
        self.stats['total_time'] += elapsed
        
        if data:
            try:
                parts = data.split('~')
                
                if len(parts) >= 60:
                    price_data = {
                        'name': parts[1],
                        'code': parts[2],
                        'price': float(parts[3]),
                        'change_pct': float(parts[32]) if parts[32] else 0,
                        'high': float(parts[33]) if parts[33] else 0,
                        'low': float(parts[34]) if parts[34] else 0,
                        'volume': float(parts[36]) if parts[36] else 0
                    }
                    
                    # 保存内存缓存
                    self._save_memory_cache('price', code, price_data)
                    self.stats['request_success'] += 1
                    
                    return price_data
                    
            except Exception as e:
                print(f"[ERROR] 解析价格失败：{e}")
                return None
        else:
            self.stats['request_failed'] += 1
            return None
    
    def get_multiple_stocks_parallel(self, codes: List[str]) -> Dict:
        """并行获取多只股票数据"""
        results = {}
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            # 提交所有任务
            future_to_code = {}
            
            for code in codes:
                # 并行获取 K 线和价格
                future_kline = executor.submit(self.get_sina_kline_fast, code, 60)
                future_price = executor.submit(self.get_tencent_price_fast, code)
                future_to_code[future_kline] = (code, 'kline')
                future_to_code[future_price] = (code, 'price')
            
            # 收集结果
            for future in as_completed(future_to_code):
                code, data_type = future_to_code[future]
                
                if code not in results:
                    results[code] = {}
                
                try:
                    results[code][data_type] = future.result()
                except Exception as e:
                    results[code][data_type] = None
                    print(f"[ERROR] {code} {data_type} 获取失败：{e}")
        
        return results
    
    def preload_stocks(self, codes: List[str]):
        """预加载股票数据到缓存"""
        print(f"预加载 {len(codes)} 只股票数据...")
        
        start_time = time.time()
        self.get_multiple_stocks_parallel(codes)
        elapsed = time.time() - start_time
        
        print(f"[OK] 预加载完成，耗时 {elapsed:.2f}秒，平均 {elapsed/len(codes):.2f}秒/只")
    
    def get_stats(self) -> Dict:
        """获取统计信息"""
        stats = self.stats.copy()
        
        if stats['total_requests'] > 0:
            stats['cache_rate'] = stats['cache_hits'] / stats['total_requests'] * 100
            stats['success_rate'] = stats['request_success'] / stats['total_requests'] * 100
        else:
            stats['cache_rate'] = 0
            stats['success_rate'] = 0
        
        if stats['request_success'] > 0:
            stats['avg_time'] = stats['total_time'] / stats['request_success']
        else:
            stats['avg_time'] = 0
        
        return stats
    
    def print_stats(self):
        """打印统计信息"""
        stats = self.get_stats()
        
        print("=" * 70)
        print("高速数据源性能统计")
        print("=" * 70)
        print(f"总请求数：{stats['total_requests']}")
        print(f"内存缓存命中：{stats['cache_hits']} ({stats['cache_rate']:.1f}%)")
        print(f"成功请求：{stats['request_success']} ({stats['success_rate']:.1f}%)")
        print(f"失败请求：{stats['request_failed']}")
        print(f"平均响应：{stats['avg_time']:.3f}秒")
        print(f"内存缓存大小：{len(self.memory_cache)} 条")
        print("=" * 70)
    
    def clear_cache(self):
        """清空缓存"""
        self.memory_cache.clear()
        print("[OK] 内存缓存已清空")


# 测试
if __name__ == '__main__':
    print("测试高速数据源...")
    print("=" * 70)
    
    ds = HighSpeedDataSource()
    
    # 测试单只股票
    print("\n[1] 单只股票测试 (300442)...")
    start = time.time()
    
    kline = ds.get_sina_kline_fast('300442', count=60)
    price = ds.get_tencent_price_fast('300442')
    
    elapsed = time.time() - start
    print(f"耗时：{elapsed:.3f}秒")
    
    if kline and price:
        print(f"K 线：{len(kline)} 条，最新价：{kline[-1]['close']:.2f}元")
        print(f"价格：{price['price']:.2f}元 ({price['change_pct']:+.2f}%)")
    
    # 测试缓存
    print("\n[2] 缓存测试 (第二次获取)...")
    start = time.time()
    
    kline2 = ds.get_sina_kline_fast('300442', count=60)
    price2 = ds.get_tencent_price_fast('300442')
    
    elapsed2 = time.time() - start
    print(f"耗时：{elapsed2:.3f}秒 (提升 {elapsed/elapsed2:.1f}x)" if elapsed2 > 0 else "瞬间完成")
    
    # 测试多股票并行
    print("\n[3] 多股票并行测试 (7 只)...")
    codes = ['300442', '300136', '600498', '300383', '000988', '002281', '003009']
    
    start = time.time()
    results = ds.get_multiple_stocks_parallel(codes)
    elapsed = time.time() - start
    
    print(f"耗时：{elapsed:.2f}秒，平均 {elapsed/len(codes):.2f}秒/只")
    print(f"成功：{sum(1 for r in results.values() if r.get('kline') and r.get('price'))}/{len(codes)}只")
    
    # 打印统计
    print("\n[4] 性能统计...")
    ds.print_stats()
    
    print("\n[OK] 测试完成")
