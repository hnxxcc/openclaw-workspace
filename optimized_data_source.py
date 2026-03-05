#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
优化版数据获取系统
功能：
1. 数据缓存 (减少重复请求)
2. 自动重试 (提升稳定性)
3. 响应时间监控
4. 错误日志记录
"""

import json
import urllib.request
import time
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional

class OptimizedDataSource:
    """优化版数据源"""
    
    def __init__(self, cache_dir: str = 'cache', cache_ttl: int = 60):
        """
        初始化
        
        Args:
            cache_dir: 缓存目录
            cache_ttl: 缓存有效期 (秒)，默认 60 秒
        """
        self.cache_dir = cache_dir
        self.cache_ttl = cache_ttl
        self.max_retries = 3
        self.retry_delay = 1  # 秒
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
    
    def _get_cache_file(self, key: str) -> str:
        """获取缓存文件路径"""
        return os.path.join(self.cache_dir, f'{key}.json')
    
    def _load_cache(self, key: str) -> Optional[Dict]:
        """加载缓存"""
        cache_file = self._get_cache_file(key)
        
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # 检查缓存是否过期
                timestamp = data.get('timestamp', 0)
                if datetime.now().timestamp() - timestamp < self.cache_ttl:
                    self.stats['cache_hits'] += 1
                    return data
            except:
                pass
        
        return None
    
    def _save_cache(self, key: str, data: Dict):
        """保存缓存"""
        cache_file = self._get_cache_file(key)
        
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[WARN] 保存缓存失败：{e}")
    
    def fetch_with_retry(self, url: str, timeout: int = 10, encoding: str = 'utf-8') -> Optional[Dict]:
        """带重试的数据获取"""
        for attempt in range(self.max_retries):
            try:
                start_time = time.time()
                
                req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                resp = urllib.request.urlopen(req, timeout=timeout)
                
                elapsed = time.time() - start_time
                self.stats['total_time'] += elapsed
                self.stats['request_success'] += 1
                
                # 根据 URL 判断编码
                if 'gtimg.cn' in url:
                    data = resp.read().decode('gbk')
                else:
                    data = resp.read().decode(encoding)
                
                return {
                    'success': True,
                    'data': data,
                    'elapsed': elapsed,
                    'attempts': attempt + 1
                }
                
            except Exception as e:
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                else:
                    self.stats['request_failed'] += 1
                    return {
                        'success': False,
                        'error': str(e),
                        'attempts': self.max_retries
                    }
        
        return None
    
    def get_sina_kline(self, code: str, count: int = 60) -> Optional[List[Dict]]:
        """获取新浪 K 线数据 (带缓存)"""
        market = 'sh' if code.startswith('6') else 'sz'
        cache_key = f'sina_kline_{code}_{count}'
        
        self.stats['total_requests'] += 1
        
        # 尝试加载缓存
        cached = self._load_cache(cache_key)
        if cached:
            return cached.get('data')
        
        # 请求数据
        url = f"http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol={market}{code}&scale=240&ma=no&datalen={count}"
        
        result = self.fetch_with_retry(url, timeout=10)
        
        if result and result['success']:
            try:
                raw_data = json.loads(result['data'])
                
                # 转换格式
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
                
                # 保存缓存
                self._save_cache(cache_key, {
                    'timestamp': datetime.now().timestamp(),
                    'data': kline_data
                })
                
                return kline_data
                
            except Exception as e:
                print(f"[ERROR] 解析 K 线数据失败：{e}")
                return None
        else:
            error_msg = result['error'] if result else 'Unknown error'
            print(f"[ERROR] 获取 K 线失败：{error_msg}")
            return None
    
    def get_tencent_price(self, code: str) -> Optional[Dict]:
        """获取腾讯实时价格 (带缓存)"""
        market = 'sh' if code.startswith('6') else 'sz'
        cache_key = f'tencent_price_{code}'
        
        # 实时价格缓存时间短 (10 秒)
        old_ttl = self.cache_ttl
        self.cache_ttl = 10
        
        self.stats['total_requests'] += 1
        
        # 尝试加载缓存
        cached = self._load_cache(cache_key)
        if cached:
            self.cache_ttl = old_ttl
            return cached.get('data')
        
        # 请求数据
        url = f"http://qt.gtimg.cn/q={market}{code}"
        
        result = self.fetch_with_retry(url, timeout=5)
        
        self.cache_ttl = old_ttl
        
        if result and result['success']:
            try:
                parts = result['data'].split('~')
                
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
                    
                    # 保存缓存
                    self._save_cache(cache_key, {
                        'timestamp': datetime.now().timestamp(),
                        'data': price_data
                    })
                    
                    return price_data
                    
            except Exception as e:
                print(f"[ERROR] 解析价格数据失败：{e}")
                return None
        else:
            error_msg = result['error'] if result else 'Unknown error'
            print(f"[ERROR] 获取价格失败：{error_msg}")
            return None
    
    def get_stats(self) -> Dict:
        """获取统计信息"""
        stats = self.stats.copy()
        
        # 计算性能指标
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
        print("数据源性能统计")
        print("=" * 70)
        print(f"总请求数：{stats['total_requests']}")
        print(f"缓存命中：{stats['cache_hits']} ({stats['cache_rate']:.1f}%)")
        print(f"成功请求：{stats['request_success']} ({stats['success_rate']:.1f}%)")
        print(f"失败请求：{stats['request_failed']}")
        print(f"平均响应：{stats['avg_time']:.3f}秒")
        print("=" * 70)
    
    def clear_cache(self):
        """清空缓存"""
        import shutil
        if os.path.exists(self.cache_dir):
            shutil.rmtree(self.cache_dir)
            os.makedirs(self.cache_dir)
        print("[OK] 缓存已清空")


# 测试
if __name__ == '__main__':
    print("测试优化版数据源...")
    print("=" * 70)
    
    ds = OptimizedDataSource(cache_ttl=60)
    
    # 测试获取数据
    print("\n[1] 获取新浪 K 线...")
    kline = ds.get_sina_kline('300442', count=5)
    if kline:
        print(f"[OK] 获取 {len(kline)} 条 K 线")
        print(f"    最新价：{kline[-1]['close']:.2f}元")
    
    # 测试缓存
    print("\n[2] 测试缓存 (第二次获取)...")
    kline2 = ds.get_sina_kline('300442', count=5)
    if kline2:
        print(f"[OK] 获取 {len(kline2)} 条 K 线 (从缓存)")
    
    # 测试腾讯价格
    print("\n[3] 获取腾讯价格...")
    price = ds.get_tencent_price('300442')
    if price:
        print(f"[OK] {price['name']} - {price['price']:.2f}元 ({price['change_pct']:+.2f}%)")
    
    # 打印统计
    print("\n[4] 性能统计...")
    ds.print_stats()
    
    print("\n[OK] 测试完成")
