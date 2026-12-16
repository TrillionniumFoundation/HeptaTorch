#!/usr/bin/env python3
"""Collect and wholly reread independent C10 and private-Python layout/memory-format observations."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import traceback

ROOT = Path(__file__).resolve().parents[2]
PINS = {
  "tests/layout_memory_format_reference_v1/common.py": {
    "bytes": 5265,
    "sha256": "af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f"
  },
  "tests/layout_memory_format_reference_v1/sources.py": {
    "bytes": 9422,
    "sha256": "318a1aedf503e4554aecc725c93bd207b24317ed7f1a5414a535b46c2375216f"
  },
  "tests/layout_memory_format_reference_v1/readback.py": {
    "bytes": 10043,
    "sha256": "1092ccc9f03990932249b1d0188bc9fce5dda1e3983d352586ec3e58b7ff6d17"
  },
  "tests/layout_memory_format_reference_v1/collect.py": {
    "bytes": 19639,
    "sha256": "933f6151d0dd2e72aa2c726c5951337b8fea0d94dc1ff410bf0a71e971c7b651"
  },
  "tools/layout_memory_format_reference_v1/collect.py": {
    "bytes": 20521,
    "sha256": "4003fb34213733ba4b5a35dac2dd81bd84e9bbd70407a5fe4c1a93e71393f4c0"
  }
}


def module(path):
    selected = ROOT / path
    raw = selected.read_bytes()
    fact = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if fact != PINS[path]:
        raise ValueError("whole fixed layout-memory-format collection module: " + path)
    spec = importlib.util.spec_from_file_location("layout_memory_format_run_" + selected.parent.name
                                                + "_" + selected.stem, selected)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(selected), "exec", dont_inherit=True, optimize=0), value.__dict__)
    if selected.read_bytes() != raw:
        raise ValueError("whole collection module changed while loading")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prefix", "wheel", "copied-manifest", "source-evidence", "output", "cmake", "cxx"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--readback-output", type=Path)
    args = parser.parse_args()
    common = module("tests/layout_memory_format_reference_v1/common.py")
    common.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
                and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
                and sys.platform == "linux" and platform.machine() == "x86_64"
                and "torch" not in sys.modules,
                "ordinary isolated host collector with no Torch import")
    source = module("tests/layout_memory_format_reference_v1/sources.py")
    reader = module("tests/layout_memory_format_reference_v1/readback.py")
    inputs = common.Inputs()
    inputs.read(Path(__file__))
    for path, expected in PINS.items():
        inputs.read(ROOT / path, expected)
    source_before = source.check(inputs)
    output = args.output.absolute()
    common.need(output == output.resolve() and not output.is_relative_to(args.prefix.resolve(strict=True)),
                "canonical separate layout-memory-format evidence directory")
    if args.verify_only:
        common.need(output.is_dir(), "complete existing layout-memory-format evidence")
        proof, actual = reader.read(output, inputs)
        if args.readback_output is not None:
            common.dump(args.readback_output, proof)
        print(common.canonical(dict(status=proof["status"], population=proof["population"],
                                    pure_reader_native_executed=False)), flush=True)
        return proof
    common.need(args.readback_output is None and not output.exists(),
                "fresh complete collection directory with no reused receipts")
    output.mkdir(parents=True)
    common.dump(output / "layout-memory-format-source-preflight.json", source_before)
    result = dict(schema="heptatorch.layout-memory-format.reference-collection.v1",
        status="FAIL_INCOMPLETE_LAYOUT_MEMORY_FORMAT_REFERENCE",
        actual_Torch_executed_by_host=False, HIA_executed=False,
        public_acceptance_promoted=False)
    try:
        cpp = module("tools/layout_memory_format_reference_v1/collect.py")
        cpp_args = argparse.Namespace(prefix=args.prefix, wheel=args.wheel,
            copied_manifest=args.copied_manifest, source_evidence=args.source_evidence,
            output=output / "cpp", cmake=args.cmake, cxx=args.cxx)
        cpp_report = cpp.collect(cpp_args)
        python = module("tests/layout_memory_format_reference_v1/collect.py")
        wanted = [str(ROOT / "tests/layout_memory_format_reference_v1/collect.py"),
            "--prefix", str(args.prefix.resolve(strict=True)),
            "--wheel", str(args.wheel.resolve(strict=True)),
            "--copied-manifest", str(args.copied_manifest.resolve(strict=True)),
            "--source-evidence", str(args.source_evidence.resolve(strict=True)),
            "--output", str(output / "python")]
        previous_argv = sys.argv
        try:
            sys.argv = wanted
            python_report = python.main()
        finally:
            sys.argv = previous_argv
        common.need(sys.argv is previous_argv, "original host argv restored after the whole Python collector")
        proof, actual = reader.read(output, inputs)
        common.need(source.check(inputs) == source_before,
                    "complete source migrations and input scope unchanged after both actual collectors")
        common.dump(output / "layout-memory-format-complete-readback.json", proof)
        result.update(status="OBSERVED_COMPLETE_LAYOUT_MEMORY_FORMAT_REFERENCE_WITH_FULL_CUSTODY",
            population=proof["population"], source_preflight=source_before,
            complete_cpp_collection=common.identity(inputs.read(
                output / "cpp/layout-memory-format-cpp-collection.json")),
            complete_python_collection=common.identity(inputs.read(
                output / "python/layout-memory-format-python-collection.json")),
            complete_readback=common.identity(inputs.read(output / "layout-memory-format-complete-readback.json")),
            reference_owned_processes=4, actual_reference_not_native_qualification=True,
            all_inputs=inputs.recheck())
        common.dump(output / "layout-memory-format-reference.json", result)
        print(common.canonical(dict(status=result["status"], population=proof["population"])), flush=True)
        return result
    except BaseException as error:
        result["error"] = dict(type=type(error).__name__, message=str(error),
                               traceback=traceback.format_exc())
        if not (output / "layout-memory-format-reference.json").exists():
            common.dump(output / "layout-memory-format-reference.json", result)
        raise


if __name__ == "__main__":
    main()
