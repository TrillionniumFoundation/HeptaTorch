#!/usr/bin/env python3
"""Call the complete fixed public192 context on the actual source-admitted candidate."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys
import types

CONTEXT = "8a462495c0b1a4345c621cfb2a04ffae39b61c9b2f64d660c64dd5ef1aa2b088"
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"


def need(ok, message):
    if not ok:
        raise ValueError("whole source context: " + message)


def load(path, expected, name):
    raw = path.read_bytes()
    need(expected is None or hashlib.sha256(raw).hexdigest() == expected, "complete fixed module")
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("candidate", "context", "physical-inputs", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original -I -S -B source execution")
    need(not args.output.exists(), "new complete context report")
    common = load(args.physical_inputs.resolve(strict=True), PROFILE, "F64_public192_original_physical_inputs")
    inputs = common.Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(args.physical_inputs.resolve(strict=True), PROFILE)
    inputs.bind(args.context.resolve(strict=True), CONTEXT)
    context = load(args.context.resolve(strict=True), CONTEXT, "F64_complete_original_public192_context")
    runtime_path = args.candidate.resolve(strict=True) / "tools/current_runtime/successor_admission/runtime.py"
    inputs.bind(runtime_path)
    runtime = load(runtime_path, None, "F64_current_source_admitted_runtime")
    runtime.profile(inputs.bind)
    result = context.verify(args.candidate.resolve(strict=True), inputs, runtime.restore_observer)
    inputs.recheck()
    need(result["status"] == "PASS_ENTERED_COMPLETE_ORIGINAL_PUBLIC192_SOURCE_CONTEXT_ONLY"
         and result["original_context_entered"] is True and result["original_context_exited"] is True
         and result["all_nine_sources_unchanged"] is True and result["native_executed"] is False
         and result["Torch_executed"] is False and result["numerical_cases_qualified"] == 0,
         "the complete original context and all source assertions")
    result.update(inputs=inputs.records, all_inputs_unchanged=True)
    raw = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as stream:
        stream.write(gzip.compress(raw, compresslevel=6, mtime=0))
    need(gzip.decompress(args.output.read_bytes()) == raw, "whole complete JSON gzip readback")
    print(json.dumps(dict(status=result["status"], complete_bytes=len(raw),
        complete_sha256=hashlib.sha256(raw).hexdigest(), native_executed=False, Torch_executed=False)), flush=True)


if __name__ == "__main__":
    main()
