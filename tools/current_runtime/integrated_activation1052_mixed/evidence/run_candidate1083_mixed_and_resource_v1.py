#!/usr/bin/env python3
"""One final1083 run: original case804 metadata, original1092, real OOM and complete pure replays."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[4]
BASE = ROOT.parent
ADAPTER_SHA = "9b5f6f6a8e469905faa0e748852240bb53871d0cd814b18083a5f4102a8d1013"
RESOURCE_INPUTS = {
    "qualify.py": "fe88afb8ebcd6b5f52e18bebc99bff5bcd86b6ce2784fa63b037d5ae80fd2e00",
    "read_record.py": "5ce0da0c8e41044508877576847e925fd34c0594894cf4566369fc7e38e189a2",
    "resource_gate.py": "20ecc67c4a1fe51b648e2645aad6908ee98a9f78c9d73df7d52fb14fe9335969",
    "seal.py": "067ee4d20f58d141dd1b8c59062e6216127861b61575abde84f41c4484014296",
    "source-derivation.json": "69897a67e98da46a2c774d10408d54d8fac3e9242c6b02c7455f754482615d24"
}
METADATA_INPUTS = {
    "metadata_gate.py": "622f7d08449337f8d134afa96860d51233947dc47122e8be029c019cee3686a4",
    "qualify.py": "5436e507e114ec91ce014283100889c3ca835d18741fe073f55fedfdc21f878e",
    "read_record.py": "ac3e1319cc06c2000c38b553b74dc5e9d5f65743dc9fb5bc1f2bb0c025a427ac",
    "seal.py": "052ab2d0f535cf5a1233c46b4b4190606b1c12bc95be70120fd266f87704ee93",
    "source-derivation.json": "330a4f57da973bd1ba6ce5d75c17e819e5ffdbc28fd6771e4860f5f6e5f7bace"
}
def need(value, message):
    if not value:
        raise AssertionError(message)
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def dump(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
def main():
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and "torch" not in sys.modules and Path.cwd().resolve() == ROOT,
         "isolated source-only CPython3.12 coordinator in the exact repository")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate-directory", "build", "second-build", "mixed-directory", "output"):
        parser.add_argument("--" + name, type=lambda x: Path(x).absolute(), required=True)
    for name in ("source-sha256", "native-sha256", "project-sha256", "contract-sha256",
                 "first-build-sha256", "second-build-sha256", "expected-coordinator-sha256"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--functions", type=int, required=True)
    args = parser.parse_args()
    this = Path(__file__).read_bytes()
    need(sha(this) == args.expected_coordinator_sha256, "external predeclared complete coordinator identity")
    for key, value in vars(args).items():
        if key.endswith("_sha256"):
            need(re.fullmatch("[0-9a-f]{64}", value) is not None, "complete external SHA")
    need(args.functions == 1083 and args.candidate_directory == ROOT / "tools/current_runtime/integrated_activation1083",
         "explicit actual candidate function count and canonical source directory")
    for path in (args.candidate_directory, args.build, args.second_build):
        need(path.resolve(strict=True) == path and path.is_dir(), "actual canonical candidate/build directory")
    need(args.mixed_directory.parent == ROOT / "tools/current_runtime"
         and re.fullmatch("integrated_activation1052_mixed_ownership[A-Za-z_0-9]*", args.mixed_directory.name),
         "independent mechanically derived mixed-gate directory")
    need(args.output.resolve() == args.output and not args.output.exists() and not args.mixed_directory.exists(),
         "fresh bounded evidence and derivative directories")
    need(sha((args.candidate_directory / "project.py").read_bytes()) == args.project_sha256
         and sha((args.candidate_directory / "source-contract.json").read_bytes()) == args.contract_sha256,
         "exact final native candidate source inputs")
    for directory, expected in ((args.build, args.first_build_sha256), (args.second_build, args.second_build_sha256)):
        need(sha((directory / "build.json").read_bytes()) == expected, "externally pinned actual cold-build receipt")
        need(sha((directory / "heptatorch").read_bytes()) == args.native_sha256, "both full actual native image identities")
    adapter = ROOT / "tools/current_runtime/integrated_activation1052_mixed/evidence/rebind_candidate1083.py"
    need(sha(adapter.read_bytes()) == ADAPTER_SHA, "frozen complete candidate-identity adapter")
    resource = ROOT / "tools/current_runtime/integrated_activation1083_mixed_resource"
    for name, expected in RESOURCE_INPUTS.items():
        need(sha((resource / name).read_bytes()) == expected, "predeclared added-resource source")
    need(not (resource / "source-contract.json").exists(), "resource candidate is sealed once after original full gate")
    metadata = ROOT / "tools/current_runtime/integrated_activation1083_metadata"
    for name, expected in METADATA_INPUTS.items():
        need(sha((metadata / name).read_bytes()) == expected, "predeclared metadata804 source")
    need(not (metadata / "source-contract.json").exists(), "metadata gate is sealed once before measurement")
    args.output.mkdir(parents=True)
    (args.output / "executed-coordinator.py").write_bytes(this)
    pool = BASE / "oracle-replicas/parallel-v2"
    actual_python = pool / "oracle/bin/python"
    pure_python = pool / "python-base/bin/python3.12"
    lock = pool / "strict-oracle.lock"
    need(actual_python.is_file() and pure_python.is_file(), "dedicated actual oracle and pure coordinator")
    env = dict(os.environ, ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    records = []
    input_record = {key: str(value) if isinstance(value, Path) else value for key, value in vars(args).items()}
    dump(args.output / "declared-inputs.json", input_record)
    def stage(name, argv):
        print(json.dumps(dict(stage=name, status="RUNNING"), sort_keys=True), flush=True)
        dump(args.output / "progress.json", dict(stage=name, status="RUNNING", completed=records))
        start = time.monotonic()
        child = subprocess.Popen(argv, cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = child.communicate()
        (args.output / (name + ".stdout")).write_bytes(stdout)
        (args.output / (name + ".stderr")).write_bytes(stderr)
        record = dict(stage=name, argv=argv, pid=child.pid, exit_code=child.returncode,
            seconds=time.monotonic() - start, stdout_bytes=len(stdout), stderr_bytes=len(stderr),
            stdout_sha256=sha(stdout), stderr_sha256=sha(stderr), stdout_EOF=True, stderr_EOF=True)
        records.append(record)
        dump(args.output / (name + "-process.json"), record)
        dump(args.output / "progress.json", dict(stage=name, status="COMPLETE" if child.returncode == 0 else "FAIL",
                                                completed=records))
        print(json.dumps(record, sort_keys=True), flush=True)
        need(child.returncode == 0, "actual complete stage succeeded: " + name)
    try:
        stage("explicit-identity-derivative", [str(pure_python), "-I", "-S", "-B", str(adapter),
            "--candidate-directory", str(args.candidate_directory), "--source-sha256", args.source_sha256,
            "--native-sha256", args.native_sha256, "--project-sha256", args.project_sha256,
            "--contract-sha256", args.contract_sha256, "--functions", str(args.functions),
            "--output", str(args.mixed_directory)])
        mixed_raw = (args.mixed_directory / "source-contract.json").read_bytes()
        mixed_sha = sha(mixed_raw)
        mixed = json.loads(mixed_raw)
        need(mixed["candidate_source_sha256"] == args.source_sha256
             and mixed["candidate_functions"] == args.functions
             and mixed["candidate_project_sha256"] == args.project_sha256
             and mixed["candidate_contract_sha256"] == args.contract_sha256,
             "complete mechanically derived source identity")
        common = ["--build", str(args.build), "--second-build", str(args.second_build),
            "--expected-first-build-sha256", args.first_build_sha256,
            "--expected-second-build-sha256", args.second_build_sha256,
            "--expected-qualifier-sha256", mixed["inputs"]["qualify.py"],
            "--expected-source-contract-sha256", mixed_sha, "--oracle-lock", str(lock)]
        stage("seal-metadata804-candidate", [str(pure_python), "-I", "-S", "-B", str(metadata / "seal.py"),
            "--mixed-directory", str(args.mixed_directory), "--expected-mixed-contract-sha256", mixed_sha])
        metadata_contract = (metadata / "source-contract.json").read_bytes()
        need(json.loads(metadata_contract)["inputs"] == METADATA_INPUTS, "all metadata gate inputs unchanged before measurement")
        metadata_output = args.output / "metadata804"
        stage("actual-metadata804", [str(actual_python), "-I", "-B", str(metadata / "qualify.py"), *common,
            "--expected-metadata-contract-sha256", sha(metadata_contract), "--output", str(metadata_output)])
        metadata_report = (metadata_output / "report.json").read_bytes()
        need(json.loads(metadata_report)["status"] == "PASS_ACTUAL_CASE804_AND_METADATA_HISTORY_ATOMICITY",
             "actual original804 and all metadata controls passed")
        stage("metadata804-pure-replay", [str(pure_python), "-I", "-S", "-B", str(metadata / "read_record.py"),
            "--directory", str(metadata_output), "--expected-report-sha256", sha(metadata_report),
            "--output", str(args.output / "metadata804-readback")])
        full = args.output / "strict1092"
        stage("original1092", [str(actual_python), "-I", "-B", str(args.mixed_directory / "qualify.py"),
                              *common, "--output", str(full)])
        full_report = (full / "report.json").read_bytes()
        need(json.loads(full_report)["cases"] == 1092, "full actual original1092 report exists")
        stage("original1092-pure-replay", [str(pure_python), "-I", "-S", "-B", str(args.mixed_directory / "read_record.py"),
            "--directory", str(full), "--expected-report-sha256", sha(full_report),
            "--output", str(args.output / "readback1092")])
        stage("seal-added-resource-candidate", [str(pure_python), "-I", "-S", "-B", str(resource / "seal.py"),
            "--mixed-directory", str(args.mixed_directory), "--expected-mixed-contract-sha256", mixed_sha])
        resource_contract = (resource / "source-contract.json").read_bytes()
        need(json.loads(resource_contract)["inputs"] == RESOURCE_INPUTS, "added resource inputs unchanged before measurement")
        resource_output = args.output / "additional-resource"
        stage("actual-additional-resource", [str(actual_python), "-I", "-B", str(resource / "qualify.py"), *common,
            "--expected-resource-contract-sha256", sha(resource_contract), "--output", str(resource_output)])
        resource_report = (resource_output / "report.json").read_bytes()
        stage("additional-resource-pure-replay", [str(pure_python), "-I", "-S", "-B", str(resource / "read_record.py"),
            "--directory", str(resource_output), "--expected-report-sha256", sha(resource_report),
            "--output", str(args.output / "additional-resource-readback")])
        for name, expected in RESOURCE_INPUTS.items():
            need(sha((resource / name).read_bytes()) == expected, "every complete added-resource source unchanged")
        for name, expected in METADATA_INPUTS.items():
            need(sha((metadata / name).read_bytes()) == expected, "every complete metadata source unchanged")
        need(Path(__file__).read_bytes() == this and sha((args.mixed_directory / "source-contract.json").read_bytes()) == mixed_sha,
             "complete coordinator and original mixed source contract remain unchanged")
        report = dict(schema="heptatorch.integrated-ownership-full-mixed-and-resource.v2",
            status="PASS_ACTUAL_ORIGINAL1092_RESOURCE_AND_METADATA_WITH_COMPLETE_PURE_REPLAYS",
            source_sha256=args.source_sha256, native_sha256=args.native_sha256, functions=args.functions,
            mixed_contract_sha256=mixed_sha, original1092_report_sha256=sha(full_report),
            original1092_readback_sha256=sha((args.output / "readback1092/report.json").read_bytes()),
            resource_contract_sha256=sha(resource_contract), resource_report_sha256=sha(resource_report),
            resource_readback_sha256=sha((args.output / "additional-resource-readback/report.json").read_bytes()),
            metadata_contract_sha256=sha(metadata_contract), metadata_report_sha256=sha(metadata_report),
            metadata_readback_sha256=sha((args.output / "metadata804-readback/report.json").read_bytes()),
            original_cases=1092, additional_resource_cases=2, additional_metadata_cases=1,
            metadata_invalid_packets=6, source_inputs_unchanged=True,
            all_stages_actual_exit0_and_both_EOF=True, stages=records, full_pytorch_rewrite_complete=False)
        dump(args.output / "report.json", report)
        print(json.dumps({key: report[key] for key in ("status", "source_sha256", "native_sha256", "functions")}, sort_keys=True), flush=True)
    except BaseException:
        dump(args.output / "failure.json", dict(status="FAIL", traceback=traceback.format_exc(),
             stages=records, original_failed_runs_preserved=True, qualification_transferred=False,
             full_pytorch_rewrite_complete=False))
        raise
if __name__ == "__main__":
    main()
