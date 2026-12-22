#!/usr/bin/env python3
"""Cold-build the F32 SGD arithmetic repair with unchanged native limits."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import sys
import time


def main():
    home = Path(__file__).resolve().parent
    support = runpy.run_path(str(home.parent / "sgd_f64_scalar64_v1/build.py"))
    require, save, phase = (support[name] for name in ("require", "save", "phase"))
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent-build", type=Path, required=True,
                        help="completed sgd_f64_scalar64_v1 build directory")
    parser.add_argument("--toolchain", type=Path, required=True,
                        help="original qualified compiler/linker directory")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args()
    require(args.timeout > 0, "timeout must be positive")
    output = args.output.absolute()
    require(not output.exists() and not output.is_symlink(), "output must be new")
    output.mkdir(parents=True)
    report = {"schema": "heptatorch.sgd-f32-exact-build.v1", "status": "RUNNING", "phases": [],
              "default_runtime_changed": False, "native_numerical_validation_executed": False,
              "full_pytorch_rewrite_complete": False}
    save(output / "report.json", report)
    started = time.monotonic()
    try:
        parent, toolchain = args.parent_build.resolve(strict=True), args.toolchain.resolve(strict=True)
        parent_report = json.loads((parent / "report.json").read_bytes())
        require(parent_report["status"] == "PASS_F64_SGD_SCALAR64_COLD_BUILD" and
                parent_report["native_sha256"] == "828fbac5e34f94d353310a9852c1b50faed88418490418dd65405f2f46fbdb65",
                "complete qualified scalar64 SGD parent required")
        report["phases"].append(phase(output, "compose", [sys.executable, "-I", "-S", "-B", home / "apply.py",
            "--parent", parent / "candidate/basis", "--output", output / "candidate"], args.timeout))
        source = output / "candidate/basis/tools/current_runtime/source"
        report["phases"].append(phase(output, "cold", [sys.executable, "-I", "-S", "-B",
            output / "candidate/basis/tools/current_runtime/build.py", "--manifest", source / "manifest.json",
            "--source-root", source, "--compiler", toolchain / "stack-module-compiler",
            "--linker", toolchain / "stack-linker-session", "--output", output / "cold"], args.timeout))
        report["phases"].append(phase(output, "relocations", [sys.executable, "-I", "-S", "-B",
            home.parent / "gelu_f64_joint_v1/inspect_relocations.py"], args.timeout,
            {"root": str(output / "relocations"), "builds": {"sgd_f32_exact": str(output / "cold")}}))
        cold = json.loads((output / "cold/build.json").read_bytes())
        source_report = json.loads((output / "candidate/source-report.json").read_bytes())
        census = json.loads((output / "relocations/report.json").read_bytes())
        expected_raw = (home / "expected-products.json").read_bytes()
        expected = json.loads(expected_raw)
        actual = census["builds"]["sgd_f32_exact"]["undefined_symbol_relocations"]
        require(cold["status"] == "PASS_NATIVE_BUILD_ONLY" and cold["functions"] == 3861
                and len(cold["limits"]) == 14 and len(cold["processes"]) == 32
                and all(row["started"] and row["exit_code"] == 0 for row in cold["processes"])
                and not cold["objects_reused"] and cold["all_inputs_unchanged"],
                "incomplete fresh native build")
        require(cold["limits"] == source_report["limits"] and actual <= 32768,
                "original native resource limits exceeded")
        require(hashlib.sha256((output / "cold/heptatorch").read_bytes()).hexdigest() == cold["native_sha256"],
                "native image differs from its build record")
        for key in ("source_sha256", "manifest_sha256", "compiler_sha256", "linker_sha256",
                    "native_bytes", "native_sha256", "limits", "stack"):
            require(cold[key] == expected[key], "frozen product differs: " + key)
        actual_objects = {unit["name"]: {key: unit[key] for key in
                          ("object_bytes", "object_sha256", "source_sha256")} for unit in cold["units"]}
        require(actual_objects == expected["objects"] and actual == expected["actual_elf_external_calls"],
                "frozen object products or ELF relocation count differ")
        report.update(status="PASS_F32_SGD_EXACT_COLD_BUILD", source_functions=3861, compilation_units=31,
                      native_processes=32, objects_reused=False, source_sha256=cold["source_sha256"],
                      native_sha256=cold["native_sha256"], actual_elf_external_calls=actual,
                      external_call_headroom=32768 - actual, limits=cold["limits"],
                      expected_products_sha256=hashlib.sha256(expected_raw).hexdigest(),
                      all_frozen_products_matched=True, seconds=time.monotonic() - started)
    except Exception as error:
        report.update(status="FAIL", error=str(error), seconds=time.monotonic() - started)
        save(output / "report.json", report)
        raise
    save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "native_sha256", "source_functions",
                      "actual_elf_external_calls", "seconds")}, sort_keys=True))


if __name__ == "__main__":
    main()
