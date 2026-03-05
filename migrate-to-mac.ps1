# PowerShell 脚本：Windows 数据备份到 Mac
# 用途：打包 OpenClaw 工作区数据，准备迁移到 Mac

Write-Host "🚀 OpenClaw Windows 数据备份脚本" -ForegroundColor Green
Write-Host "=================================" -ForegroundColor Green

# 设置路径
$OPENCLAW_PATH = "$env:USERPROFILE\.openclaw"
$WORKSPACE_PATH = "$OPENCLAW_PATH\workspace"
$BACKUP_PATH = "$OPENCLAW_PATH\backup"
$BACKUP_FILE = "$BACKUP_PATH\openclaw-mac-backup.tar.gz"

# 创建备份目录
if (!(Test-Path $BACKUP_PATH)) {
    New-Item -ItemType Directory -Path $BACKUP_PATH | Out-Null
    Write-Host "✅ 创建备份目录：$BACKUP_PATH" -ForegroundColor Green
}

# 检查工作区是否存在
if (!(Test-Path $WORKSPACE_PATH)) {
    Write-Host "❌ 工作区不存在：$WORKSPACE_PATH" -ForegroundColor Red
    exit 1
}

Write-Host "📁 工作区路径：$WORKSPACE_PATH" -ForegroundColor Cyan

# 使用 Git 备份 (推荐)
Write-Host "`n📦 方法 1: Git 备份 (推荐)" -ForegroundColor Yellow
Write-Host "-----------------------------------" -ForegroundColor Gray

$gitInit = Read-Host "是否初始化 Git 仓库并推送？(y/n)"

if ($gitInit -eq 'y' -or $gitInit -eq 'Y') {
    $repoUrl = Read-Host "输入 Git 仓库地址 (GitHub/Gitee)"
    
    Set-Location $WORKSPACE_PATH
    
    # 初始化 Git
    if (!(Test-Path ".git")) {
        git init
        Write-Host "✅ Git 仓库初始化完成" -ForegroundColor Green
    }
    
    # 添加所有文件
    git add .
    git commit -m "Backup for Mac migration - $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
    
    # 推送
    git remote add origin $repoUrl 2>$null
    git push -u origin main 2>$null
    if ($LASTEXITCODE -ne 0) {
        git push -u origin master
    }
    
    Write-Host "✅ Git 备份完成！" -ForegroundColor Green
    Write-Host "📝 在 Mac 上执行：git clone $repoUrl ~/.openclaw/workspace" -ForegroundColor Cyan
}

# 使用 tar 备份
Write-Host "`n📦 方法 2: 压缩包备份" -ForegroundColor Yellow
Write-Host "-----------------------------------" -ForegroundColor Gray

$createTar = Read-Host "是否创建 tar.gz 压缩包？(y/n)"

if ($createTar -eq 'y' -or $createTar -eq 'Y') {
    Set-Location $OPENCLAW_PATH
    
    # 排除不必要的文件
    $exclude = @("--exclude=node_modules", "--exclude=.git", "--exclude=*.log", "--exclude=__pycache__")
    
    # 使用 wsl tar 或 7z
    if (Get-Command wsl -ErrorAction SilentlyContinue) {
        wsl tar -czf "$BACKUP_FILE" workspace
        Write-Host "✅ 压缩包创建完成：$BACKUP_FILE" -ForegroundColor Green
    } else {
        # 使用 PowerShell 压缩
        Compress-Archive -Path "$WORKSPACE_PATH\*" -DestinationPath "$BACKUP_PATH\openclaw-workspace.zip" -Force
        Write-Host "✅ ZIP 压缩包创建完成：$BACKUP_PATH\openclaw-workspace.zip" -ForegroundColor Green
    }
    
    Write-Host "📝 将此文件传输到 Mac，然后解压到 ~/.openclaw/" -ForegroundColor Cyan
}

# 备份配置文件
Write-Host "`n📦 备份配置文件" -ForegroundColor Yellow
Write-Host "-----------------------------------" -ForegroundColor Gray

if (Test-Path "$OPENCLAW_PATH\config.json") {
    Copy-Item "$OPENCLAW_PATH\config.json" "$BACKUP_PATH\config.json" -Force
    Write-Host "✅ 配置文件已备份：$BACKUP_PATH\config.json" -ForegroundColor Green
    Write-Host "⚠️  注意：Mac 上需要修改路径和 API 密钥" -ForegroundColor Yellow
}

# 生成迁移清单
Write-Host "`n📋 生成迁移清单" -ForegroundColor Yellow
Write-Host "-----------------------------------" -ForegroundColor Gray

$manifest = @"
# OpenClaw 迁移清单
生成时间：$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
源电脑：$env:COMPUTERNAME
用户：$env:USERNAME

## 备份内容
- 工作区文件：✓
- 配置文件：✓
- 会话历史：(可选)

## Mac 部署步骤
1. 安装 Homebrew: /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
2. 安装 Node.js: brew install node@20
3. 安装 Python: brew install python@3.11
4. 安装 OpenClaw: npm install -g openclaw-cn
5. 恢复数据：解压备份到 ~/.openclaw/
6. 配置 API 密钥：openclaw config
7. 启动服务：openclaw gateway start

## 注意事项
- Mac 路径：~/.openclaw/workspace (不是 C:\Users\...)
- 使用 python3 和 pip3 命令
- M1/M2/M3 芯片使用 ARM64 版本 Node.js
"@

$manifest | Out-File "$BACKUP_PATH\MIGRATION.md" -Encoding utf8
Write-Host "✅ 迁移清单已生成：$BACKUP_PATH\MIGRATION.md" -ForegroundColor Green

Write-Host "`n=================================" -ForegroundColor Green
Write-Host "🎉 备份完成！" -ForegroundColor Green
Write-Host "=================================" -ForegroundColor Green
Write-Host "`n下一步操作：" -ForegroundColor Cyan
Write-Host "1. 将备份文件传输到 Mac (云盘/网络/U 盘)" -ForegroundColor White
Write-Host "2. 在 Mac 上运行 mac-setup.sh 脚本" -ForegroundColor White
Write-Host "3. 配置 API 密钥" -ForegroundColor White
Write-Host "4. 启动服务" -ForegroundColor White

Write-Host "`n备份位置：$BACKUP_PATH" -ForegroundColor Cyan
