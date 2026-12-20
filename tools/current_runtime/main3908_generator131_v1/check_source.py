#!/usr/bin/env python3
"""Compile and exercise the actual source/API path without a cold build or native invocation."""
import argparse
import ast
import hashlib
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
COMMON_SHA = "dc3f3a1feb3af1184631e8fa329ff9a91bc894b86f24ac23a3ab2718def08bdf"
raw = (HERE / "common.py").read_bytes()
if hashlib.sha256(raw).hexdigest() != COMMON_SHA:
    raise ValueError("complete Generator131 source-check common")
C = types.ModuleType("generator3908_source_check_common")
C.__file__ = str(HERE / "common.py")
exec(compile(raw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    C.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "original CPython3.12 isolated assertions")
    args.repository = args.repository.resolve(strict=True)
    args.output = args.output.absolute()
    C.need(args.output.resolve() == args.output and not args.output.exists()
           and not args.output.is_relative_to(args.repository)
           and not args.repository.is_relative_to(args.output), "fresh source-check output")
    args.output.mkdir(parents=True)
    inputs = C.Inputs()
    report = {"schema": "heptatorch.main3908.generator131.source-check.v1",
              "status": "FAIL_SOURCE_CHECK", "native_executed": False, "Torch_executed": False,
              "qualification": "HOLD", "error": None}
    try:
        spec = C.contract(args.repository, inputs)
        compiled = {}
        for name in spec["Python_files"]:
            filename = C.path(HERE, name)
            value = inputs.bind(filename, spec["package_inputs"][name])
            ast.parse(value, filename=str(filename))
            compile(value, str(filename), "exec", dont_inherit=True, optimize=0)
            compiled[name] = C.identity(value)
        report["complete_syntax_sources"] = compiled
        C.write(args.output / "syntax.json", compiled)
        source = C.local_module("source.py", spec["package_inputs"]["source.py"], inputs,
                                "generator3908_source_check_source")
        controller = C.local_module("run.py", spec["package_inputs"]["run.py"], inputs,
                                    "generator3908_source_check_controller")
        report["complete_actual_source_interface"] = controller.source_phase(args, spec, inputs, source)
        report["after"] = inputs.recheck()
        report["status"] = "PASS_COMPLETE_GENERATOR131_SOURCE_AND_API_ONLY"
        return 0
    except BaseException:
        report["error"] = traceback.format_exc()
        print(report["error"], file=sys.stderr, flush=True)
        return 1
    finally:
        report["complete_inputs"] = inputs.rows
        C.write(args.output / "result.json", report)


if __name__ == "__main__":
    raise SystemExit(main())
