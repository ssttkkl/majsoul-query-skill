---
name: majsoul-query
description: Query Majsoul (雀魂) player statistics and generate PT trend charts via uv run. Use when user wants to check mahjong game records, player stats, or PT trends. IMPORTANT: Print ALL data provided by CLI output. When generating PT charts, use --games 100 by default if user doesn't specify games or time span.
---

# Majsoul Query

## 使用方法（沙箱环境）

使用 uv run 调用：

```bash
cd /AStrBot/data/skills/majsoul-query && uv run majsoul-query <命令> "玩家昵称"
```

## 命令示例

### 查询玩家信息
```bash
cd /AstrBot/data/skills/majsoul-query && uv run majsoul-query info "无铭金重"
```

### 查询最近对局
```bash
cd /AstrBot/data/skills/majsoul-query && uv run majsoul-query records "玩家昵称"
```

### 生成 PT 走势图
```bash
# 默认最近 100 场（用户未指定时使用）
cd /AstrBot/data/skills/majsoul-query && uv run majsoul-query pt-plot "玩家昵称" --games 100

# 自定义场数
cd /AstrBot/data/skills/majsoul-query && uv run majsoul-query pt-plot "玩家昵称" --games 200

# 时间范围
cd /AstrBot/data/skills/majsoul-query && uv run majsoul-query pt-plot "玩家昵称" --time-span "最近7天"
```

### 三麻模式
```bash
cd /AstrBot/data/skills/majsoul-query && uv run majsoul-query info "玩家昵称" --three
cd /AstrBot/data/skills/majsoul-query && uv run majsoul-query pt-plot "玩家昵称" --three --games 100
```

### PT 走势图选项
```bash
# 查询最近 200 场
cd /AstrBot/data/skills/majsoul-query && uv run majsoul-query pt-plot "玩家昵称" --games 200

# 查询最近 7 天
cd /AstrBot/data/skills/majsoul-query && uv run majsoul-query pt-plot "玩家昵称" --time-span "最近7天"

# 查询最近 3 个月
cd /AstrBot/data/skills/majsoul-query && uv run majsoul-query pt-plot "玩家昵称" --time-span "最近3个月"
```

## 输出要求

**必须打印 CLI 提供的所有数据**，包括但不限于：
- 玩家基本信息（昵称、段位、等级）
- 对局统计（总局数、胜率、平均顺位）
- 最近对局记录
- 段位变化趋势
- PT 走势图文件路径
- 其他所有 CLI 输出的数据
