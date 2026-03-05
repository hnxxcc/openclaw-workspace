import urllib.request,json,time
def get(code):
    try:
        u=f"http://qt.gtimg.cn/q={code}"
        d=urllib.request.urlopen(u,timeout=3).read().decode('gbk')
        p=d.split('~')
        return float(p[3]),float(p[4]),p[1]
    except:return None
t0=time.time()
r=get('sh600498');fw=(r[0],(r[0]-r[1])/r[1]*100) if r else None
r=get('sz300136');xw=(r[0],(r[0]-r[1])/r[1]*100) if r else None
t1=time.time()
with open('out.txt','w') as f:
    if fw:f.write(f"烽火:{fw[0]:.2f}({fw[1]:+.2f}%)\n")
    if xw:f.write(f"信维:{xw[0]:.2f}({xw[1]:+.2f}%)\n")
    f.write(f"耗时:{(t1-t0)*1000:.0f}ms\n")
