from typing import Optional


def try_parse_name(raw: str) -> Optional[str]:
    if raw.startswith("id:") or raw.startswith("ID:"):
        return raw[len("id:"):]
    return None
