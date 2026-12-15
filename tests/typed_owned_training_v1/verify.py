#!/usr/bin/env python3
"""Qualify one combined owned-training image against every required gate."""
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    derivation = module("owned_integration_derivation", HERE / "derive.py")
    gates = module("owned_integration_extra_gates", HERE / "owned_gates.py")
    body, proof = derivation.derive()
    scope = dict(__file__=str(Path(__file__).resolve()), __name__="owned_integration_derived",
                 GATE_DERIVATION=proof, OWNED_GATES=gates,
                 INTEGRATOR_INPUTS=(Path(__file__).resolve(), HERE / "derive.py",
                                    HERE / "owned_gates.py", derivation.ORIGINAL))
    exec(compile(body, str(Path(__file__).resolve()), "exec", dont_inherit=True, optimize=0), scope)
    scope["main"]()


if __name__ == "__main__":
    main()
