#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
记忆审查流程 - 自动化记忆管理系统
功能：
1. 扫描每日记忆文件
2. 提取重要信息
3. 更新长期记忆 (MEMORY.md)
4. 清理过时信息
5. 生成审查报告
"""

import os
import sys
import io
import json
from datetime import datetime, timedelta
from pathlib import Path

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


class MemoryReviewer:
    """记忆审查器"""
    
    def __init__(self, workspace_path):
        self.workspace = Path(workspace_path)
        self.memory_dir = self.workspace / 'memory'
        self.long_term_memory = self.workspace / 'MEMORY.md'
        self.state_file = self.memory_dir / 'heartbeat-state.json'
        
        # 审查配置
        self.config = {
            'review_daily_files': True,  # 审查每日文件
            'review_period_days': 7,  # 审查最近 7 天
            'auto_update_long_term': True,  # 自动更新长期记忆
            'cleanup_old_files': False,  # 清理旧文件（手动确认）
            'extract_keywords': True,  # 提取关键词
            'min_importance_score': 3,  # 最小重要性分数 (1-5)
        }
    
    def load_state(self):
        """加载审查状态"""
        if self.state_file.exists():
            with open(self.state_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            'last_review': None,
            'last_cleanup': None,
            'review_count': 0,
            'items_reviewed': 0,
            'items_archived': 0
        }
    
    def save_state(self, state):
        """保存审查状态"""
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    
    def scan_daily_files(self):
        """扫描每日记忆文件"""
        print("\n📂 扫描每日记忆文件...")
        
        files = []
        today = datetime.now()
        
        # 获取指定天数内的文件
        for i in range(self.config['review_period_days']):
            date = today - timedelta(days=i)
            date_str = date.strftime('%Y-%m-%d')
            file_path = self.memory_dir / f'{date_str}.md'
            
            if file_path.exists():
                stat = file_path.stat()
                files.append({
                    'name': file_path.name,
                    'path': str(file_path),
                    'size': stat.st_size,
                    'modified': datetime.fromtimestamp(stat.st_mtime),
                    'lines': len(file_path.read_text(encoding='utf-8').splitlines())
                })
        
        print(f"✅ 找到 {len(files)} 个文件")
        return files
    
    def extract_important_info(self, file_data):
        """从文件中提取重要信息"""
        file_path = Path(file_data['path'])
        print(f"\n📄 分析 {file_path.name}...")
        
        content = Path(file_path).read_text(encoding='utf-8')
        lines = content.splitlines()
        
        extracted = {
            'events': [],
            'decisions': [],
            'todos': [],
            'stock_tracking': [],
            'important_notes': []
        }
        
        current_section = None
        
        for line in lines:
            line = line.strip()
            
            # 识别章节
            if '## 事件' in line:
                current_section = 'events'
            elif '## 决策' in line:
                current_section = 'decisions'
            elif '## 待办' in line:
                current_section = 'todos'
            elif '📈 股票跟踪' in line:
                current_section = 'stock_tracking'
            elif line.startswith('##'):
                current_section = 'important_notes'
            
            # 提取内容（跳过空行和标题）
            if line and not line.startswith('#') and current_section:
                if line.startswith('- [ ]') or line.startswith('- [x]'):
                    extracted['todos'].append(line)
                elif current_section in ['events', 'decisions', 'stock_tracking']:
                    extracted[current_section].append(line)
        
        # 计算重要性分数
        importance_score = self._calculate_importance(extracted)
        extracted['importance_score'] = importance_score
        
        return extracted
    
    def _calculate_importance(self, extracted):
        """计算重要性分数 (1-5)"""
        score = 0
        
        # 有决策 +1
        if extracted['decisions']:
            score += 1
        
        # 有股票跟踪 +1
        if extracted['stock_tracking']:
            score += 1
        
        # 有待办事项 +1
        if extracted['todos']:
            score += 1
        
        # 事件数量多 +1
        if len(extracted['events']) >= 3:
            score += 1
        
        # 有重要笔记 +1
        if extracted['important_notes']:
            score += 1
        
        return min(score, 5)
    
    def update_long_term_memory(self, extracted_items):
        """更新长期记忆"""
        print("\n📝 更新长期记忆...")
        
        # 读取现有长期记忆
        if self.long_term_memory.exists():
            current_content = self.long_term_memory.read_text(encoding='utf-8')
        else:
            current_content = "# MEMORY.md - 长期记忆\n\n*最后更新：{today}*\n\n".format(
                today=datetime.now().strftime('%Y-%m-%d')
            )
        
        # 准备更新内容
        updates = []
        
        # 添加重要决策
        for item in extracted_items.get('decisions', []):
            if item not in current_content:
                updates.append(f"- {datetime.now().strftime('%Y-%m-%d')}：{item}")
        
        # 添加重要事件
        for item in extracted_items.get('events', []):
            if item not in current_content and len(item) > 20:
                updates.append(f"- {item}")
        
        if updates:
            print(f"✅ 发现 {len(updates)} 条新内容")
            
            # 插入到现有内容中
            lines = current_content.splitlines()
            insert_index = 0
            
            # 找到"重要决策"部分
            for i, line in enumerate(lines):
                if '## 重要决策' in line:
                    insert_index = i + 2
                    break
            
            if insert_index == 0:
                # 如果没有找到，添加到开头
                lines.insert(3, '\n## 重要决策\n')
                insert_index = 4
            
            # 插入新内容
            for update in reversed(updates):
                lines.insert(insert_index, update)
            
            # 写回文件
            new_content = '\n'.join(lines)
            self.long_term_memory.write_text(new_content, encoding='utf-8')
            
            print("✅ 长期记忆已更新")
        else:
            print("ℹ️ 无需更新")
    
    def generate_review_report(self, files_data, extracted_items):
        """生成审查报告"""
        print("\n" + "=" * 70)
        print("📊 记忆审查报告")
        print("=" * 70)
        
        print(f"\n审查时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"审查范围：最近 {self.config['review_period_days']} 天")
        print(f"文件数量：{len(files_data)}")
        
        total_lines = sum(f['lines'] for f in files_data)
        total_size = sum(f['size'] for f in files_data)
        print(f"总行数：{total_lines}")
        print(f"总大小：{total_size / 1024:.2f} KB")
        
        print("\n📁 文件详情:")
        for f in files_data:
            print(f"  - {f['name']}: {f['lines']} 行，{f['size']/1024:.1f} KB")
        
        print("\n📋 提取内容:")
        print(f"  - 事件：{len(extracted_items.get('events', []))} 条")
        print(f"  - 决策：{len(extracted_items.get('decisions', []))} 条")
        print(f"  - 待办：{len(extracted_items.get('todos', []))} 条")
        print(f"  - 股票跟踪：{len(extracted_items.get('stock_tracking', []))} 条")
        
        print("\n⭐ 重要性评分:")
        score = extracted_items.get('importance_score', 0)
        stars = '⭐' * score + '☆' * (5 - score)
        print(f"  {stars} ({score}/5)")
        
        print("\n✅ 审查完成")
        print("=" * 70)
    
    def run_review(self):
        """执行完整审查流程"""
        print("\n🔍 开始记忆审查流程...")
        print("=" * 70)
        
        # 加载状态
        state = self.load_state()
        state['last_review'] = datetime.now().isoformat()
        state['review_count'] += 1
        
        # 1. 扫描文件
        files = self.scan_daily_files()
        
        if not files:
            print("⚠️ 没有找到记忆文件")
            return
        
        # 2. 提取重要信息
        all_extracted = {
            'events': [],
            'decisions': [],
            'todos': [],
            'stock_tracking': [],
            'important_notes': []
        }
        
        for file in files:
            extracted = self.extract_important_info(file)
            for key in all_extracted:
                all_extracted[key].extend(extracted.get(key, []))
        
        # 3. 更新长期记忆
        if self.config['auto_update_long_term']:
            self.update_long_term_memory(all_extracted)
        
        # 4. 生成报告
        self.generate_review_report(files, all_extracted)
        
        # 5. 更新状态
        state['items_reviewed'] += len(all_extracted['events']) + len(all_extracted['decisions'])
        self.save_state(state)
        
        print(f"\n💾 状态已保存：{self.state_file}")
        print(f"📊 累计审查：{state['review_count']} 次")
        print(f"📝 累计处理：{state['items_reviewed']} 条内容")


def main():
    """主函数"""
    workspace = os.environ.get('OPENCLAW_WORKSPACE', 
                               r'C:\Users\73483\.openclaw\workspace')
    
    print("=" * 70)
    print("🧠 记忆审查系统 v1.0")
    print("=" * 70)
    print(f"工作空间：{workspace}")
    
    reviewer = MemoryReviewer(workspace)
    reviewer.run_review()


if __name__ == '__main__':
    main()
