# Majsoul Query CLI

雀魂查询命令行工具，从 nonebot-plugin-majsoul 转换而来。

## 安装

```bash
cd majsoul-query-cli
uv sync
```

## 使用

```bash
# 查询账号信息
uv run majsoul-query info <账号名>
uv run majsoul-query info <账号名> --three  # 三麻
uv run majsoul-query info <账号名> --time-span 最近7天
uv run majsoul-query info <账号名> --limit 50  # 最近50场

# 查询最近对局
uv run majsoul-query records <账号名>
uv run majsoul-query records <账号名> --three  # 三麻

# 生成PT走势图
uv run majsoul-query pt-plot <账号名>
uv run majsoul-query pt-plot <账号名> --three --games 50
uv run majsoul-query pt-plot <账号名> --time-span 最近30天
```

## 数据来源

数据来自牌谱屋 API (amae-koromo.com)
