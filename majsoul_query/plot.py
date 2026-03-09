import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from io import BytesIO
from typing import Sequence
import sys
from .api.models.game_record import GameRecord
from .api.models.player_info import PlayerInfo, PlayerLevel
from .api.models.player_num import PlayerNum
from .api.models.player_rank import PlayerMajorRank
from .api.models.room_rank import RoomRank
from .mappers.player_num import map_player_num
from .mappers.player_rank import map_player_rank
from .utils.rank import ranked

# 配置中文字体
if sys.platform == 'darwin':  # macOS
    plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'Heiti TC', 'PingFang SC']
elif sys.platform == 'win32':  # Windows
    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
else:  # Linux
    plt.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei', 'Noto Sans CJK SC']
plt.rcParams['axes.unicode_minus'] = False


def draw_records_plot(bio: BytesIO, records: Sequence[GameRecord], player_id: int):
    fig: Figure = plt.figure(facecolor='w', figsize=(12, 2))
    ax: Axes = fig.add_subplot(1, 1, 1)

    rank = []
    for r in records:
        for i, p in ranked(r.players, key=lambda x: x.pt, reverse=True):
            if p.id != player_id:
                continue
            rank.append(i)
    rank.reverse()
    ax.plot(range(1, len(records) + 1), rank, marker='o')

    ax.set_yticks([1, 2, 3, 4], labels=[1, 2, 3, 4])
    ax.set_xlim(0.5, len(records) + 0.5)
    ax.set_ylim(0.75, 4.25)
    ax.invert_yaxis()
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_visible(False)
    ax.spines['left'].set_visible(False)
    ax.grid(axis='y')
    ax.get_xaxis().set_visible(False)
    fig.savefig(bio, format='png')


def draw_pt_plot(bio: BytesIO, records: Sequence[GameRecord], player_id: int):
    fig: Figure = plt.figure(facecolor='w', figsize=(12, 6))
    ax: Axes = fig.add_subplot(1, 1, 1)

    pts = []
    for r in records:
        for p in r.players:
            if p.id == player_id:
                pts.append(p.pt)
                break

    cumulative_pt = []
    total = 0
    for pt in pts:
        total += pt
        cumulative_pt.append(total)

    ax.plot(range(1, len(cumulative_pt) + 1), cumulative_pt, marker='o')
    ax.set_xlabel('对局数')
    ax.set_ylabel('累计PT')
    ax.grid(True)
    fig.savefig(bio, format='png')


_color = {
    RoomRank.four_player_throne_south: 'r', RoomRank.four_player_throne_east: 'r',
    RoomRank.four_player_jade_south: 'g', RoomRank.four_player_jade_east: 'g',
    RoomRank.four_player_golden_south: 'y', RoomRank.four_player_golden_east: 'y',
    RoomRank.three_player_throne_south: 'r', RoomRank.three_player_throne_east: 'r',
    RoomRank.three_player_jade_south: 'g', RoomRank.three_player_jade_east: 'g',
    RoomRank.three_player_golden_south: 'y', RoomRank.three_player_golden_east: 'y'
}


def draw_pt_plot_advanced(bio: BytesIO, player_num: PlayerNum, player: PlayerInfo, initial_level: PlayerLevel, records: Sequence[GameRecord]):
    fig: Figure = plt.figure(facecolor='w', figsize=(16, 10))
    ax: Axes = fig.add_subplot(1, 1, 1)

    pre_rank = max_rank = initial_level.id
    pre_pt = pt = initial_level.score + initial_level.delta
    base = pre_rank.max_pt // 2

    ax.text(3, 100, '\n'.join(map_player_rank(pre_rank)), fontsize=15)
    is_celestial = False

    for i, r in enumerate(records):
        for p in r.players:
            if p.id != player.id:
                continue

            rank = p.rank
            if max_rank is None or rank > max_rank:
                max_rank = rank

            if pre_rank != rank:
                ax.text(i + 3, 100, '\n'.join(map_player_rank(rank)), fontsize=15)
                ax.vlines(i, 0, max(rank.max_pt, pre_rank.max_pt if pre_rank else 0), color='k')
                base = rank.max_pt // 2
                pt = pre_pt = base

            if rank.major_rank == PlayerMajorRank.celestial:
                pt += p.pt * 5
                is_celestial = True
            else:
                pt += p.pt

            ax.plot([i, i + 1], [pre_pt, pt], color='k', lw=1.5)
            ax.fill_between([i, i + 1], [pre_pt, pt], color=_color.get(r.room_rank, 'gray'), alpha=0.05)
            ax.plot([i, i + 1], [base, base], color='k', lw=1.5)
            ax.plot([i, i + 1], [base * 2, base * 2], color='k', lw=1.5)

            pre_rank, pre_pt = rank, pt

    ax.set_title(f'雀魂段位战PT推移图[{map_player_num(player_num)}]  @{player.nickname}（{records[0].start_time.strftime("%Y/%m/%d")}~{records[-1].start_time.strftime("%Y/%m/%d")}）', fontsize=12, pad=5)
    ax.set_xlabel('对局数', fontsize=20)
    ax.set_ylabel('PT', fontsize=20)

    if not is_celestial:
        ax.set_yticks([i * 1000 for i in range(11)], labels=[i * 1000 for i in range(11)])
    else:
        ax.set_yticks([i * 1000 for i in range(11)], labels=[f'{i * 1000} 魂珠{float(i * 2)}' for i in range(11)])

    ax.set_xlim(0, len(records))
    ax.set_ylim(0, max_rank.max_pt + 100)

    fig.savefig(bio, format='png')
