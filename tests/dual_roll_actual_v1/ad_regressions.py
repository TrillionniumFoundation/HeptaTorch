#!/usr/bin/env python3
"""Run unchanged mixed12/shared8 predicates under an explicit corrected2182 artifact binding."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINALS = {
    "mixed": ("tests/dual_autograd_v1/mixed.py", "a6a2cfcc5416e27c7214c58a07a6dcb1228b5b2d2d90dd660df926b7816cfec8"),
    "shared": ("tests/dual_autograd_v1/shared.py", "4597f3038e7a14a555c0b9c0da5113074ac9bf7720444813649b3ae540b6a336"),
}


def main():
    spec = importlib.util.spec_from_file_location("dual_actual_binding", HERE / "binding.py")
    binding = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = binding
    spec.loader.exec_module(binding)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=tuple(ORIGINALS), required=True)
    parser.add_argument("--profile", choices=tuple(binding.PROFILES), default="dualactual2182")
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
                 "isolated unchanged numerical regression with assertions enabled")
    wrapper_before = binding.read(Path(__file__).resolve())
    modules = {}
    for name in ("mixed", "shared") if args.suite == "shared" else ("mixed",):
        relative, pin = ORIGINALS[name]
        path = ROOT / relative
        original = binding.read(path)
        binding.need(binding.identity(original)["sha256"] == pin, "whole frozen original regression source")
        before, after = b"import binding\n", b"import dual_actual_binding as binding\n"
        binding.need(original.count(before) == 1 and after not in original, "one top-level artifact binding import")
        derived = original.replace(before, after)
        binding.need(derived.count(after) == 1 and derived.replace(after, before) == original,
                     "whole numerical/Owner/lifetime producer source inverse")
        proof = dict(original=binding.identity(original), derived=binding.identity(derived),
            complete_original_source_inverse=True, original_file_unchanged=True,
            only_top_level_artifact_binding_import_adapted=True,
            all_original_numerical_population_lifetime_and_Owner_predicates_preserved=True,
            fresh_Torch_execution=False, old_native_qualification_transferred=False)
        binding.WRAPPER_PROOFS[relative] = proof
        module = types.ModuleType(name)
        module.__file__ = str(path)
        sys.modules[name] = module
        exec(compile(derived, str(path) + ":dualactual2182-binding-import", "exec",
                     dont_inherit=True, optimize=0), module.__dict__)
        binding.need(binding.read(path) == original, "entire original numerical producer unchanged")
        modules[name] = module
    sys.argv = [str(ROOT / ORIGINALS[args.suite][0]), "--profile", args.profile,
                "--build", str(args.build.resolve(strict=True)), "--output", str(args.output.resolve())]
    modules[args.suite].main()
    binding.need(binding.read(Path(__file__).resolve()) == wrapper_before, "entire wrapper unchanged")
    report = dict(schema="heptatorch.dual-roll-actual.unchanged-AD-regression-wrapper.v1",
        status="PASS_UNCHANGED_ORIGINAL_PREDICATES_ON_COMBINED_IMAGE", suite=args.suite,
        profile=args.profile, wrapper=binding.identity(wrapper_before), originals=binding.WRAPPER_PROOFS,
        actual_report=binding.identity(binding.read(args.output / "report.json")),
        native_executed=True, actual_Torch_executed=False,
        complete_original44_regression_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    with (args.output / "wrapper-source-admission.json").open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main()
