import re
from typing import Optional


def try_parse_limit_of_games(raw: str) -> Optional[int]:
    result = re.match(r"^最近(.*)场$$", raw)
    if result is not None:
        num = result.group(1)
        try:
            num = int(num)
        except ValueError:
            return None

        if num <= 0:
            return None

        return num

    return None
