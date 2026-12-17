#!/usr/bin/env python3
"""Freeze a new source lock from the exact parent and the already fixed new HIA bytes."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    args = parser.parse_args()
    path = HERE / "source-lock.json"
    if path.exists():
        raise ValueError("source lock generation is create-only")
    spec = importlib.util.spec_from_file_location("inplace_not_source_lock_composer", HERE / "compose.py")
    composer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(composer)
    lock = composer.prepare_lock(args.parent)
    raw = (json.dumps(lock, sort_keys=True, indent=2) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
    if path.read_bytes() != raw:
        raise ValueError("complete source lock readback")
    print(json.dumps(dict(status="FROZEN_SOURCE_LOCK_ONLY", bytes=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(), source=lock["source"], functions=lock["functions"],
        dependencies=len(lock["complete_dependency_closure"]), native_executed=False), sort_keys=True))


if __name__ == "__main__":
    main()
