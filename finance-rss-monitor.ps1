# 财经 RSS 监控脚本
# 使用说明：.\finance-rss-monitor.ps1

# RSS 源列表
$RSS_FEEDS = @(
    @{Name="新浪财经 - 要闻"; Url="http://finance.sina.com.cn/rss/rollnews.xml"},
    @{Name="东方财富 - 快讯"; Url="http://rss.eastmoney.com/news/zhuanlan.xml"},
    @{Name="华尔街见闻"; Url="https://wallstreetcn.com/rss"},
    @{Name="财新网"; Url="http://rss.caixin.com/m/cache/caixin_rss.xml"}
)

# 数据存储目录
$DATA_DIR = "$env:USERPROFILE\.openclaw\workspace\rss-cache"
if (!(Test-Path $DATA_DIR)) {
    New-Item -ItemType Directory -Path $DATA_DIR -Force | Out-Null
}

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  财经 RSS 监控器" -ForegroundColor Cyan
Write-Host "  检查时间：$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

foreach ($feed in $RSS_FEEDS) {
    Write-Host "📰 检查：$($feed.Name)" -ForegroundColor Yellow
    
    try {
        # 下载 RSS
        $cacheFile = "$DATA_DIR\$($feed.Name).xml"
        $webClient = New-Object System.Net.WebClient
        $webClient.Headers.Add("User-Agent", "Mozilla/5.0")
        $content = $webClient.DownloadString($feed.Url)
        $content | Out-File -FilePath $cacheFile -Encoding utf8
        
        # 解析 RSS
        [xml]$rss = $content
        $items = $rss.rss.channel.item | Select-Object -First 5
        
        Write-Host "  最新 5 条：" -ForegroundColor Green
        foreach ($item in $items) {
            $title = $item.title
            $pubDate = $item.pubDate
            $link = $item.link
            
            Write-Host "  • $title" -ForegroundColor White
            Write-Host "    时间：$pubDate" -ForegroundColor Gray
            Write-Host "    链接：$link" -ForegroundColor Gray
            Write-Host ""
        }
    }
    catch {
        Write-Host "  ❌ 读取失败：$($_.Exception.Message)" -ForegroundColor Red
    }
    
    Write-Host ""
}

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  检查完成" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
