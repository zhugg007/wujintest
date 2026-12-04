#!/usr/bin/env python3
"""Compare dot-separated, non-negative numeric version components."""

import argparse
import re
from itertools import zip_longest


def _parse(version: str) -> list[str]:
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)*", version):
        raise ValueError("版本号必须由点分隔的非负整数构成，例如 1.2.10")
    return [part.lstrip("0") or "0" for part in version.split(".")]


def compare_versions(version1: str, version2: str) -> int:
    """Return -1, 0 or 1; missing components are zero, leading zeros ignored.

    Only ASCII numeric components are supported (not SemVer prereleases or
    PEP 440). Compare normalized digit strings to avoid integer-size limits.
    """
    for left, right in zip_longest(_parse(version1), _parse(version2), fillvalue="0"):
        left_key, right_key = (len(left), left), (len(right), right)
        if left_key != right_key:
            return 1 if left_key > right_key else -1
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="比较点分隔的数字版本号大小")
    parser.add_argument("version1", help="第一个版本号，例如 1.2.10")
    parser.add_argument("version2", help="第二个版本号，例如 1.2.3")
    args = parser.parse_args()
    try:
        result = compare_versions(args.version1, args.version2)
    except ValueError as exc:
        parser.error(str(exc))
    symbol = {-1: "<", 0: "==", 1: ">"}[result]
    print(f"{args.version1} {symbol} {args.version2}")


if __name__ == "__main__":
    main()
