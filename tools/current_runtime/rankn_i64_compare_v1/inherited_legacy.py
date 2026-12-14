#!/usr/bin/env python3
"""Run unchanged legacy scenarios with explicit fixed 1421 build admission."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parents[2] / "tests/rankn_legacy_coexistence/qualify.py"
ORIGINAL_SHA = "67720322abbd944df23971a1a34c834e37591b2f9f91ab3684fa08361c6f91db"
BINDING_SHA = "9a5d0ccc55d4c28175f1d2aad48d46b7a14c8f0ecaa3374da20487a6e660cae5"
BASELINE_SOURCE = "f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79"
BASELINE_ELF = "f474be55dfeb1bb8921eda82958713f9a4b6c1c20d7bf8f37f555f609dfa6e71"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    if sys.flags.optimize or sha(ORIGINAL) != ORIGINAL_SHA:
        raise ValueError("requires unoptimized Python and the unchanged legacy controller")
    binding_path = HERE.parents[2] / "tests/rankn_i64_compare/build_binding.py"
    if sha(binding_path) != BINDING_SHA:
        raise ValueError("requires the exact fixed 1421/27-unit admission")
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output", type=Path, required=True)
    args, _ = parser.parse_known_args()
    binding = module(binding_path, "legacy1421_explicit_complete_admission")
    original = module(ORIGINAL, "legacy1421_unchanged_actual_scenarios")
    original_admit = original.bind_build
    admissions = []
    adapter_sha = sha(Path(__file__))

    def admit(binary):
        if sha(binary) == "67dda91667b66ba72a978cd53efe4b65399eb941e884afbd602a5b17ce007867":
            result = binding.bind_build(binary.parent / "build.json", binary)
            answer = dict(executable=str(binary), native_sha256=result["native_sha256"],
                          source_sha256=result["source_sha256"],
                          build_report_sha256=result["report_sha256"],
                          functions=result["functions"], native_objects=result["objects"],
                          explicit_cold_admission=result)
        else:
            answer = original_admit(binary)
            if (answer["native_sha256"] != BASELINE_ELF
                    or answer["source_sha256"] != BASELINE_SOURCE or answer["functions"] != 1317):
                raise ValueError("only the exact original baseline is admitted outside the fixed successor")
        answer["explicit_inherited_adapter"] = dict(
            adapter_sha256=adapter_sha, original_controller_sha256=ORIGINAL_SHA,
            binding_implementation_sha256=BINDING_SHA,
            alteration="only complete cold-build admission; original scenarios and expectations unchanged")
        admissions.append(answer)
        return answer

    original.bind_build = admit
    original.main()
    report_path = args.output / "report.json"
    report = json.loads(report_path.read_bytes())
    if report["status"] != "PASS_FINITE_LEGACY_COEXISTENCE":
        raise ValueError("the unchanged original gate did not pass")
    if sha(ORIGINAL) != ORIGINAL_SHA or sha(binding_path) != BINDING_SHA or sha(Path(__file__)) != adapter_sha:
        raise ValueError("bound admission/controller source changed during execution")
    receipt = dict(status="PASS_EXPLICIT_1421_LEGACY_ADAPTER", adapter_sha256=adapter_sha,
                   original_controller_sha256=ORIGINAL_SHA, binding_sha256=BINDING_SHA,
                   actual_report_sha256=sha(report_path), admissions=admissions,
                   original_scenarios_unchanged=True, full_pytorch_rewrite_complete=False)
    with (args.output / "explicit-adapter.json").open("x") as stream:
        stream.write(json.dumps(receipt, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
