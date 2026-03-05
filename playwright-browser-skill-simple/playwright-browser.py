#!/usr/bin/env python3
"""
Playwright Browser CLI Tool
Usage: python playwright-browser.py <url> [action] [options]
"""

import sys
import json
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright


def browse_url(url, action="title", output=None, timeout=30000):
    """浏览网页并执行指定操作"""
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        try:
            page.goto(url, wait_until="networkidle", timeout=timeout)
            
            if action == "title":
                result = page.title()
                print(result)
                
            elif action == "content":
                result = page.content()
                if output:
                    Path(output).write_text(result, encoding="utf-8")
                    print(f"Content saved to {output}")
                else:
                    print(result)
                    
            elif action == "text":
                result = page.text_content("body") or ""
                print(result)
                
            elif action == "screenshot":
                out_path = output or "screenshot.png"
                page.screenshot(path=out_path, full_page=True)
                print(f"Screenshot saved to {out_path}")
                
            elif action == "links":
                links = page.query_selector_all("a")
                results = []
                for link in links:
                    href = link.get_attribute("href")
                    text = link.inner_text().strip()
                    if href and href.startswith("http"):
                        results.append({"text": text, "href": href})
                
                if output:
                    Path(output).write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
                    print(f"Links saved to {output}")
                else:
                    for item in results[:50]:  # 限制输出 50 条
                        print(f"- {item['text']}: {item['href']}")
                        
            elif action == "eval":
                if not output:
                    print("Error: eval action requires JS code as output parameter")
                    sys.exit(1)
                result = page.evaluate(output)
                print(json.dumps(result, indent=2, ensure_ascii=False))
                
            elif action == "info":
                info = {
                    "title": page.title(),
                    "url": page.url,
                    "text_length": len(page.text_content("body") or ""),
                }
                print(json.dumps(info, indent=2, ensure_ascii=False))
                
            else:
                print(f"Unknown action: {action}")
                sys.exit(1)
                
        finally:
            browser.close()


def main():
    parser = argparse.ArgumentParser(description="Playwright Browser CLI Tool")
    parser.add_argument("url", help="URL to browse")
    parser.add_argument("action", nargs="?", default="title",
                       choices=["title", "content", "text", "screenshot", "links", "eval", "info"],
                       help="Action to perform")
    parser.add_argument("-o", "--output", help="Output file path")
    parser.add_argument("-t", "--timeout", type=int, default=30000, help="Timeout in ms")
    
    args = parser.parse_args()
    
    browse_url(args.url, args.action, args.output, args.timeout)


if __name__ == "__main__":
    main()
