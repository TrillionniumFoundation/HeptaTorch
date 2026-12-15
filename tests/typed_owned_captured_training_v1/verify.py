#!/usr/bin/env python3
"""Qualify one captured2299 image against the complete declared training populations."""
import importlib.util
from pathlib import Path
import sys
from types import ModuleType

HERE = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    derivation = module("captured_integration_derivation", HERE / "derive.py")
    captured = module("captured_integration_extra_gates", HERE / "captured_gates.py")
    owned_body, owned_proof = derivation.derive_owned()
    gates = ModuleType("captured_integration_complete_owned_gates")
    gates.__file__ = str(HERE / "derived_owned_gates.py")
    exec(compile(owned_body, gates.__file__, "exec", dont_inherit=True, optimize=0), gates.__dict__)
    body, proof = derivation.derive()
    proof["owned_gate_derivation"] = owned_proof
    scope = dict(__file__=str(Path(__file__).resolve()), __name__="captured_integration_derived",
                 GATE_DERIVATION=proof, OWNED_GATES=gates, CAPTURED_GATES=captured,
                 INTEGRATOR_INPUTS=(Path(__file__).resolve(), HERE / "derive.py", HERE / "captured_gates.py",
                     derivation.PARENT / "derive.py", derivation.PARENT / "verify.py",
                     derivation.PARENT / "owned_gates.py", HERE.parent / "typed_training_v1/verify.py"))
    exec(compile(body, str(Path(__file__).resolve()), "exec", dont_inherit=True, optimize=0), scope)
    scope["main"]()


if __name__ == "__main__":
    main()
