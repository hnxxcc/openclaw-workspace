# HEARTBEAT.md

# 定期检查任务（心跳时执行）

## 每日检查（轮换）
- [ ] 检查邮箱是否有紧急未读
- [ ] 查看日历未来 24-48 小时事件
- [ ] 检查天气（如需外出）
- [ ] 创建/更新当日记忆文件 (memory/YYYY-MM-DD.md)

## 每周检查（心跳触发）
- [ ] **执行记忆审查流程** (`python memory_review.py`)
- [ ] 审查 memory/文件夹，更新 MEMORY.md
- [ ] 清理过时信息
- [ ] 检查待办事项进度
- [ ] 生成周度总结

## 每月检查（月末）
- [ ] 归档旧文件 (>30 天)
- [ ] 深度审查长期记忆
- [ ] 更新目标和计划
- [ ] 生成月度报告

## 记录检查状态
在 `memory/heartbeat-state.json` 中追踪上次检查时间

## 自动化命令
```bash
# 执行记忆审查
python memory_review.py

# 查看审查状态
cat memory/heartbeat-state.json
```

## 参考文档
- [`记忆审查流程.md`](./记忆审查流程.md) - 完整流程说明
- [`memory_review.py`](./memory_review.py) - 审查脚本
