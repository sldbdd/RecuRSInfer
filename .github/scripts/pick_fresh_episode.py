"""Pick an episode number whose train/test seeds are absent from the experience bank."""

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--memory", type=Path, required=True)
    parser.add_argument("--start", type=int, required=True)
    args = parser.parse_args()

    bank = json.loads(args.memory.read_text(encoding="utf8"))["bank"]
    used = {record["seed"] for record in bank["records"]}
    start = args.start % 100000
    for episode in (*range(start, 100000), *range(0, start)):
        key = episode * 100
        seeds = set(range(1000040 + key, 1000040 + key + 32))
        seeds.update(range(20000000 + key, 20000000 + key + 32))
        if not seeds & used:
            print(episode)
            return
    raise SystemExit("No unused episode number available in [0, 100000)")


if __name__ == "__main__":
    main()
