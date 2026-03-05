REM 创建简单的 1x1 像素 PNG 作为临时图标
REM 这是一个有效的最小 PNG 文件

powershell -Command "[System.IO.File]::WriteAllBytes('C:\Users\73483\.openclaw\workspace\clawdbot-extension\icon16.png', [byte[]]@(137,80,78,71,13,10,26,10,0,0,0,13,73,72,68,82,0,0,0,1,0,0,0,1,8,2,0,0,0,146,87,81,221,0,0,0,1,115,82,71,66,0,174,206,28,235,0,0,0,12,73,68,65,84,8,215,99,249,207,240,255,63,0,7,3,3,0,217,198,122,243,0,0,0,0,73,69,78,68,174,66,96,130))"

powershell -Command "Copy-Item 'C:\Users\73483\.openclaw\workspace\clawdbot-extension\icon16.png' 'C:\Users\73483\.openclaw\workspace\clawdbot-extension\icon48.png'"

powershell -Command "Copy-Item 'C:\Users\73483\.openclaw\workspace\clawdbot-extension\icon16.png' 'C:\Users\73483\.openclaw\workspace\clawdbot-extension\icon128.png'"

echo "Icons created successfully!"
