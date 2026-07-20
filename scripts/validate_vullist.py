from __future__ import annotations

import argparse

from fstec import load_vullist


def main() -> int:
    parser = argparse.ArgumentParser(description="Проверка vullist.xlsx БДУ ФСТЭК")
    parser.add_argument("path")
    args = parser.parse_args()

    frame = load_vullist(args.path)
    print(f"Записей: {len(frame):,}")
    print(frame.head(5).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
