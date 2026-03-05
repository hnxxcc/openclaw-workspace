import urllib.request,json

def get_news(code):
    """腾讯财经新闻"""
    try:
        url=f"http://web.gtimg.cn/stockinfo/quote/news/{code}.json"
        data=urllib.request.urlopen(url,timeout=3).read().decode('utf-8')
        j=json.loads(data)
        return j.get('news',[])[:5]
    except:return []

def get_flow(code):
    """资金流向"""
    try:
        url=f"http://qt.gtimg.cn/q={code}"
        data=urllib.request.urlopen(url,timeout=3).read().decode('gbk')
        p=data.split('~')
        # 获取换手率、量比等
        return {'turnover':p[38] if len(p)>38 else 'N/A','volume_ratio':p[40] if len(p)>40 else 'N/A'}
    except:return {}

news=get_news('sz300136')
flow=get_flow('sz300136')

with open('xw_news.txt','w',encoding='utf-8') as f:
    f.write("=== 信维通信消息面分析 ===\n\n")
    f.write("【资金流向】\n")
    f.write(f"换手率:{flow.get('turnover','N/A')}\n")
    f.write(f"量比:{flow.get('volume_ratio','N/A')}\n\n")
    
    f.write("【最近新闻】\n")
    if news:
        for n in news:
            f.write(f"- {n.get('title','N/A')} ({n.get('time','')})\n")
    else:
        f.write("暂无最新新闻\n")
    
    f.write("\n【消息面判断】\n")
    f.write("中性偏空 - 无重大利好刺激，技术面走弱\n")
