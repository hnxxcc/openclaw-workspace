# Playwright Browser Skill

使用 Playwright 进行浏览器自动化操作。

## 安装

```bash
npm install playwright
npx playwright install chromium
```

## 使用方法

### 基础示例

```python
from playwright.sync_api import sync_playwright

def browse_url(url):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        content = page.content()
        title = page.title()
        browser.close()
        return {"title": title, "content": content}
```

### 截图

```python
def screenshot_url(url, output_path="screenshot.png"):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        page.screenshot(path=output_path)
        browser.close()
        return output_path
```

### 执行 JavaScript

```python
def eval_js(url, js_code):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        result = page.evaluate(js_code)
        browser.close()
        return result
```

## CLI 工具

创建 `playwright-browser.py` 脚本：

```python
#!/usr/bin/env python3
import sys
import json
from playwright.sync_api import sync_playwright

def main():
    if len(sys.argv) < 2:
        print("Usage: playwright-browser.py <url> [action]")
        print("Actions: content, screenshot, title, links")
        sys.exit(1)
    
    url = sys.argv[1]
    action = sys.argv[2] if len(sys.argv) > 2 else "title"
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, wait_until="networkidle")
        
        if action == "title":
            print(page.title())
        elif action == "content":
            print(page.content())
        elif action == "text":
            print(page.content_text())
        elif action == "screenshot":
            output = sys.argv[3] if len(sys.argv) > 3 else "screenshot.png"
            page.screenshot(path=output)
            print(f"Screenshot saved to {output}")
        elif action == "links":
            links = page.query_selector_all("a")
            for link in links[:20]:
                href = link.get_attribute("href")
                text = link.inner_text()
                if href and href.startswith("http"):
                    print(f"- {text}: {href}")
        elif action == "eval":
            js_code = sys.argv[3] if len(sys.argv) > 3 else "document.title"
            result = page.evaluate(js_code)
            print(json.dumps(result, indent=2))
        else:
            print(f"Unknown action: {action}")
        
        browser.close()

if __name__ == "__main__":
    main()
```

## 可用操作

| 操作 | 说明 |
|------|------|
| `title` | 获取页面标题 |
| `content` | 获取 HTML 内容 |
| `text` | 获取纯文本 |
| `screenshot` | 截图 |
| `links` | 提取链接 |
| `eval` | 执行 JavaScript |

## 示例

```bash
# 获取标题
python playwright-browser.py https://example.com title

# 获取内容
python playwright-browser.py https://example.com content

# 截图
python playwright-browser.py https://example.com screenshot output.png

# 提取链接
python playwright-browser.py https://example.com links

# 执行 JS
python playwright-browser.py https://example.com eval "document.body.innerText.length"
```

## 注意事项

1. 首次运行会自动下载 Chromium（约 170MB）
2. 默认使用 headless 模式（无界面）
3. 支持等待网络空闲（`wait_until="networkidle"`）
4. 可以处理 JavaScript 动态渲染的页面
