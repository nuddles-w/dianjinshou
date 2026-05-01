"""小红书博主数据提取。

在线模式下通过 MCP 工具获取数据，此模块负责将 MCP 返回的原始数据
转换为 estimate.py 需要的标准格式。

离线模式下不使用此模块，数据直接通过 --data 参数传入。
"""

from __future__ import annotations


def parse_profile_data(raw: dict) -> dict:
    """将小红书 user_profile MCP 工具返回的数据转换为标准格式。

    Args:
        raw: MCP user_profile 返回的原始 JSON。

    Returns:
        标准化的博主数据字典。
    """
    basic = raw.get("basicInfo", {})
    interaction = raw.get("interaction", {})

    followers = _parse_count(basic.get("fans", "0"))
    likes = _parse_count(interaction.get("liked", "0"))
    collected = _parse_count(interaction.get("collected", "0"))

    notes = raw.get("notes", [])
    notes_count = len(notes) if isinstance(notes, list) else 0

    return {
        "username": basic.get("nickname", "未知"),
        "followers": followers,
        "likes": likes + collected,
        "notes_count": notes_count,
    }


def _parse_count(value: str | int) -> int:
    """解析小红书的数量字符串，如 '1.2万' -> 12000。"""
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)

    s = str(value).strip()
    if not s:
        return 0

    multiplier = 1
    if s.endswith("万"):
        multiplier = 10_000
        s = s[:-1]
    elif s.endswith("亿"):
        multiplier = 100_000_000
        s = s[:-1]

    try:
        return int(float(s) * multiplier)
    except ValueError:
        return 0
