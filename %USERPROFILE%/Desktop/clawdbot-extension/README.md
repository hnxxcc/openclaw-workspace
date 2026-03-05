# Clawdbot Browser Relay - Chrome 扩展安装说明

## 📦 扩展包位置

```
C:\Users\73483\.openclaw\workspace\clawdbot-extension\
```

## 🔧 安装步骤

### 步骤 1：准备图标文件

扩展需要三个 PNG 图标文件。你可以：

**方法 A：用任何图片临时替代**
1. 找任意 PNG 图片
2. 复制三份，分别重命名为：
   - `icon16.png`
   - `icon48.png`
   - `icon128.png`

**方法 B：在线生成**
1. 访问 https://www.favicongenerator.com/
2. 上传任意图片
3. 下载生成的 16x16, 48x48, 128x128 PNG
4. 放到扩展文件夹

**方法 C：用画图工具创建**
1. 打开 Windows 画图
2. 创建 128x128 像素的画布
3. 填充任意颜色
4. 保存为 `icon128.png`
5. 同样创建 16x16 和 48x48

### 步骤 2：打开 Chrome 扩展管理页面

1. 打开 Chrome 浏览器
2. 地址栏输入：`chrome://extensions/`
3. 按回车

### 步骤 3：启用开发者模式

1. 在扩展页面右上角
2. 找到 **"开发者模式"** 开关
3. 打开它（开关变蓝）

### 步骤 4：加载扩展

1. 点击左上角的 **"加载已解压的扩展程序"** 按钮
2. 选择扩展文件夹：
   ```
   C:\Users\73483\.openclaw\workspace\clawdbot-extension
   ```
3. 点击"选择文件夹"

### 步骤 5：确认安装成功

1. 扩展列表中应该出现 **"Clawdbot Browser Relay"**
2. 图标应该显示（如果图标文件正确）
3. 状态显示为"已启用"

### 步骤 6：固定到工具栏（推荐）

1. 点击 Chrome 工具栏的 **拼图图标**（扩展管理）
2. 找到 "Clawdbot Browser Relay"
3. 点击旁边的 **大头针图标**（固定）
4. 现在扩展图标会显示在工具栏

---

## 🎯 使用方法

### 附加标签页给 OpenClaw

1. 打开任意网页（如东方财富网）
2. 点击工具栏的 Clawdbot 扩展图标
3. 点击 **"附加当前标签页"** 按钮
4. 状态变为 **"已连接"**（绿色指示灯）
5. 现在 OpenClaw 可以控制这个标签页了！

### 分离标签页

1. 点击扩展图标
2. 点击 **"分离标签页"** 按钮
3. 连接断开

---

## ⚠️ 常见问题

### Q: 图标不显示？
A: 确保三个 PNG 文件存在：
- icon16.png
- icon48.png
- icon128.png

### Q: 加载扩展失败？
A: 检查 manifest.json 是否在扩展文件夹根目录

### Q: 无法附加标签页？
A: 
1. 确保扩展已启用
2. 确保当前标签页是普通网页（不是 chrome:// 开头）
3. 重新加载扩展

### Q: OpenClaw 还是无法控制？
A: 
1. 确认扩展已附加（绿色指示灯）
2. 在 OpenClaw 中使用 `browser` 工具测试
3. 检查 OpenClaw 日志

---

## 📁 扩展文件结构

```
clawdbot-extension/
├── manifest.json      # 扩展配置
├── background.js      # 后台服务
├── popup.html         # 弹出页面
├── popup.js           # 弹出页面脚本
├── icon16.png         # 16x16 图标
├── icon48.png         # 48x48 图标
├── icon128.png        # 128x128 图标
└── README.md          # 本文件
```

---

## 🔗 下一步

安装完成后：
1. 附加一个标签页（如东方财富网）
2. 告诉 OpenClaw "已连接"
3. OpenClaw 可以自动获取股票数据了！

---

**创建时间：** 2026-03-02  
**版本：** 1.0.0
