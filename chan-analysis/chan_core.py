# -*- coding: utf-8 -*-
"""
缠论核心算法模块
实现分型、笔、线段、中枢等核心概念
"""

import pandas as pd
import numpy as np
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass
from enum import Enum


class FractalType(Enum):
    """分型类型"""
    TOP = 1      # 顶分型
    BOTTOM = -1  # 底分型


class Direction(Enum):
    """方向"""
    UP = 1    # 向上
    DOWN = -1 # 向下


@dataclass
class Fractal:
    """分型"""
    index: int          # K 线索引
    price: float        # 分型价格 (顶分型的最高价/底分型的最低价)
    fractal_type: FractalType
    date: str
    high: float         # 最高价
    low: float          # 最低价
    close: float        # 收盘价


@dataclass
class Bi:
    """笔"""
    start_idx: int      # 起始 K 线索引
    end_idx: int        # 结束 K 线索引
    start_price: float  # 起始价格
    end_price: float    # 结束价格
    direction: Direction
    start_fractal: Fractal
    end_fractal: Fractal
    high: float         # 笔的最高价
    low: float          # 笔的最低价
    
    @property
    def is_up(self) -> bool:
        return self.direction == Direction.UP
    
    @property
    def length(self) -> float:
        return abs(self.end_price - self.start_price)


@dataclass
class Segment:
    """线段"""
    start_idx: int
    end_idx: int
    start_price: float
    end_price: float
    direction: Direction
    bis: List[Bi]       # 包含的笔
    
    @property
    def is_up(self) -> bool:
        return self.direction == Direction.UP
    
    @property
    def length(self) -> float:
        return abs(self.end_price - self.start_price)


@dataclass
class Zhongshu:
    """中枢"""
    start_idx: int
    end_idx: int
    high: float         # 中枢高点 (ZG)
    low: float          # 中枢低点 (ZD)
    segments: List[Segment]  # 构成中枢的线段
    
    @property
    def center(self) -> float:
        """中枢中心"""
        return (self.high + self.low) / 2
    
    @property
    def range(self) -> float:
        """中枢幅度"""
        return self.high - self.low


class ChanAnalyzer:
    """缠论分析器"""
    
    def __init__(self, df: pd.DataFrame, min_bi_length: float = 0.03):
        """
        初始化缠论分析器
        
        Args:
            df: K 线数据 DataFrame (包含 open, high, low, close)
            min_bi_length: 最小笔长度 (百分比，默认 3%)
        """
        self.df = df.reset_index(drop=True)
        self.min_bi_length = min_bi_length
        self.fractals: List[Fractal] = []
        self.bis: List[Bi] = []
        self.segments: List[Segment] = []
        self.zhongshus: List[Zhongshu] = []
        
    def analyze(self) -> Dict:
        """执行完整分析"""
        self._find_fractals()
        self._form_bis()
        self._form_segments()
        self._find_zhongshus()
        
        return {
            'fractals': self.fractals,
            'bis': self.bis,
            'segments': self.segments,
            'zhongshus': self.zhongshus,
            'current_trend': self._get_current_trend()
        }
    
    def _find_fractals(self):
        """识别所有分型"""
        df = self.df
        self.fractals = []
        
        for i in range(2, len(df) - 2):
            # 顶分型：中间 K 线最高价最高，左右各两根 K 线最高价都低于它
            if (df.loc[i, 'high'] > df.loc[i-1, 'high'] and 
                df.loc[i, 'high'] > df.loc[i-2, 'high'] and
                df.loc[i, 'high'] > df.loc[i+1, 'high'] and 
                df.loc[i, 'high'] > df.loc[i+2, 'high']):
                
                self.fractals.append(Fractal(
                    index=i,
                    price=df.loc[i, 'high'],
                    fractal_type=FractalType.TOP,
                    date=str(df.index[i])[:10] if hasattr(df.index[i], '__str__') else str(i),
                    high=df.loc[i, 'high'],
                    low=df.loc[i, 'low'],
                    close=df.loc[i, 'close']
                ))
            
            # 底分型：中间 K 线最低价最低，左右各两根 K 线最低价都高于它
            elif (df.loc[i, 'low'] < df.loc[i-1, 'low'] and 
                  df.loc[i, 'low'] < df.loc[i-2, 'low'] and
                  df.loc[i, 'low'] < df.loc[i+1, 'low'] and 
                  df.loc[i, 'low'] < df.loc[i+2, 'low']):
                
                self.fractals.append(Fractal(
                    index=i,
                    price=df.loc[i, 'low'],
                    fractal_type=FractalType.BOTTOM,
                    date=str(df.index[i])[:10] if hasattr(df.index[i], '__str__') else str(i),
                    high=df.loc[i, 'high'],
                    low=df.loc[i, 'low'],
                    close=df.loc[i, 'close']
                ))
        
        # 处理相邻同向分型，保留极值
        self._filter_fractals()
    
    def _filter_fractals(self):
        """过滤相邻同向分型"""
        if len(self.fractals) < 2:
            return
        
        filtered = [self.fractals[0]]
        for i in range(1, len(self.fractals)):
            curr = self.fractals[i]
            prev = filtered[-1]
            
            # 同向分型，保留极值
            if curr.fractal_type == prev.fractal_type:
                if curr.fractal_type == FractalType.TOP:
                    # 顶分型，保留更高的
                    if curr.price > prev.price:
                        filtered[-1] = curr
                else:
                    # 底分型，保留更低的
                    if curr.price < prev.price:
                        filtered[-1] = curr
            else:
                filtered.append(curr)
        
        self.fractals = filtered
    
    def _form_bis(self):
        """形成笔"""
        if len(self.fractals) < 2:
            return
        
        self.bis = []
        df = self.df
        
        for i in range(len(self.fractals) - 1):
            start_f = self.fractals[i]
            end_f = self.fractals[i + 1]
            
            # 确定方向
            if start_f.fractal_type == FractalType.BOTTOM:
                direction = Direction.UP
            else:
                direction = Direction.DOWN
            
            # 计算笔的高低点
            start_idx = start_f.index
            end_idx = end_f.index
            
            # 获取笔范围内的最高最低价
            bi_range = df.iloc[start_idx:end_idx + 1]
            bi_high = bi_range['high'].max()
            bi_low = bi_range['low'].min()
            
            # 检查笔长度
            length_pct = abs(end_f.price - start_f.price) / start_f.price
            if length_pct < self.min_bi_length:
                continue
            
            bi = Bi(
                start_idx=start_idx,
                end_idx=end_idx,
                start_price=start_f.price,
                end_price=end_f.price,
                direction=direction,
                start_fractal=start_f,
                end_fractal=end_f,
                high=bi_high,
                low=bi_low
            )
            
            self.bis.append(bi)
        
        # 过滤连续同向笔
        self._filter_bis()
    
    def _filter_bis(self):
        """过滤连续同向笔"""
        if len(self.bis) < 2:
            return
        
        filtered = [self.bis[0]]
        for i in range(1, len(self.bis)):
            curr = self.bis[i]
            prev = filtered[-1]
            
            # 同向笔，保留更长的
            if curr.direction == prev.direction:
                if curr.length > prev.length:
                    filtered[-1] = curr
            else:
                filtered.append(curr)
        
        self.bis = filtered
    
    def _form_segments(self):
        """形成线段"""
        if len(self.bis) < 3:
            return
        
        self.segments = []
        
        # 线段至少需要 3 笔
        i = 0
        while i < len(self.bis) - 2:
            # 找到线段起点
            start_bi = self.bis[i]
            
            # 寻找线段终点 (至少 3 笔，且方向改变)
            j = i + 3
            while j < len(self.bis):
                end_bi = self.bis[j]
                
                # 检查是否形成反向线段
                if self._is_segment_complete(self.bis[i:j+1]):
                    segment_bis = self.bis[i:j+1]
                    
                    # 线段方向由第一笔决定
                    direction = segment_bis[0].direction
                    
                    # 线段高低点
                    seg_high = max(bi.high for bi in segment_bis)
                    seg_low = min(bi.low for bi in segment_bis)
                    
                    segment = Segment(
                        start_idx=segment_bis[0].start_idx,
                        end_idx=segment_bis[-1].end_idx,
                        start_price=segment_bis[0].start_price,
                        end_price=segment_bis[-1].end_price,
                        direction=direction,
                        bis=segment_bis
                    )
                    
                    self.segments.append(segment)
                    i = j
                    break
                j += 1
            else:
                break
    
    def _is_segment_complete(self, bis: List[Bi]) -> bool:
        """判断是否形成完整线段"""
        if len(bis) < 3:
            return False
        
        # 检查是否有重叠区间
        first_bi = bis[0]
        last_bi = bis[-1]
        
        # 简单判断：最后一笔突破第一笔的高/低点
        if first_bi.direction == Direction.UP:
            return last_bi.low < first_bi.start_price
        else:
            return last_bi.high > first_bi.start_price
    
    def _find_zhongshus(self):
        """识别中枢"""
        if len(self.segments) < 3:
            return
        
        self.zhongshus = []
        
        i = 0
        while i < len(self.segments) - 2:
            # 检查连续三段是否有重叠
            seg1 = self.segments[i]
            seg2 = self.segments[i + 1]
            seg3 = self.segments[i + 2]
            
            # 计算重叠区间
            high = min(seg1.high if seg1.is_up else seg1.end_price,
                      seg2.high if seg2.is_up else seg2.end_price,
                      seg3.high if seg3.is_up else seg3.end_price)
            
            low = max(seg1.low if not seg1.is_up else seg1.start_price,
                     seg2.low if not seg2.is_up else seg2.start_price,
                     seg3.low if not seg3.is_up else seg3.start_price)
            
            if high > low:
                # 形成中枢
                zhongshu = Zhongshu(
                    start_idx=seg1.start_idx,
                    end_idx=seg3.end_idx,
                    high=high,
                    low=low,
                    segments=[seg1, seg2, seg3]
                )
                self.zhongshus.append(zhongshu)
                i += 3
            else:
                i += 1
    
    def _get_current_trend(self) -> str:
        """获取当前趋势"""
        if not self.bis:
            return "未知"
        
        last_bi = self.bis[-1]
        
        if last_bi.is_up:
            return "上涨"
        else:
            return "下跌"
    
    def get_signals(self) -> List[Dict]:
        """获取买卖信号"""
        signals = []
        
        # 基于中枢的买卖点
        for zs in self.zhongshus:
            # 第三类买点：向下离开中枢后，向上回抽不进入中枢
            # 第三类卖点：向上离开中枢后，向下回抽不进入中枢
            pass
        
        return signals
    
    def print_analysis(self):
        """打印分析结果"""
        print("\n" + "="*80)
        print("缠论结构分析")
        print("="*80)
        
        print(f"\n分型数量：{len(self.fractals)}")
        if self.fractals:
            print(f"  顶分型：{sum(1 for f in self.fractals if f.fractal_type == FractalType.TOP)}")
            print(f"  底分型：{sum(1 for f in self.fractals if f.fractal_type == FractalType.BOTTOM)}")
            print(f"  最新分型：{self.fractals[-1].fractal_type.name} @ {self.fractals[-1].price:.2f}")
        
        print(f"\n笔数量：{len(self.bis)}")
        if self.bis:
            up_bis = sum(1 for b in self.bis if b.is_up)
            down_bis = len(self.bis) - up_bis
            print(f"  向上笔：{up_bis}, 向下笔：{down_bis}")
            print(f"  最新笔：{'↑' if self.bis[-1].is_up else '↓'} "
                  f"{self.bis[-1].start_price:.2f} → {self.bis[-1].end_price:.2f} "
                  f"({self.bis[-1].length:.2f}%)")
        
        print(f"\n线段数量：{len(self.segments)}")
        if self.segments:
            print(f"  最新线段：{'↑' if self.segments[-1].is_up else '↓'} "
                  f"{self.segments[-1].start_price:.2f} → {self.segments[-1].end_price:.2f}")
        
        print(f"\n中枢数量：{len(self.zhongshus)}")
        for i, zs in enumerate(self.zhongshus[-3:], 1):
            print(f"  中枢{i}: [{zs.low:.2f}, {zs.high:.2f}] 幅度:{zs.range:.2f}%")
        
        print(f"\n当前趋势：{self._get_current_trend()}")
        print("="*80 + "\n")


# 测试
if __name__ == '__main__':
    # 创建测试数据
    dates = pd.date_range('2024-01-01', periods=100, freq='D')
    np.random.seed(42)
    
    # 生成随机 K 线
    close = 100 + np.cumsum(np.random.randn(100) * 2)
    high = close + np.abs(np.random.randn(100))
    low = close - np.abs(np.random.randn(100))
    open_price = close - np.random.randn(100)
    
    df = pd.DataFrame({
        'open': open_price,
        'high': high,
        'low': low,
        'close': close
    }, index=dates)
    
    analyzer = ChanAnalyzer(df)
    result = analyzer.analyze()
    analyzer.print_analysis()
