#!/usr/bin/env python3
"""Observe every actual common2778 artifact and the complete original seven-build admission."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import binding


def main():
    parser = binding.arguments(argparse.ArgumentParser(description=__doc__, allow_abbrev=False))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 "use Python -I -S -B")
    binding.need(not args.output.exists(), "fresh complete readback output")
    lock = binding.HERE / "execution-lock.json"
    binding.need(not lock.exists(), "observation is written only once after the complete actual readback")
    args.output.mkdir(parents=True, exist_ok=False)
    proof = binding.complete(args, require_observation=False)
    binding.save(args.output / "complete-readback.json", proof)
    binding.save(lock, proof["actual_execution_lock"])
    binding.need(binding.execution() == proof["actual_execution_lock"], "full observed lock read back")
    binding.save(args.output / "report.json", dict(
        status="PASS_COMPLETE_EIGHT_COLD_BUILD_READBACK",
        actual_execution_lock=proof["actual_execution_lock"],
        complete_readback=binding.identity(args.output / "complete-readback.json"),
        source_capture_map=binding.capture_map(),
        all_sources={str(path): binding.identity(path) for path in binding.source_paths()},
        no_native_or_Torch_execution=True,
        old_numeric_qualification_transferred=False))
    print(json.dumps(dict(status="PASS_COMPLETE_EIGHT_COLD_BUILD_READBACK",
        source_sha256=proof["source_sha256"], native_sha256=proof["native_sha256"],
        functions=proof["functions"], units=proof["units"], processes=proof["processes"],
        portable_inputs=len(proof["portable_inputs"])), sort_keys=True))


if __name__ == "__main__":
    main()
