#!/usr/bin/env python3
"""Compare every actual artifact of two independently bound combined2174 cold builds."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import binding


def check(first, second, profile):
    archive = binding.load(ROOT / "tests/typed_chain2077_recovery_v1/archive_reference.py",
                           "dual_roll_cold_inputs")
    inputs = archive.WholeInputs()
    inputs.read(Path(__file__).resolve())
    a, inverse_a, _ = binding.bind_build(ROOT, first, profile, inputs)
    b, inverse_b, _ = binding.bind_build(ROOT, second, profile, inputs)
    binding.need(inverse_a == inverse_b, "same complete artifact-reader and ancestry inverse")
    module, inverse = binding.reader(ROOT)
    selected = binding.PROFILES[profile]
    result = module.check(first, second, selected["functions"], selected["prefix"])
    binding.need(result["compared_files"] == 123 and result["units"] == 39
        and result["source_sha256"] == a["source_sha256"] == b["source_sha256"]
        and result["native_sha256"] == a["native_sha256"] == b["native_sha256"],
        "all 123 compiler/source/object/request/ELF/stream artifacts compared")
    result.update(schema="heptatorch.dual-roll.complete-cold-pair.v1", profile=profile,
        complete_external_build_input_custody_rechecked=True,
        artifact_reader_inverse=inverse, complete_source_inverse=inverse_a,
        complete_current_inputs=inputs.recheck(), native_executed=False,
        actual_Torch_executed=False, old_native_qualification_transferred=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first", "second", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--profile", choices=tuple(binding.PROFILES), default="dualroll2174")
    args = parser.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
                 "isolated asserted complete cold comparison")
    binding.need(not args.output.exists(), "new complete cold-pair receipt")
    result = check(args.first.resolve(strict=True), args.second.resolve(strict=True), args.profile)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "functions", "units",
        "source_sha256", "native_sha256", "compared_files")}, sort_keys=True))


if __name__ == "__main__":
    main()
