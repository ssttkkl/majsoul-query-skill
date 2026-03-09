import os
import sys
import json
from pathlib import Path
from datetime import datetime, timezone
from io import StringIO
from typing import Optional
import asyncio
import argparse

import matplotlib
matplotlib.use('Agg')

from .api.models.api import paifuya_api
from .api.models.player_num import PlayerNum
from .api.models.room_rank import all_four_player_room_rank, all_three_player_room_rank
from .parsers.name import try_parse_name
from .parsers.room_rank import try_parse_room_rank
from .mappers.room_rank import map_room_rank
from .mappers.game_record import map_game_record
from .utils.my_executor import run_in_my_executor
from .utils.rank import ranked


class MajsoulCLI:
    def __init__(self):
        self.config_dir = Path.home() / '.majsoul-query'
        self.config_dir.mkdir(exist_ok=True)
    
    async def query_records(self, nickname: str, three: bool = False, room_rank: Optional[set] = None, plot: bool = False):
        """Query recent game records."""
        player_num = PlayerNum.three if three else PlayerNum.four
        api = paifuya_api[player_num]
        
        if room_rank is None:
            room_rank = all_three_player_room_rank if three else all_four_player_room_rank
        
        start_time = datetime.fromisoformat("2010-01-01T00:00:00").replace(tzinfo=timezone.utc)
        end_time = datetime.now(timezone.utc)
        
        players = await api.search_player(nickname)
        
        if not players:
            print("没有查询到该角色在金之间以上的对局数据呢~")
            return
        
        player = players[0]
        
        msg = f"昵称：{player.nickname}"
        if len(players) > 1:
            msg = "查询到多条角色昵称呢~，若输出不是您想查找的昵称，请补全查询昵称。\n" + msg
        
        records = await api.player_records(
            player.id, start_time, end_time, room_rank,
            limit=10, descending=True
        )
        
        room_rank_text = map_room_rank(room_rank)
        if not records:
            msg += f"\n\n没有查询到{room_rank_text}的对局数据呢~"
        
        print(msg)

        if records:
            # Generate plot if requested
            if plot:
                from .plot import draw_records_plot
                import io

                bio = io.BytesIO()
                draw_records_plot(bio, records, player.id)
                bio.seek(0)

                # Save plot
                plot_path = self.config_dir / f'records_{player.id}.png'
                with open(plot_path, 'wb') as f:
                    f.write(bio.getvalue())
                print(f"\n📊 走势图已保存: {plot_path}")

            # Print records
            for i, r in enumerate(records):
                sio = StringIO()
                map_game_record(sio, r, player.id)
                print(f"\n{sio.getvalue().strip()}")
            
            # More info link
            if three:
                url = f"https://ikeda.sapk.ch/player/{player.id}/"
            else:
                url = f"https://amae-koromo.sapk.ch/player/{player.id}/"
            url += ".".join(map(lambda x: str(x.value), room_rank))
            print(f"\n更多信息：{url}")
    
    async def query_info(self, nickname: str, three: bool = False, room_rank: Optional[set] = None,
                        start_time: Optional[datetime] = None, end_time: Optional[datetime] = None, limit: Optional[int] = None):
        """Query player info and stats."""
        player_num = PlayerNum.three if three else PlayerNum.four
        api = paifuya_api[player_num]

        if room_rank is None:
            room_rank = all_three_player_room_rank if three else all_four_player_room_rank

        if start_time is None:
            start_time = datetime.fromisoformat("2010-01-01T00:00:00").replace(tzinfo=timezone.utc)
        if end_time is None:
            end_time = datetime.now(timezone.utc)

        players = await api.search_player(nickname)

        if not players:
            print("没有查询到该角色呢~")
            return

        player = players[0]

        print(f"昵称：{player.nickname}")

        try:
            if limit is not None:
                records = await api.player_records(player.id, start_time, end_time, room_rank, limit=limit, descending=True)
                if records:
                    start_time = records[-1].start_time

            stats = await api.player_stats(player.id, start_time, end_time, room_rank)
            extended_stats = await api.player_extended_stats(player.id, start_time, end_time, room_rank)

            from .mappers.player_stats import map_player_stats
            from .mappers.player_extended_stats import map_player_extended_stats
            from .mappers.room_rank import map_room_rank

            room_rank_text = map_room_rank(room_rank)
            print(f"\n【{room_rank_text} 数据】")
            map_player_stats(sys.stdout, stats, room_rank_text, player_num)
            print()
            map_player_extended_stats(sys.stdout, extended_stats, room_rank_text)
        except Exception as e:
            print(f"获取统计数据失败: {e}")
    
    async def query_pt_plot(self, nickname: str, three: bool = False, games: int = 100,
                           start_time: Optional[datetime] = None, end_time: Optional[datetime] = None):
        """Query PT plot."""
        player_num = PlayerNum.three if three else PlayerNum.four
        api = paifuya_api[player_num]

        if start_time is None:
            start_time = datetime.fromisoformat("2010-01-01T00:00:00").replace(tzinfo=timezone.utc)
        if end_time is None:
            end_time = datetime.now(timezone.utc)

        players = await api.search_player(nickname)

        if not players:
            print("没有查询到该角色呢~")
            return

        player = players[0]

        from .plot import draw_pt_plot_advanced
        from .api.models.player_info import PlayerLevel
        import io

        records = []
        room_rank = all_three_player_room_rank if three else all_four_player_room_rank
        async for record in api.player_records_stream(
            player.id, start_time, end_time, room_rank,
            batch=min(games + 1, 200), descending=True
        ):
            records.append(record)
            if len(records) > games:
                break

        if not records:
            print("没有找到对局记录")
            return

        predecessor_record = None
        if len(records) > games:
            predecessor_record = records[games]
            records = records[:games]

        records.reverse()

        if predecessor_record:
            try:
                stats = await api.player_stats(player.id, predecessor_record.start_time, predecessor_record.end_time, room_rank)
                initial_level = stats.level
            except:
                player_in_record = next(p for p in records[0].players if p.id == player.id)
                initial_level = PlayerLevel(id=player_in_record.rank, score=player_in_record.rank.max_pt // 2, delta=0)
        else:
            player_in_record = next(p for p in records[0].players if p.id == player.id)
            initial_level = PlayerLevel(id=player_in_record.rank, score=player_in_record.rank.max_pt // 2, delta=0)

        bio = io.BytesIO()
        draw_pt_plot_advanced(bio, player_num, player, initial_level, records)
        bio.seek(0)

        plot_path = self.config_dir / f'pt_plot_{player.id}.png'
        with open(plot_path, 'wb') as f:
            f.write(bio.getvalue())

        print(f"📊 PT走势图已保存: {plot_path}")


def main():
    parser = argparse.ArgumentParser(description='雀魂查询 CLI')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    # records command
    records_parser = subparsers.add_parser('records', help='查询最近对局')
    records_parser.add_argument('nickname', help='雀魂账号昵称')
    records_parser.add_argument('--three', action='store_true', help='查询三麻对局')
    records_parser.add_argument('--room-rank', help='房间类型（如: 金, 玉, 王座）')
    records_parser.add_argument('--plot', action='store_true', help='生成走势图')

    # info command
    info_parser = subparsers.add_parser('info', help='查询账号信息')
    info_parser.add_argument('nickname', help='雀魂账号昵称')
    info_parser.add_argument('--three', action='store_true', help='查询三麻信息')
    info_parser.add_argument('--room-rank', help='房间类型')
    info_parser.add_argument('--time-span', help='时间范围（如: 最近7天, 最近2周, 最近3个月, 最近1年）')
    info_parser.add_argument('--limit', type=int, help='最近N场')

    # pt-plot command
    pt_parser = subparsers.add_parser('pt-plot', help='生成PT走势图')
    pt_parser.add_argument('nickname', help='雀魂账号昵称')
    pt_parser.add_argument('--three', action='store_true', help='三麻模式')
    pt_parser.add_argument('--games', type=int, default=100, help='查询最近N场对局（默认100）')
    pt_parser.add_argument('--time-span', help='时间范围（如: 最近7天, 最近2周, 最近3个月, 最近1年）')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    cli = MajsoulCLI()

    # Parse room rank if provided
    room_rank = None
    if hasattr(args, 'room_rank') and args.room_rank:
        from .parsers.room_rank import try_parse_room_rank
        parsed = try_parse_room_rank(args.room_rank)
        if parsed:
            room_rank = parsed[1] if args.three else parsed[0]

    # Parse time span if provided
    start_time = end_time = None
    if hasattr(args, 'time_span') and args.time_span:
        from .parsers.time_span import try_parse_time_span
        time_span = try_parse_time_span(args.time_span)
        if time_span:
            start_time, end_time = time_span

    # Run async command
    if args.command == 'records':
        asyncio.run(cli.query_records(args.nickname, args.three, room_rank, args.plot))
    elif args.command == 'info':
        limit = args.limit if hasattr(args, 'limit') else None
        asyncio.run(cli.query_info(args.nickname, args.three, room_rank, start_time, end_time, limit))
    elif args.command == 'pt-plot':
        asyncio.run(cli.query_pt_plot(args.nickname, args.three, args.games, start_time, end_time))


if __name__ == '__main__':
    main()
