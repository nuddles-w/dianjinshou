"""网红博主收入估算 CLI。

用法:
  python estimate.py --platform xiaohongshu --data '{"followers": 1000000, ...}'
  python estimate.py --platform xiaohongshu --profile '{"basicInfo": ...}'

输出: JSON（ensure_ascii=False）
退出码: 0=成功, 2=错误
"""

from __future__ import annotations

import argparse
import json
import sys

from models import estimate_income
from platforms.xiaohongshu import parse_profile_data


def main() -> None:
    parser = argparse.ArgumentParser(description="网红博主收入估算")
    parser.add_argument("--platform", default="xiaohongshu", help="平台名称")
    parser.add_argument("--data", help="博主数据 JSON（离线模式）")
    parser.add_argument("--profile", help="MCP user_profile 原始返回（在线模式）")
    parser.add_argument("--category", default="", help="品类覆盖（优先于 data 中的 category）")
    args = parser.parse_args()

    if not args.data and not args.profile:
        print(json.dumps({"error": "需要 --data 或 --profile 参数"}, ensure_ascii=False))
        sys.exit(2)

    if args.profile:
        raw = json.loads(args.profile)
        data = parse_profile_data(raw)
    else:
        data = json.loads(args.data)

    category = args.category or data.get("category", "lifestyle")

    result = estimate_income(
        platform=args.platform,
        username=data.get("username", "未知"),
        followers=data.get("followers", 0),
        likes=data.get("likes", 0),
        notes_count=data.get("notes_count", 0),
        category=category,
    )

    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
