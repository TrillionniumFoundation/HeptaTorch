#!/usr/bin/env python3
"""Reuse the original fixed-reference execution and provenance without edits."""
import argparse
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "f64_unary_input_matmul_v1/reference.py"
spec = importlib.util.spec_from_file_location("f64_numeric_original_reference", SOURCE)
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)


if __name__ == "__main__":
    # Only the main driver's case population is redirected. The imported execute,
    # observe, exact byte snapshots and all original provenance checks are intact.
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument("--population", type=Path, default=HERE)
    options, remaining = parser.parse_known_args()
    sys.argv = [sys.argv[0]] + remaining
    original.HERE = options.population.resolve()
    raise SystemExit(original.main())
