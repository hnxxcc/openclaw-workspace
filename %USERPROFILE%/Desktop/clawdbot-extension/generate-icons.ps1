# 生成 Clawdbot 扩展图标
# 需要安装 ImageMagick 或使用在线工具生成图标

# 方法 1: 使用在线工具
# 访问 https://www.favicongenerator.com/ 生成 16x16, 48x48, 128x128 的 PNG 图标

# 方法 2: 使用 PowerShell 生成简单色块图标（临时用）
$colors = @("#667eea", "#764ba2")

function New-SimpleIcon {
    param(
        [int]$Size,
        [string]$OutputPath
    )
    
    # 创建一个简单的渐变色块作为临时图标
    Add-Type -AssemblyName System.Drawing
    
    $bitmap = New-Object System.Drawing.Bitmap($Size, $Size)
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    
    # 填充渐变背景
    $brush = New-Object System.Drawing.Drawing2D.LinearGradientBrush(
        (New-Object System.Drawing.Rectangle(0, 0, $Size, $Size)),
        [System.Drawing.Color]::FromArgb(102, 126, 234),
        [System.Drawing.Color]::FromArgb(118, 75, 162),
        [System.Drawing.Drawing2D.LinearGradientMode]::ForwardDiagonal
    )
    
    $graphics.FillRectangle($brush, 0, 0, $Size, $Size)
    
    # 绘制简单的机器人图标（圆形）
    $centerX = $Size / 2
    $centerY = $Size / 2
    $radius = $Size / 4
    
    $whiteBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
    $graphics.FillEllipse($whiteBrush, $centerX - $radius, $centerY - $radius, $radius * 2, $radius * 2)
    
    # 保存
    $bitmap.Save($OutputPath, [System.Drawing.Imaging.ImageFormat]::Png)
    
    # 清理
    $graphics.Dispose()
    $bitmap.Dispose()
    $brush.Dispose()
    $whiteBrush.Dispose()
    
    Write-Host "Generated icon: $OutputPath"
}

# 生成三个尺寸的图标
$extensionPath = "C:\Users\73483\.openclaw\workspace\clawdbot-extension"

New-SimpleIcon -Size 16 -OutputPath "$extensionPath\icon16.png"
New-SimpleIcon -Size 48 -OutputPath "$extensionPath\icon48.png"
New-SimpleIcon -Size 128 -OutputPath "$extensionPath\icon128.png"

Write-Host "All icons generated successfully!"
