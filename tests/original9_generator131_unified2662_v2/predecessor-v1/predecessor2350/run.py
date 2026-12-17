#!/usr/bin/env python3
"""Run the whole original131 coordinator on the independently admitted2350 image."""
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent

def main():
    path = HERE / "coordinator.py"
    raw = path.read_bytes()
    helper = types.ModuleType("generator2350_complete_original_outer_derivation")
    helper.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), helper.__dict__)
    helper.need(path.read_bytes() == raw, "whole coordinator source unchanged during load")
    return helper.execute()

if __name__ == "__main__":
    raise SystemExit(main())
