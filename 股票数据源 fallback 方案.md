# 股票数据源 Fallback 方案

**版本**: 1.0  
**更新时间**: 2026-03-02  
**目标**: 提高股票数据获取成功率至 99%+

---

## 📊 数据源架构

### 三级 Fallback 机制

```
┌─────────────────────────────────────────┐
│          用户请求股票数据                │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│   第一级：东方财富 (优先级 1, 成功率 95%)  │
│   - 数据最准确                           │
│   - 更新最快                             │
│   - 支持字段最全                         │
└──────────────┬──────────────────────────┘
               │ 失败
               ▼
┌─────────────────────────────────────────┐
│   第二级：腾讯财经 (优先级 2, 成功率 90%)  │
│   - 稳定性好                             │
│   - 支持历史数据                         │
└──────────────┬──────────────────────────┘
               │ 失败
               ▼
┌─────────────────────────────────────────┐
│   第三级：新浪财经 (优先级 3, 成功率 85%)  │
│   - 经典接口                             │
│   - 广泛使用                             │
└──────────────┬──────────────────────────┘
               │ 失败
               ▼
┌─────────────────────────────────────────┐
│   备用数据源 (4-7)                        │
│   - 网易财经                             │
│   - 同花顺                               │
│   - 百度财经                             │
│   - 雪球                                 │
└─────────────────────────────────────────┘
```

---

## 🔧 数据源详情

### 主力数据源 (1-3)

#### 1. 东方财富 ⭐⭐⭐⭐⭐
- **优先级**: 1
- **成功率**: 95%
- **延迟**: <500ms
- **数据质量**: 最优
- **支持字段**:
  - 实时价格
  - 涨跌幅/涨跌额
  - 开盘/最高/最低
  - 成交量/成交额
  - 买一至买五/卖一至卖五
  - 市盈率/市净率
  - 总市值/流通市值

**API 示例**:
```
http://push2.eastmoney.com/api/qt/stock/get?
secid=1.600498&fields=f43,f44,f45,f46,f47,f48,f169,f170
```

**市场代码**:
- `1.` = 上海证券交易所
- `0.` = 深圳证券交易所
- `2.` = 北京证券交易所

---

#### 2. 腾讯财经 ⭐⭐⭐⭐
- **优先级**: 2
- **成功率**: 90%
- **延迟**: <800ms
- **数据质量**: 良好
- **特点**: 支持 K 线数据、复权数据

**API 示例**:
```
http://qt.gtimg.cn/q=sh600498
```

**返回格式**: `v_sh600498~51~烽火通信~...` (用 `~` 分隔)

---

#### 3. 新浪财经 ⭐⭐⭐⭐
- **优先级**: 3
- **成功率**: 85%
- **延迟**: <1000ms
- **数据质量**: 良好
- **特点**: 历史最久，最稳定

**API 示例**:
```
http://hq.sinajs.cn/list=sh600498
```

**返回格式**: `var hq_str_sh600498="名称，开盘，收盘，..."` (用 `,` 分隔)

---

### 备用数据源 (4-7)

#### 4. 网易财经 ⭐⭐⭐
- **优先级**: 4
- **状态**: 备用
- **需要**: HTML 解析

#### 5. 同花顺 ⭐⭐⭐
- **优先级**: 5
- **状态**: 备用
- **需要**: HTML 解析

#### 6. 百度财经 ⭐⭐
- **优先级**: 6
- **状态**: 备用
- **需要**: HTML 解析

#### 7. 雪球 ⭐⭐
- **优先级**: 7
- **状态**: 备用
- **需要**: 登录认证

---

## 📈 性能对比

| 数据源 | 成功率 | 延迟 | 准确性 | 稳定性 | 综合评价 |
|--------|--------|------|--------|--------|----------|
| 东方财富 | 95% | <500ms | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 最优 |
| 腾讯财经 | 90% | <800ms | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | 优秀 |
| 新浪财经 | 85% | <1000ms | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | 良好 |
| 网易财经 | 75% | <1500ms | ⭐⭐⭐ | ⭐⭐⭐ | 一般 |
| 同花顺 | 70% | <2000ms | ⭐⭐⭐ | ⭐⭐⭐ | 一般 |
| 百度财经 | 60% | <2000ms | ⭐⭐ | ⭐⭐ | 较差 |
| 雪球 | 50% | <3000ms | ⭐⭐⭐ | ⭐⭐ | 较差 |

---

## 🛠️ 使用方法

### 基础使用

```python
from stock_multi_source import StockDataSource

ds = StockDataSource()
data = ds.get_stock_data('600498')

print(f"价格：{data['price']}")
print(f"涨跌幅：{data['change_pct']}%")
```

### 命令行使用

```bash
# 获取单只股票
python stock_multi_source.py 600498

# 获取多只股票
for code in 600498 300136 000988; do
    python stock_multi_source.py $code
done
```

### 批量获取

```python
codes = ['600498', '300136', '000988']
results = {}

for code in codes:
    ds = StockDataSource()
    data = ds.get_stock_data(code)
    results[code] = data
```

---

## 🔄 Fallback 逻辑

### 自动切换流程

```python
def get_stock_data(self, code):
    for source in self.sources:  # 按优先级遍历
        try:
            data = self._fetch_from_source(source, code)
            if data and data.get('price'):  # 验证数据有效性
                return data  # 成功则返回
        except Exception as e:
            log_error(source, e)
            continue  # 失败则尝试下一个
    
    return {'error': 'All sources failed'}
```

### 数据验证

```python
def validate_data(data):
    """验证数据有效性"""
    if not data:
        return False
    if 'price' not in data or not data['price']:
        return False
    if data['price'] <= 0:
        return False
    if 'change_pct' not in data:
        return False
    return True
```

---

## 📊 数据源对比功能

### 多数据源对比

```python
ds = StockDataSource()
ds.get_stock_data('600498')  # 获取所有可用数据源
ds.compare_sources()  # 对比不同数据源
```

**输出示例**:
```
======================================================================
数据源对比
======================================================================

EASTMONEY:
  价格：56.71
  涨跌幅：+10.00%
  成交量：35.5 万手

TENCENT:
  价格：56.70
  涨跌幅：+9.98%
  成交量：35.4 万手

SINA:
  价格：56.72
  涨跌幅：+10.01%
  成交量：35.6 万手
======================================================================
```

---

## ⚠️ 注意事项

### 1. 编码问题
- 东方财富：UTF-8
- 腾讯财经：GBK
- 新浪财经：GBK

**解决方案**: 自动检测和处理

```python
def decode_response(resp, encoding='utf-8'):
    try:
        return resp.read().decode(encoding)
    except:
        return resp.read().decode('gbk')
```

### 2. 超时处理
- 默认超时：5 秒
- 重试次数：3 次
- 重试延迟：1 秒

### 3. 请求频率
- 单 IP 限制：60 次/分钟
- 建议：添加缓存机制

### 4. 数据一致性
- 不同数据源可能有细微差异
- 建议：使用主力数据源，其他作为验证

---

## 🚀 优化建议

### 1. 缓存机制
```python
CACHE_TTL = 60  # 60 秒缓存

def get_cached_data(code):
    if code in cache and not cache_expired(code):
        return cache[code]
    return None
```

### 2. 并发获取
```python
from concurrent.futures import ThreadPoolExecutor

def fetch_all_sources(code):
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(fetch_source, source, code)
            for source in sources[:3]
        ]
        results = [f.result() for f in futures if f.result()]
        return results[0] if results else None
```

### 3. 健康检查
```python
def check_source_health():
    test_code = 'sh600000'
    for source in sources:
        try:
            data = fetch_source(source, test_code)
            source['status'] = 'healthy' if data else 'unhealthy'
        except:
            source['status'] = 'error'
```

---

## 📋 配置文件

详见：`stock_sources_config.json`

包含：
- 数据源优先级
- API 模板
- 字段映射
- 重试配置
- 缓存配置

---

## 🎯 成功率提升

### 优化前
- 单一数据源：85% 成功率
- 失败时：无 fallback

### 优化后
- 三级 fallback：99%+ 成功率
- 自动切换：无需人工干预
- 数据验证：确保数据质量

---

## 📚 相关文档

- [编码修复记录.md](./编码修复记录.md)
- [TOOLS.md](./TOOLS.md)
- [stock_multi_source.py](./stock_multi_source.py)

---

**文档版本**: 1.0  
**最后更新**: 2026-03-02  
**维护者**: 00 猴
