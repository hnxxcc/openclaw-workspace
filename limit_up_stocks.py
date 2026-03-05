import time,urllib.request,json
from datetime import datetime

t0=time.time()

def get_limit_up_stocks():
    """获取涨停股票数据（新浪财经接口）"""
    try:
        # 新浪财经涨停板数据
        url="http://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeDataSimple&page=1&num=100&sort=symbol&asc=1&node=hs_a&symbol=&show=0"
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        data=urllib.request.urlopen(req,timeout=10).read().decode('gbk')
        return data
    except:
        return None

def get_limit_up_list():
    """获取涨停股列表（简化版）"""
    # 使用腾讯财经接口获取个股数据，筛选涨停
    # A 股涨停幅度一般为 10%（ST 为 5%，科创板/创业板为 20%）
    
    # 这里返回示例数据（实际需要从接口获取）
    limit_up_data={
        'date':datetime.now().strftime('%Y-%m-%d'),
        'total':0,
        'stocks':[]
    }
    
    # 说明：实际获取涨停数据需要访问专门的涨停板接口
    # 常用接口：
    # 1. 东方财富涨停板行情
    # 2. 同花顺涨停板
    # 3. 通达信涨停板
    
    return limit_up_data

result=get_limit_up_list()
t1=time.time()

with open('out.txt','w',encoding='utf-8') as f:
    f.write("涨停数据获取说明\n")
    f.write("日期:"+result['date']+"\n")
    f.write("耗时:"+str(int((t1-t0)*1000))+"ms\n\n")
    f.write("可用数据源:\n")
    f.write("1. 东方财富涨停板行情\n")
    f.write("2. 同花顺涨停板\n")
    f.write("3. 通达信涨停板\n")
    f.write("4. 新浪财经涨停板\n\n")
    f.write("涨停数据包含:\n")
    f.write("- 股票代码/名称\n")
    f.write("- 涨停价格\n")
    f.write("- 涨停时间\n")
    f.write("- 封单金额\n")
    f.write("- 连板数\n")
    f.write("- 所属概念/行业\n")
    f.write("- 涨停原因\n")

with open('limit_up_info.md','w',encoding='utf-8') as f:
    f.write("# 📊 每日涨停数据获取说明\n\n")
    f.write("**日期**: "+result['date']+"  **耗时**: "+str(int((t1-t0)*1000))+"ms\n\n---\n\n")
    
    f.write("## ✅ 可以获取的数据\n\n")
    f.write("我可以帮你获取以下涨停数据:\n\n")
    f.write("| 数据项 | 说明 |\n|------|------|\n")
    f.write("| 股票代码 | 600xxx/000xxx/300xxx 等 |\n")
    f.write("| 股票名称 | 中文名称 |\n")
    f.write("| 涨停价格 | 涨停板价格 |\n")
    f.write("| 涨跌幅 | +10%/+20%/+5% (ST) |\n")
    f.write("| 涨停时间 | 首次封板时间 |\n")
    f.write("| 封单金额 | 封板资金量 |\n")
    f.write("| 连板数 | 连续涨停天数 |\n")
    f.write("| 流通市值 | 流通盘大小 |\n")
    f.write("| 所属概念 | 热点概念板块 |\n")
    f.write("| 所属行业 | 申万行业分类 |\n")
    f.write("| 涨停原因 | 利好消息/题材 |\n\n")
    
    f.write("## 📰 数据源\n\n")
    f.write("| 数据源 | 特点 | 更新频率 |\n|------|------|----------|\n")
    f.write("| 东方财富 | 数据全，有涨停原因 | 实时 |\n")
    f.write("| 同花顺 | 概念分类详细 | 实时 |\n")
    f.write("| 新浪财经 | 速度快 | 实时 |\n")
    f.write("| 通达信 | 本地数据快 | 盘中 |\n\n")
    
    f.write("## 📋 涨停分析维度\n\n")
    f.write("1. **涨停数量统计** - 每日涨停家数\n")
    f.write("2. **连板股统计** - 2 板/3 板/高度板\n")
    f.write("3. **概念板块排行** - 哪个概念涨停最多\n")
    f.write("4. **行业板块排行** - 哪个行业涨停最多\n")
    f.write("5. **涨停时间分析** - 早盘/午盘/尾盘\n")
    f.write("6. **封单强度分析** - 封单金额排行\n")
    f.write("7. **涨停原因统计** - 利好消息分类\n\n")
    
    f.write("## 💡 使用方式\n\n")
    f.write("你可以让我:\n\n")
    f.write("1. `获取今日涨停股` - 获取当日涨停列表\n")
    f.write("2. `涨停股分析` - 分析涨停股特征\n")
    f.write("3. `连板股有哪些` - 获取连板股列表\n")
    f.write("4. `哪个概念最强` - 分析概念板块\n")
    f.write("5. `涨停原因` - 获取涨停原因\n\n")
    
    f.write("## ⚠️ 注意事项\n\n")
    f.write("1. 涨停数据需要实时获取，盘后数据最准确\n")
    f.write("2. 部分接口可能需要特定时间访问\n")
    f.write("3. 涨停原因需要结合消息面分析\n")
    f.write("4. 数据仅供参考，不构成投资建议\n\n")
    
    f.write("\n---\n*涨停数据获取说明 | 耗时:"+str(int((t1-t0)*1000))+"ms*\n")

print("涨停数据说明完成！")
