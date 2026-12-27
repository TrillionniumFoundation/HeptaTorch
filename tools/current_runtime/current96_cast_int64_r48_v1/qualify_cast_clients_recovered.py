#!/usr/bin/env python3
"""Execute the published cast gates against a complete composed assembly.

This parameterized runner was recovered after an executor reset. All result
files are newly executed; historical results are never copied into this run.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True

GATES = (
    ("cast", "qualify_cast.py", 272, "bb0ead748315aea5420cb77e5e47fcc22d62dd0a74b98a812561fb9781ca3e66"),
    ("rankn_no_grad", "qualify_rankn_no_grad.py", 280, "27edc30cd4068b2053b804da3b09a2765a7e6e092978ea803903037329d2df90"),
    ("contract", "qualify_contract.py", 4, "5818024c9adcd444641970370ebaf8b89123b247eea104155b633bf4967e3066"),
    ("independent", "qualify_review.py", 48, "002d81d9d47fbbc01057472048737f040ce8701b6dbba6b1ad31115c8d761817"),
)


def require(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def members(directory):
    paths = sorted(directory.rglob("*"))
    require(not directory.is_symlink() and not any(p.is_symlink() for p in paths),
            "regular complete assembly tree")
    return {p.relative_to(directory).as_posix(): pin(p.read_bytes())
            for p in paths if p.is_file()}


def complete_assembly(assembly):
    return {key: members(assembly / directory) for key, directory in (
        ("source82", "source82"), ("client14", "client14"),
        ("canonical_client14", "canonical-client14"))}


def result_totals(result):
    passed = result.get("passed")
    failed = result.get("failed")
    require(isinstance(passed, int) and not isinstance(passed, bool), "integer passed count")
    require(isinstance(failed, int) and not isinstance(failed, bool), "integer failed count")
    count = result.get("cases")
    require(isinstance(count, int) and not isinstance(count, bool), "integer case count")
    require(count == passed + failed, "consistent case totals")
    rows = result.get("observations")
    require(isinstance(rows, list) and len(rows) == count, "complete case observations")
    require(sum(row.get("passed") is True for row in rows) == passed, "observed positive total")
    require(sum(row.get("passed") is False for row in rows) == failed, "observed negative total")
    return count, passed, failed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assembly", type=Path, required=True)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--client", choices=("matching", "canonical"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--composition-package", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    composition = args.composition_package.resolve()
    root = composition.parents[2]
    package = root / "tools/current_runtime/current96_public_cast_autograd_r48_v1"
    assembly = args.assembly.resolve()
    native = args.native.resolve()
    out = args.output.resolve()
    require(not out.exists(), "fresh qualification output")
    require(assembly != out and assembly not in out.parents and out not in assembly.parents,
            "qualification output disjoint from complete assembly")
    spec_raw = (composition / "SPEC.json").read_bytes()
    spec = json.loads(spec_raw)
    apply_identity = pin((composition / "apply.py").read_bytes())
    assembly_index_raw = (assembly / "ASSEMBLED_FILES.json").read_bytes()
    assembly_index = json.loads(assembly_index_raw)
    before = complete_assembly(assembly)
    require([len(before[k]) for k in ("source82", "client14", "canonical_client14")] == [82, 14, 14],
            "complete 110-file assembly")
    require(before == spec["after"], "complete final composition identities")
    require(all(before[k] == assembly_index[k] for k in before), "complete assembly index identities")
    native_identity = pin(native.read_bytes())
    require(native_identity == spec["native_after"], "exact composed native identity")
    cold_file = native.parent / "build.json"
    cold_raw = cold_file.read_bytes()
    cold = json.loads(cold_raw)
    require(cold["status"] == "PASS_NATIVE_BUILD_ONLY" and cold["link_exit"] == 0,
            "complete successful native cold build required")
    group = "client14" if args.client == "matching" else "canonical_client14"
    directory = "client14" if args.client == "matching" else "canonical-client14"
    client = assembly / directory
    checker = root / "tools/current_runtime/native_build_binding_r48.py"
    checker_identity = pin(checker.read_bytes())
    loader = importlib.util.spec_from_file_location("cast_unit_binding", checker)
    module = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(module)
    binding = module.check_unit_binding(assembly, native)
    require(binding["cold_report"] == pin(cold_raw), "complete observed cold report identity")
    out.mkdir(parents=True)
    (out / "UNIT_BINDING.json").write_bytes(encode(binding))
    runs = []
    for name, filename, expected, expected_sha in GATES:
        qualifier = package / filename
        qualifier_identity = pin(qualifier.read_bytes())
        require(qualifier_identity["sha256"] == expected_sha, "published qualifier identity: " + filename)
        command = [sys.executable, "-I", "-S", "-B", str(qualifier),
                   "--native", str(native), "--client", str(client), "--output", str(out / name)]
        process = subprocess.run(command, cwd=root, capture_output=True)
        (out / (name + ".stdout")).write_bytes(process.stdout)
        (out / (name + ".stderr")).write_bytes(process.stderr)
        require(pin(qualifier.read_bytes()) == qualifier_identity, "qualifier unchanged during execution")
        result_file = out / name / "RESULT.json"
        require(result_file.is_file(), "native gate emitted RESULT.json: " + name)
        raw = result_file.read_bytes()
        result = json.loads(raw)
        require(result["native"] == str(native) and result["native_sha256"] == native_identity["sha256"],
                "executed native report identity")
        require(result["client"] == str(client), "executed final client report identity")
        require(result["native_executed"] is True and result["torch_executed"] is False,
                "native-only gate report")
        cases, passed, failed = result_totals(result)
        runs.append({"name": name, "qualifier": filename, "qualifier_identity": qualifier_identity,
                     "result_identity": pin(raw), "expected_cases": expected, "cases": cases,
                     "passed": passed, "failed": failed, "exit_code": process.returncode,
                     "command": command})
        require(process.returncode == 0 and cases == expected and passed == expected and failed == 0,
                "complete native gate passed: " + name)
    require(complete_assembly(assembly) == before, "all 110 assembly files unchanged")
    require(pin(native.read_bytes()) == native_identity, "native unchanged")
    require(cold_file.read_bytes() == cold_raw, "cold report unchanged")
    require((composition / "SPEC.json").read_bytes() == spec_raw, "composition specification unchanged")
    require(pin((composition / "apply.py").read_bytes()) == apply_identity, "composition apply unchanged")
    require((assembly / "ASSEMBLED_FILES.json").read_bytes() == assembly_index_raw, "assembly index unchanged")
    require(pin(checker.read_bytes()) == checker_identity, "unit binding checker unchanged")
    total = sum(run["cases"] for run in runs)
    require(total == 604, "complete four-gate suite")
    authority = {
        "schema": "heptatorch.final-composed-cast-qualification.r48.v2",
        "status": "PASS", "client": args.client, "cases": total,
        "passed": sum(run["passed"] for run in runs), "failed": sum(run["failed"] for run in runs),
        "native_executed": True, "native_path": str(native), "native": native_identity,
        "native_unchanged": True, "assembly_root": str(assembly), "client_root": str(client),
        "cold_report": pin(cold_raw),
        "client_files": before[group], "all_final_assembly_files_unchanged": True,
        "assembly_index": pin(assembly_index_raw), "composition_spec": pin(spec_raw),
        "composition_apply": apply_identity, "unit_binding_checker": checker_identity,
        "unit_binding_identity": pin((out / "UNIT_BINDING.json").read_bytes()),
        "runner": pin(Path(__file__).read_bytes()), "runs": runs,
        "cast_only_results_reused": False, "lost_executor_results_reused": False,
        "torch_executed": False, "full_PyTorch_qualification": False,
    }
    (out / "ACTUAL_AUTHORITY.json").write_bytes(encode(authority))
    print(json.dumps({"status": "PASS", "client": args.client, "cases": total, "failed": 0}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
