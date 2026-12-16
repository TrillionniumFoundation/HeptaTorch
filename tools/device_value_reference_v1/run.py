#!/usr/bin/env python3
"""Collect and wholly reread independent C10 and private-Python device observations."""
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
  "tests/device_value_reference_v1/common.py": {
    "bytes": 5265,
    "sha256": "af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f"
  },
  "tests/device_value_reference_v1/sources.py": {
    "bytes": 8738,
    "sha256": "0bf48d51f04338a34aa458bd660b6c1702a84f4b3f4051ac1745d799abab3920"
  },
  "tests/device_value_reference_v1/readback.py": {
    "bytes": 9579,
    "sha256": "651fbd10dd4e57e9ef807e3476c9510213aa5015ac4c21f528393cae84ad93b3"
  },
  "tests/device_value_reference_v1/collect.py": {
    "bytes": 19264,
    "sha256": "dbee6258aaa1498ddd35d97b2af482a8a95f68928da4dda928513b85070b7dba"
  },
  "tools/device_value_reference_v1/collect.py": {
    "bytes": 20200,
    "sha256": "31bc95a1962cf1f487709e6af7b47bc946bec8851695de7364f16bf6956891b2"
  }
}


def module(path):
    selected = ROOT / path
    raw = selected.read_bytes()
    fact = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if fact != PINS[path]:
        raise ValueError("whole fixed device-value collection module: " + path)
    spec = importlib.util.spec_from_file_location("device_value_run_" + selected.parent.name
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
    common = module("tests/device_value_reference_v1/common.py")
    common.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
                and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
                and sys.platform == "linux" and platform.machine() == "x86_64"
                and "torch" not in sys.modules,
                "ordinary isolated host collector with no Torch import")
    source = module("tests/device_value_reference_v1/sources.py")
    reader = module("tests/device_value_reference_v1/readback.py")
    inputs = common.Inputs()
    inputs.read(Path(__file__))
    for path, expected in PINS.items():
        inputs.read(ROOT / path, expected)
    source_before = source.check(inputs)
    output = args.output.absolute()
    common.need(output == output.resolve() and not output.is_relative_to(args.prefix.resolve(strict=True)),
                "canonical separate device-value evidence directory")
    if args.verify_only:
        common.need(output.is_dir(), "complete existing device-value evidence")
        proof, actual = reader.read(output, inputs)
        if args.readback_output is not None:
            common.dump(args.readback_output, proof)
        print(common.canonical(dict(status=proof["status"], population=proof["population"],
                                    pure_reader_native_executed=False)), flush=True)
        return proof
    common.need(args.readback_output is None and not output.exists(),
                "fresh complete collection directory with no reused receipts")
    output.mkdir(parents=True)
    common.dump(output / "device-value-source-preflight.json", source_before)
    result = dict(schema="heptatorch.device-value.reference-collection.v1",
        status="FAIL_INCOMPLETE_DEVICE_VALUE_REFERENCE",
        actual_Torch_executed_by_host=False, HIA_executed=False,
        public_acceptance_promoted=False)
    try:
        cpp = module("tools/device_value_reference_v1/collect.py")
        cpp_args = argparse.Namespace(prefix=args.prefix, wheel=args.wheel,
            copied_manifest=args.copied_manifest, source_evidence=args.source_evidence,
            output=output / "device-value-cpp", cmake=args.cmake, cxx=args.cxx)
        cpp_report = cpp.collect(cpp_args)
        python = module("tests/device_value_reference_v1/collect.py")
        wanted = [str(ROOT / "tests/device_value_reference_v1/collect.py"),
            "--prefix", str(args.prefix.resolve(strict=True)),
            "--wheel", str(args.wheel.resolve(strict=True)),
            "--copied-manifest", str(args.copied_manifest.resolve(strict=True)),
            "--source-evidence", str(args.source_evidence.resolve(strict=True)),
            "--output", str(output / "device-value-python")]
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
        common.dump(output / "device-value-complete-readback.json", proof)
        result.update(status="OBSERVED_COMPLETE_DEVICE_VALUE_REFERENCE_WITH_FULL_CUSTODY",
            population=proof["population"], source_preflight=source_before,
            complete_cpp_collection=common.identity(inputs.read(
                output / "device-value-cpp/device-value-cpp-collection.json")),
            complete_python_collection=common.identity(inputs.read(
                output / "device-value-python/device-value-python-collection.json")),
            complete_readback=common.identity(inputs.read(output / "device-value-complete-readback.json")),
            reference_owned_processes=4, actual_reference_not_native_qualification=True,
            all_inputs=inputs.recheck())
        common.dump(output / "device-value-collection.json", result)
        print(common.canonical(dict(status=result["status"], population=proof["population"])), flush=True)
        return result
    except BaseException as error:
        result["error"] = dict(type=type(error).__name__, message=str(error),
                               traceback=traceback.format_exc())
        if not (output / "device-value-collection.json").exists():
            common.dump(output / "device-value-collection.json", result)
        raise


if __name__ == "__main__":
    main()
