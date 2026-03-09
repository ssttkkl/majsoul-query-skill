from enum import Enum
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime


class PlayerNum(int, Enum):
    four = 1
    three = 2


class RoomRank(int, Enum):
    four_player_golden_east = 8
    four_player_golden_south = 9
    four_player_jade_east = 11
    four_player_jade_south = 12
    four_player_throne_east = 15
    four_player_throne_south = 16
    three_player_golden_east = 21
    three_player_golden_south = 22
    three_player_jade_east = 23
    three_player_jade_south = 24
    three_player_throne_east = 25
    three_player_throne_south = 26


all_four_player_room_rank = frozenset([
    RoomRank.four_player_golden_east, RoomRank.four_player_golden_south,
    RoomRank.four_player_jade_east, RoomRank.four_player_jade_south,
    RoomRank.four_player_throne_east, RoomRank.four_player_throne_south,
])

all_three_player_room_rank = frozenset([
    RoomRank.three_player_golden_east, RoomRank.three_player_golden_south,
    RoomRank.three_player_jade_east, RoomRank.three_player_jade_south,
    RoomRank.three_player_throne_east, RoomRank.three_player_throne_south,
])


class PlayerRank(BaseModel):
    id: int
    max_pt: int


class PlayerLevel(BaseModel):
    id: PlayerRank
    score: int
    delta: int


class PlayerInfo(BaseModel):
    id: int
    nickname: str
    level: PlayerLevel


class PlayerStats(BaseModel):
    count: int
    level: PlayerLevel
    avg_rank: float
    rank_rates: List[float]


class PlayerExtendedStats(BaseModel):
    和牌率: Optional[float] = None
    放铳率: Optional[float] = None
    立直率: Optional[float] = None
    副露率: Optional[float] = None
    平均打点: Optional[int] = None
    平均铳点: Optional[int] = None


class GamePlayer(BaseModel):
    id: int
    nickname: str
    pt: int
    score: int
    rank: PlayerRank


class GameRecord(BaseModel):
    uuid: str
    start_time: datetime
    end_time: datetime
    room_rank: RoomRank
    players: List[GamePlayer]
