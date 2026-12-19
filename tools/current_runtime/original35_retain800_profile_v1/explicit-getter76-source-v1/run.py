#!/usr/bin/env python3
"""Run every original76 assertion using explicitly bound public grad_fn requests."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import getter_binding as G

def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--repository", type=Path, required=True)
    options, original_args = parser.parse_known_args()
    repository = options.repository.resolve(strict=True)
    G.need(original_args.count("--build-directory") == 1, "one complete actual build")
    directory = Path(original_args[original_args.index("--build-directory") + 1]).resolve(strict=True)
    policy, evidence = G.source_gate()
    source = repository / "tests/current_runtime_legacy/run.py"
    raw = source.read_bytes()
    G.need(G.sha(raw) == policy["original_runner_sha256"]
           and raw == (G.HERE / "basis/runner/run.py").read_bytes(), "whole original runner unchanged")
    spec = importlib.util.spec_from_file_location("complete_original76_runner", source)
    original = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original)
    actual_original = original.frozen_sources
    original.frozen_sources = lambda out, bind: G.apply(
        repository, directory, out, bind, actual_original)
    before_argv = sys.argv
    result = 1
    try:
        sys.argv = [str(source), *original_args]
        result = original.main()
    finally:
        original.frozen_sources = actual_original
        sys.argv = before_argv
        G.need(source.read_bytes() == raw, "whole original runner bytes unchanged after execution")
        G.need(original.frozen_sources is actual_original, "runtime binding restored")
    return result

if __name__ == "__main__":
    raise SystemExit(main())
