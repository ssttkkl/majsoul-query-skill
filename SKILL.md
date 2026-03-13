---
name: majsoul-query
description: Query Majsoul (雀魂) player statistics via uv run. Use when user wants to check mahjong game records or player stats. IMPORTANT: Print ALL data provided by CLI output.
---

# Majsoul Query

## 使用方法（沙箱环境）

使用 uv run 调用（推荐）：

```bash
cd /AstrBot/data/skills/majsoul-query && uv run majsoul-query info "玩家昵称"
```

## 命令示例

查询玩家信息：
```bash
cd /AstrBot/data/skills/majsoul-query && uv run majsoul-query info "无铭金重"
```

查询最近对局：
```bash
cd /AstrBot/data/skills/majsoul-query && uv run majsoul-query records "玩家昵称"
```

查询三麻数据：
```bash
cd /AstrBot/data/skills/majsoul-query && uv run majsoul-query info "玩家昵称" --three
```

## 输出要求

**必须打印 CLI 提供的所有数据**，包括但不限于：
- 玩家基本信息（昵称、段位、等级）
- 对局统计（总局数、胜率、平均顺位）
- 最近对局记录
- 段位变化趋势
- 其他所有 CLI 输出的数据
