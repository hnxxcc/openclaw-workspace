# OpenClaw 迁移指南 - Windows 到 Mac

**最后更新**: 2026-03-05  
**目标**: 将 OpenClaw 从 Windows 迁移到全新 Mac mini

---

## 📋 迁移概览

| 步骤 | 操作 | 预计时间 |
|------|------|---------|
| 1 | Windows 数据备份 | 5 分钟 |
| 2 | 传输备份文件到 Mac | 5-10 分钟 |
| 3 | Mac 环境部署 | 10-15 分钟 |
| 4 | 配置和验证 | 5 分钟 |
| **总计** | | **25-35 分钟** |

---

## 🪟 第一步：Windows 数据备份

### 方法 A: 使用 PowerShell 脚本 (推荐)

```powershell
# 1. 打开 PowerShell
# Win+X → Windows PowerShell (管理员)

# 2. 进入工作区
cd C:\Users\73483\.openclaw\workspace

# 3. 运行备份脚本
.\migrate-to-mac.ps1
```

**脚本会**：
- ✅ 创建 Git 备份 (可选)
- ✅ 创建 tar.gz/zip 压缩包
- ✅ 备份配置文件
- ✅ 生成迁移清单

### 方法 B: 手动备份

```powershell
# 1. 创建备份目录
mkdir C:\Users\73483\.openclaw\backup

# 2. 压缩工作区
Compress-Archive -Path "C:\Users\73483\.openclaw\workspace\*" -DestinationPath "C:\Users\73483\.openclaw\backup\openclaw-workspace.zip"

# 3. 复制配置文件
Copy-Item "C:\Users\73483\.openclaw\config.json" "C:\Users\73483\.openclaw\backup\"
```

### 方法 C: Git 备份 (最可靠)

```powershell
cd C:\Users\73483\.openclaw\workspace

git init
git add .
git commit -m "Backup for Mac migration"

# 推送到 GitHub/Gitee
git remote add origin <你的仓库地址>
git push -u origin main
```

---

## 📦 第二步：传输备份到 Mac

### 方式 1: 云盘 (推荐)
- 百度网盘
- 阿里云盘
- 腾讯微云
- iCloud Drive

### 方式 2: 网络传输
```powershell
# Windows 开启文件共享
# Mac 挂载：smb://<Windows-IP>/share
```

### 方式 3: U 盘/移动硬盘
- 格式化为 exFAT (Windows 和 Mac 都支持)
- 复制备份文件

### 方式 4: Git
```bash
# Mac 上直接克隆
git clone <你的仓库地址> ~/.openclaw/workspace
```

---

## 🍎 第三步：Mac 环境部署

### 3.1 运行自动部署脚本

```bash
# 1. 将 mac-setup.sh 传输到 Mac

# 2. 打开终端，进入脚本目录
cd ~/Downloads  # 或其他位置

# 3. 添加执行权限
chmod +x mac-setup.sh

# 4. 运行脚本
./mac-setup.sh
```

### 3.2 手动部署 (如脚本失败)

```bash
# 1. 安装 Homebrew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Apple Silicon Mac 添加 brew 到 PATH
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
eval "$(/opt/homebrew/bin/brew shellenv)"

# 2. 安装 Node.js 和 Python
brew install node@20 python@3.11

# 3. 安装 OpenClaw
npm install -g openclaw-cn

# 4. 安装 Playwright
pip3 install playwright
playwright install chromium

# 5. 创建目录
mkdir -p ~/.openclaw/workspace
mkdir -p ~/.openclaw/memory
```

### 3.3 恢复数据

```bash
# 方式 1: 解压备份
cd ~/.openclaw
tar -xzf ~/Downloads/openclaw-mac-backup.tar.gz

# 方式 2: 解压 ZIP
cd ~/.openclaw
unzip ~/Downloads/openclaw-workspace.zip -d workspace/

# 方式 3: Git 克隆
git clone <你的仓库地址> ~/.openclaw/workspace
```

---

## ⚙️ 第四步：配置和验证

### 4.1 配置 API 密钥

```bash
# 方式 1: 交互式配置
openclaw config

# 方式 2: 手动编辑
nano ~/.openclaw/config.json
```

**配置示例**：
```json
{
  "models": {
    "default": "bailian/qwen3.5-plus",
    "bailian": {
      "apiKey": "你的百炼 API Key"
    }
  },
  "channels": {
    "feishu": {
      "appId": "你的飞书 App ID",
      "appSecret": "你的飞书 App Secret"
    }
  }
}
```

### 4.2 验证部署

```bash
# 1. 检查 OpenClaw 状态
openclaw status

# 2. 测试股票脚本
cd ~/.openclaw/workspace
python3 stock_multi_source.py 300136

# 3. 启动 Gateway
openclaw gateway start

# 4. 查看状态
openclaw gateway status

# 5. 查看日志
openclaw gateway logs
```

### 4.3 测试飞书集成

在飞书中发送消息，确认能正常响应。

---

## 🔧 Mac 专属优化

### 开机启动

```bash
# 创建 LaunchAgent
mkdir -p ~/Library/LaunchAgents

# 配置文件 (替换 <OPENCLAW_PATH> 为实际路径)
cat > ~/Library/LaunchAgents/com.openclaw.gateway.plist << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.openclaw.gateway</string>
    <key>ProgramArguments</key>
    <array>
        <string>/opt/homebrew/bin/openclaw</string>
        <string>gateway</string>
        <string>start</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/Users/<你的用户名>/.openclaw/gateway.log</string>
    <key>StandardErrorPath</key>
    <string>/Users/<你的用户名>/.openclaw/gateway.error.log</string>
</dict>
</plist>
EOF

# 加载
launchctl load ~/Library/LaunchAgents/com.openclaw.gateway.plist
```

### 防止休眠

```bash
# 系统设置 → 节能 → 防止自动休眠
# 或使用命令行
sudo systemsetup -setcomputersleep Never
```

### 防火墙设置

```bash
# 系统设置 → 网络 → 防火墙
# 添加 OpenClaw 到允许列表
```

---

## 📁 路径对照表

| 项目 | Windows | macOS |
|------|---------|-------|
| **主目录** | `C:\Users\73483\.openclaw` | `~/.openclaw` |
| **工作区** | `C:\Users\73483\.openclaw\workspace` | `~/.openclaw/workspace` |
| **配置** | `C:\Users\73483\.openclaw\config.json` | `~/.openclaw/config.json` |
| **记忆** | `...\memory\` | `~/.openclaw/memory/` |
| **会话** | `...\sessions\` | `~/.openclaw/agents/main/sessions/` |
| **日志** | `...\gateway.log` | `~/.openclaw/gateway.log` |

---

## ⚠️ 常见问题

### Q1: Mac 上命令找不到
```bash
# 添加 Homebrew 到 PATH
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
source ~/.zprofile
```

### Q2: Python 脚本无法运行
```bash
# 使用 python3 而不是 python
python3 stock_multi_source.py 300136

# 安装依赖
pip3 install playwright
```

### Q3: Gateway 启动失败
```bash
# 查看日志
openclaw gateway logs

# 重启
openclaw gateway restart

# 检查配置
openclaw config get
```

### Q4: cron 任务不执行
```bash
# 检查 cron 状态
# 在飞书中查看 cron 任务列表

# 重新配置定时任务
```

### Q5: M1/M2/M3 芯片兼容性问题
```bash
# 确保使用 ARM64 版本的 Node.js
brew install node@20  # Homebrew 会自动选择正确架构

# 检查
node -e "console.log(process.arch)"  # 应输出 'arm64'
```

---

## 📞 验证清单

部署完成后，逐项检查：

- [ ] Node.js 已安装 (`node -v`)
- [ ] Python 3 已安装 (`python3 --version`)
- [ ] OpenClaw 已安装 (`openclaw --version`)
- [ ] 工作区已恢复 (`ls ~/.openclaw/workspace`)
- [ ] 配置文件已更新 (`openclaw config get`)
- [ ] Gateway 可启动 (`openclaw gateway start`)
- [ ] 飞书消息可响应
- [ ] 股票脚本可运行 (`python3 stock_multi_source.py 300136`)
- [ ] cron 任务正常执行
- [ ] 开机启动已配置 (可选)

---

## 🎯 快速参考

### Windows 备份
```powershell
cd C:\Users\73483\.openclaw\workspace
.\migrate-to-mac.ps1
```

### Mac 部署
```bash
chmod +x mac-setup.sh
./mac-setup.sh
```

### 验证
```bash
openclaw status
openclaw gateway start
python3 stock_multi_source.py 300136
```

---

**祝你迁移顺利！** 🎉

如有问题，查看日志：`openclaw gateway logs`
