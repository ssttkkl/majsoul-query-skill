---
name: majsoul-query
description: Query Majsoul (雀魂) player statistics, game records, and PT trends via CLI. Use when: (1) User wants to check mahjong game records, (2) Query player stats and rankings, (3) Generate PT trend charts.
---

# Majsoul Query CLI

Query 雀魂(Majsoul) player data from the command line using the `majsoul-query` command.

## Setup

### Option 1: Using uv (Recommended)

```bash
uv sync
```

### Option 2: Traditional venv + pip

If `uv` is not installed, use traditional Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

## Commands

### Using uv

All commands should be run with `uv run` prefix:

### Using traditional venv

If using venv, activate it first and run commands directly:

```bash
source .venv/bin/activate
majsoul-query <command>
```

Below examples use `uv run` prefix. If using venv, replace `uv run majsoul-query` with `majsoul-query`.

### Query Player Info

```bash
# Get player stats
uv run majsoul-query info <nickname>

# 3-player mode
uv run majsoul-query info <nickname> --three

# Filter by time range
uv run majsoul-query info <nickname> --time-span 最近7天
uv run majsoul-query info <nickname> --time-span 最近2周
uv run majsoul-query info <nickname> --time-span 最近3个月

# Filter by recent games
uv run majsoul-query info <nickname> --limit 50
```

### Query Records

```bash
# Query recent games (4-player)
uv run majsoul-query records <nickname>

# Query 3-player games
uv run majsoul-query records <nickname> --three

# Filter by room rank
uv run majsoul-query records <nickname> --room-rank 玉
```

### Query Player Info

```bash
# Get player stats
uv run majsoul-query info <nickname>

# 3-player mode
uv run majsoul-query info <nickname> --three
```

### PT Plot

```bash
# Generate PT trend chart
uv run majsoul-query pt-plot <nickname>

# Specify number of games
uv run majsoul-query pt-plot <nickname> --games 50

# Filter by time range
uv run majsoul-query pt-plot <nickname> --time-span 最近30天
```

## Room Rank Options

- `金` / `金之间` - Golden Room
- `玉` / `玉之间` - Jade Room  
- `王座` / `王座之间` - Throne Room
- `东` / `东场` - East wind
- `南` / `南场` - South wind

Combinations like `金东`, `玉南`, `王座东` are also supported.

## Output

- Text results are printed to stdout
- Charts are saved as PNG files in `~/.majsoul-query-cli/`
