#!/usr/bin/env python3
"""Run all unchanged fresh30/native44 predicates with the explicitly pinned image16 linker."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = "tests/unified_autograd_recorded_v1/run.py"
BASE_SHA = "e9f701389222e79d4eca3a2b142ec18339a02e94933496f2aff806867308dc18"
FRESH = "tests/unified_autograd_fresh_v1/run.py"
FRESH_SHA = "6684898f40c1bb959a350ac42d251c1fd32ff78f9e618d94eb5f37ad5c8863ac"
OLD = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def derived_module(relative, pin, name, before, after):
    path = ROOT / relative
    original = path.read_bytes()
    assert sha(original) == pin, "whole frozen numerical coordinator"
    assert original.count(before) == 1 and after not in original
    derived = original.replace(before, after)
    assert derived.count(after) == 1 and derived.replace(after, before) == original
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(derived, str(path) + ":explicit-image16-binding", "exec",
                 dont_inherit=True, optimize=0), module.__dict__)
    assert path.read_bytes() == original
    proof = dict(original_sha256=sha(original), derived_sha256=sha(derived),
                 before=before.decode(), after=after.decode(),
                 complete_source_inverse=True, original_file_unchanged=True,
                 numerical_population_and_assertions_unchanged=True)
    return module, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    spec = importlib.util.spec_from_file_location("dual_actual_fresh_binding", HERE / "binding.py")
    binding = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(binding)
    inputs = binding.Inputs()
    for path in (Path(__file__).resolve(), HERE / "binding.py", ROOT / BASE, ROOT / FRESH):
        inputs.read(path)
    proof, source_inverse, binary, _ = binding.admit_application(args.application, inputs)
    _, base_inverse = derived_module(BASE, BASE_SHA, "dual_actual_fresh_base",
        ('LINKER_SHA = "' + OLD + '"').encode(),
        ('LINKER_SHA = "' + LINKER + '"').encode())
    fresh, fresh_inverse = derived_module(FRESH, FRESH_SHA, "dual_actual_fresh_native44",
        b'base = load(BASE_PATH, "fresh30_recorded_admission")',
        b'import dual_actual_fresh_base as base')
    sys.argv = [str(ROOT / FRESH), "--binary", str(binary),
                "--reference", str(args.reference.resolve(strict=True)),
                "--expected-source-sha", proof["source_sha256"],
                "--expected-native-sha", proof["native_sha256"],
                "--output", str(args.output.resolve())]
    fresh.main()
    assert binding.admit_application(args.application, inputs)[0] == proof
    result = dict(schema="heptatorch.dual-roll-actual.fresh44-wrapper.v1",
        status="PASS_UNCHANGED_FRESH30_NATIVE44_ON_CORRECTED_DUAL_IMAGE",
        complete_current_build=proof, source_and_reader_inverse=source_inverse,
        recorded_reader_inverse=base_inverse, fresh_coordinator_inverse=fresh_inverse,
        actual_report=binding.identity(inputs.read(args.output / "report.json")),
        complete_inputs=inputs.recheck(), native_executed=True,
        fresh_Torch_collector_executed_in_this_process=False,
        original_private_qualification_replayed=False, general_autograd_qualified=False,
        full_pytorch_rewrite_complete=False)
    with (args.output / "wrapper-source-admission.json").open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main()
