#!/usr/bin/env python3
"""Replay every original60021 frame and raw Owner with exact2506 source binding."""
import argparse
import importlib.util
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--source-admission", type=Path, required=True)
    args, remaining = parser.parse_known_args()
    path = Path(__file__).with_name("adapter.py")
    spec = importlib.util.spec_from_file_location("layout_successor_raw_replay_adapter", path)
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    replay = adapter.replay_module(args.source_admission)
    sys.argv = [sys.argv[0], *remaining]
    replay.main()


if __name__ == "__main__":
    main()
