#!/usr/bin/env python3
"""Replay complete60021 frames and raw Owners through unchanged numerical predicates."""
import importlib.util
from pathlib import Path


def main():
    path = Path(__file__).with_name("adapter.py")
    spec = importlib.util.spec_from_file_location("layout60021_raw_replay_adapter", path)
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    adapter.replay_module().main()


if __name__ == "__main__":
    main()
