#!/bin/bash
# ============================================================================
# OpenClaw Mac 部署脚本
# 用途：在全新 Mac mini 上快速部署 OpenClaw
# ============================================================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
GRAY='\033[0;90m'
NC='\033[0m' # No Color

# 路径配置
OPENCLAW_DIR="$HOME/.openclaw"
WORKSPACE_DIR="$OPENCLAW_DIR/workspace"
BACKUP_DIR="$OPENCLAW_DIR/backup"

echo -e "${GREEN}🚀 OpenClaw Mac 部署脚本${NC}"
echo -e "${GREEN}=================================${NC}"
echo ""

# ============================================================================
# 步骤 1: 检查 Homebrew
# ============================================================================
echo -e "${YELLOW}[1/7] 检查 Homebrew${NC}"
echo -e "${GRAY}-----------------------------------${NC}"

if ! command -v brew &> /dev/null; then
    echo -e "${CYAN}❌ Homebrew 未安装，开始安装...${NC}"
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    
    # Apple Silicon Mac 需要添加 brew 到 PATH
    if [[ $(uname -m) == 'arm64' ]]; then
        echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
        eval "$(/opt/homebrew/bin/brew shellenv)"
    fi
    
    echo -e "${GREEN}✅ Homebrew 安装完成${NC}"
else
    echo -e "${GREEN}✅ Homebrew 已安装：$(brew --version | head -1)${NC}"
fi

# ============================================================================
# 步骤 2: 安装 Node.js
# ============================================================================
echo ""
echo -e "${YELLOW}[2/7] 安装 Node.js${NC}"
echo -e "${GRAY}-----------------------------------${NC}"

if ! command -v node &> /dev/null; then
    echo -e "${CYAN}📦 安装 Node.js 20...${NC}"
    brew install node@20
    echo -e "${GREEN}✅ Node.js 安装完成：$(node -v)${NC}"
else
    echo -e "${GREEN}✅ Node.js 已安装：$(node -v)${NC}"
fi

if ! command -v npm &> /dev/null; then
    echo -e "${YELLOW}⚠️  npm 未找到，尝试重新链接...${NC}"
    brew link node@20 --force
fi

echo -e "${GREEN}✅ npm: $(npm -v)${NC}"

# ============================================================================
# 步骤 3: 安装 Python
# ============================================================================
echo ""
echo -e "${YELLOW}[3/7] 安装 Python${NC}"
echo -e "${GRAY}-----------------------------------${NC}"

if ! command -v python3 &> /dev/null; then
    echo -e "${CYAN}📦 安装 Python 3.11...${NC}"
    brew install python@3.11
    echo -e "${GREEN}✅ Python 安装完成：$(python3 --version)${NC}"
else
    echo -e "${GREEN}✅ Python 已安装：$(python3 --version)${NC}"
fi

# ============================================================================
# 步骤 4: 安装 OpenClaw
# ============================================================================
echo ""
echo -e "${YELLOW}[4/7] 安装 OpenClaw${NC}"
echo -e "${GRAY}-----------------------------------${NC}"

if ! command -v openclaw &> /dev/null; then
    echo -e "${CYAN}🔧 安装 OpenClaw...${NC}"
    npm install -g openclaw-cn
    echo -e "${GREEN}✅ OpenClaw 安装完成：$(openclaw --version)${NC}"
else
    echo -e "${GREEN}✅ OpenClaw 已安装：$(openclaw --version)${NC}"
    
    # 检查更新
    echo -e "${CYAN}检查更新...${NC}"
    npm update -g openclaw-cn
fi

# ============================================================================
# 步骤 5: 安装 Playwright
# ============================================================================
echo ""
echo -e "${YELLOW}[5/7] 安装 Playwright${NC}"
echo -e "${GRAY}-----------------------------------${NC}"

echo -e "${CYAN}📦 安装 Python Playwright...${NC}"
pip3 install playwright

echo -e "${CYAN}🌐 安装 Chromium 浏览器...${NC}"
playwright install chromium

echo -e "${GREEN}✅ Playwright 安装完成${NC}"

# ============================================================================
# 步骤 6: 创建目录结构
# ============================================================================
echo ""
echo -e "${YELLOW}[6/7] 创建目录结构${NC}"
echo -e "${GRAY}-----------------------------------${NC}"

mkdir -p "$WORKSPACE_DIR"
mkdir -p "$BACKUP_DIR"
mkdir -p "$OPENCLAW_DIR/agents/main/sessions"
mkdir -p "$OPENCLAW_DIR/memory"

echo -e "${GREEN}✅ 目录创建完成${NC}"
echo -e "${CYAN}📁 工作区：$WORKSPACE_DIR${NC}"
echo -e "${CYAN}📁 备份目录：$BACKUP_DIR${NC}"

# ============================================================================
# 步骤 7: 数据恢复
# ============================================================================
echo ""
echo -e "${YELLOW}[7/7] 数据恢复${NC}"
echo -e "${GRAY}-----------------------------------${NC}"

# 检查是否有备份文件
if [ -f "$BACKUP_DIR/openclaw-mac-backup.tar.gz" ]; then
    echo -e "${CYAN}📦 发现备份文件，开始恢复...${NC}"
    cd "$OPENCLAW_DIR"
    tar -xzf "$BACKUP_DIR/openclaw-mac-backup.tar.gz"
    echo -e "${GREEN}✅ 数据恢复完成${NC}"
elif [ -f "$BACKUP_DIR/openclaw-workspace.zip" ]; then
    echo -e "${CYAN}📦 发现 ZIP 备份，开始恢复...${NC}"
    cd "$BACKUP_DIR"
    unzip -o openclaw-workspace.zip -d "$WORKSPACE_DIR"
    echo -e "${GREEN}✅ 数据恢复完成${NC}"
elif [ -d "$WORKSPACE_DIR/.git" ]; then
    echo -e "${GREEN}✅ Git 仓库已存在，跳过恢复${NC}"
else
    echo -e "${YELLOW}⚠️  未发现备份文件${NC}"
    echo -e "${CYAN}请选择恢复方式:${NC}"
    echo "  1) 从 Git 克隆"
    echo "  2) 手动放置备份文件到 $BACKUP_DIR"
    echo "  3) 跳过，创建空工作区"
    echo ""
    read -p "请选择 (1-3): " restore_choice
    
    case $restore_choice in
        1)
            read -p "输入 Git 仓库地址：" repo_url
            git clone "$repo_url" "$WORKSPACE_DIR"
            echo -e "${GREEN}✅ Git 克隆完成${NC}"
            ;;
        2)
            echo -e "${CYAN}请将备份文件放入：$BACKUP_DIR${NC}"
            echo -e "${CYAN}然后重新运行此脚本${NC}"
            exit 0
            ;;
        3)
            echo -e "${YELLOW}⚠️  创建空工作区${NC}"
            ;;
    esac
fi

# ============================================================================
# 配置开机启动
# ============================================================================
echo ""
echo -e "${YELLOW}配置开机启动${NC}"
echo -e "${GRAY}-----------------------------------${NC}"

read -p "是否配置开机自动启动 OpenClaw Gateway? (y/n): " launch_choice

if [ "$launch_choice" = "y" ] || [ "$launch_choice" = "Y" ]; then
    # 确定 openclaw 路径
    OPENCLAW_PATH=$(which openclaw)
    
    # 创建 LaunchAgent
    LAUNCH_AGENT="$HOME/Library/LaunchAgents/com.openclaw.gateway.plist"
    
    cat > "$LAUNCH_AGENT" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.openclaw.gateway</string>
    <key>ProgramArguments</key>
    <array>
        <string>$OPENCLAW_PATH</string>
        <string>gateway</string>
        <string>start</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>StandardOutPath</key>
    <string>$OPENCLAW_DIR/gateway.log</string>
    <key>StandardErrorPath</key>
    <string>$OPENCLAW_DIR/gateway.error.log</string>
    <key>WorkingDirectory</key>
    <string>$WORKSPACE_DIR</string>
</dict>
</plist>
EOF
    
    # 加载 LaunchAgent
    launchctl load "$LAUNCH_AGENT"
    echo -e "${GREEN}✅ 开机启动配置完成${NC}"
    echo -e "${CYAN}📝 配置文件：$LAUNCH_AGENT${NC}"
else
    echo -e "${YELLOW}⚠️  跳过开机启动配置${NC}"
fi

# ============================================================================
# 完成
# ============================================================================
echo ""
echo -e "${GREEN}=================================${NC}"
echo -e "${GREEN}🎉 部署完成！${NC}"
echo -e "${GREEN}=================================${NC}"
echo ""
echo -e "${CYAN}下一步操作：${NC}"
echo -e "${WHITE}1. 配置 API 密钥：${YELLOW}openclaw config${NC}"
echo -e "${WHITE}2. 检查配置：${YELLOW}openclaw config get${NC}"
echo -e "${WHITE}3. 启动服务：${YELLOW}openclaw gateway start${NC}"
echo -e "${WHITE}4. 查看状态：${YELLOW}openclaw gateway status${NC}"
echo ""
echo -e "${CYAN}工作区位置：${YELLOW}$WORKSPACE_DIR${NC}"
echo -e "${CYAN}配置文件：${YELLOW}$OPENCLAW_DIR/config.json${NC}"
echo ""
echo -e "${GRAY}=================================${NC}"
echo -e "${GRAY}📖 详细文档：$WORKSPACE_DIR/MIGRATION.md${NC}"
echo -e "${GRAY}=================================${NC}"
