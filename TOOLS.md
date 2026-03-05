# TOOLS.md - Local Notes

Skills define *how* tools work. This file is for *your* specifics — the stuff that's unique to your setup.

## What Goes Here

Things like:
- Camera names and locations
- SSH hosts and aliases  
- Preferred voices for TTS
- Speaker/room names
- Device nicknames
- Anything environment-specific

## Examples

```markdown
### Cameras
- living-room → Main area, 180° wide angle
- front-door → Entrance, motion-triggered

### SSH
- home-server → 192.168.1.100, user: admin

### TTS
- Preferred voice: "Nova" (warm, slightly British)
- Default speaker: Kitchen HomePod
```

## Why Separate?

Skills are shared. Your setup is yours. Keeping them apart means you can update skills without losing your notes, and share skills without leaking your infrastructure.

---

Add whatever helps you do your job. This is your cheat sheet.

---

## 📈 股票威科夫深度分析模板

**输出格式（7 段式）**：

1️⃣ **实时数据** - 最新价、涨跌幅、成交量、成交额、最高/最低价

2️⃣ **🔄 威科夫深度分析** - 周期阶段判断 + 证据链表格 + 量价关系 + 信号序列

3️⃣ **📍 关键位置** - 强支撑、中支撑、阻力 1、阻力 2（表格形式）

4️⃣ **📊 威科夫信号序列** - SC/AR/ST/Spring/SOS/LPS/UT/UTAD 状态表

5️⃣ **💼 交易策略** - 激进/保守/确认三档策略（入场点、止损点、目标位、仓位）

6️⃣ **⚖️ 风险收益比** - 各策略的风险/收益/比率计算 + 综合评估

7️⃣ **📰 消息面分析** - 行业/公司/资金/情绪四维分析 + 催化剂 + 评分

**记录方式**：
- 分析完成后写入 `memory/YYYY-MM-DD.md` 的"📈 股票跟踪"部分
- 长期跟踪股票可加入 `memory/股票跟踪.md`（待创建）

---

## 🌐 股票数据获取方式（重要偏好）

### 方式一：Playwright 浏览器快速抓取 ⭐⭐⭐⭐⭐

**默认方式**，适合获取实时股价和详细数据

**原因**:
- ✅ 直接访问东方财富/同花顺官网，数据最准确
- ✅ 无需 API 密钥，无调用限制
- ✅ 支持动态加载页面，获取完整数据
- ✅ 速度快（10 秒内完成）

**标准流程**:
```python
from playwright.sync_api import sync_playwright

# 1. 启动浏览器（headless 模式）
browser = p.chromium.launch(headless=True, args=['--disable-gpu'])
page = browser.new_page()

# 2. 快速加载（domcontentloaded，10 秒超时）
page.goto('https://quote.eastmoney.com/sz003009.html', wait_until='domcontentloaded', timeout=10000)

# 3. 等待动态内容
page.wait_for_timeout(2000)

# 4. 提取数据（多选择器 fallback）
price = page.query_selector('[class*="price"]').inner_text()

# 5. 关闭浏览器
browser.close()
```

**脚本位置**:
- `workspace/stock_browser.py` - 快速获取股价
- `workspace/get_stock_details.py` - 获取详细数据

---

### 方式二：多数据源 Fallback ⭐⭐⭐⭐⭐

**增强方式**，适合需要高可用性的场景

**特点**:
- ✅ 7 个数据源自动 fallback
- ✅ 成功率 99%+
- ✅ 自动选择最优数据源
- ✅ 支持数据源对比

**数据源优先级**:
1. **东方财富** (优先级 1, 成功率 95%) - 最优
2. **腾讯财经** (优先级 2, 成功率 90%) - 优秀
3. **新浪财经** (优先级 3, 成功率 85%) - 良好
4. **网易财经** (优先级 4, 备用)
5. **同花顺** (优先级 5, 备用)
6. **百度财经** (优先级 6, 备用)
7. **雪球** (优先级 7, 备用)

**标准流程**:
```python
from stock_multi_source import StockDataSource

ds = StockDataSource()
data = ds.get_stock_data('600498')  # 自动尝试所有数据源

print(f"价格：{data['price']}")  # 使用最优数据源
```

**脚本位置**:
- `workspace/stock_multi_source.py` - 多数据源版本
- `workspace/stock_sources_config.json` - 配置文件

**详细文档**: [`股票数据源 fallback 方案.md`](./股票数据源 fallback 方案.md)

---

### 方式三：单一 API 接口 ⭐⭐⭐

**简化方式**，适合快速测试

**可用接口**:
- 东方财富 API
- 腾讯财经 API
- 新浪财经 API

**脚本位置**:
- `workspace/stock_fast.py` - 东方财富接口
- `workspace/stock_fast_get.py` - 多接口 fallback
- `workspace/get_stock_data.py` - 批量获取

---

### 数据源选择建议

| 场景 | 推荐方式 | 原因 |
|------|---------|------|
| 实时股价 | Playwright | 最准确 |
| 批量获取 | 多数据源 Fallback | 成功率高 |
| 历史数据 | 腾讯财经 | 支持 K 线 |
| 快速测试 | 单一 API | 简单快速 |
| 关键任务 | 多数据源 Fallback | 最可靠 |

---
