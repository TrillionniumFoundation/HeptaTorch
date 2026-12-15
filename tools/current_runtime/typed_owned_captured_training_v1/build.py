#!/usr/bin/env python3
"""Reconstruct and cold-build the exact captured typed-owned SGD application."""
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    path = HERE / "derive.py"
    spec = importlib.util.spec_from_file_location("captured_training_coordinator_derivation", path)
    derivation = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(derivation)
    body, proof = derivation.derive()
    scope = dict(__file__=str(Path(__file__).resolve()), __name__="captured_training_derived_coordinator",
                 COORDINATOR_DERIVATION=proof)
    exec(compile(body, str(Path(__file__).resolve()), "exec", dont_inherit=True, optimize=0), scope)
    scope["main"]()


if __name__ == "__main__":
    main()
