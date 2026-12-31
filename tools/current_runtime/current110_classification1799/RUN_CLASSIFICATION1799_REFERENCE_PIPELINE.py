#!/usr/bin/env python3
"""Run the unchanged731 plus1068 three-classifier captures after the actual independent CI environment."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import stat
import subprocess
import sys
import time
import traceback

CONTROLS = {
    "RESTORE_PORTABLE_975_INPUTS.py": (11035, "a965302782ea85ab01d5a8ed1ea45e09ff213f23e48faf13138882388e8f04aa"),
    "CHECK_RESTORED_975_NAMESPACES.py": (13492, "33c06973fffc9025bf8ee61257bf3332369f558ffb65da156d5a2e240e7802ba"),
    "OBSERVE_INDEPENDENT_LINUX_PYTHON.py": (13407, "f7cb098f2f028d600986e67e25ffc65679d8f993a35fc0cbbdb19021d1ee7112"),
    "BIND_INDEPENDENT_LINUX_ENVIRONMENT.py": (37210, "30e4e6e7b97f2a39932e06d5a51e8f98ccf8543e517254fd0c31ff65b260b2d3"),
    "RUN_INDEPENDENT_ENVIRONMENT_CI.py": (27635, "779c9e464bcd7d26d643a5d91c0ab522e527def587c985ddedc02756fb2de7a8"),
    "BUILD_OFFICIAL_CPYTHON_PREFIX.py": (27298, "f8f5867db56c5c94f266f4dfffec54c1f184c09cd3dbc780030780bfdae46e67"),
}
ORIGINAL = {
    "controller": ("tools/current_runtime/r54_smallint_reference_environment_v3/prepared/FRESH_REFERENCE_ENVIRONMENT.py",
                   39519, "3b7e2def4dc4e97ab9f227a7edccbed84d542abd5928a380c055f8556aa96a05"),
    "request": ("tools/current_runtime/r54_smallint_reference_environment_v3/prepared/REQUEST.json",
                49439, "238b226f43375f8788d453415b0c13f3dab52c8ba513ba6cb008491040ffe4c7"),
    "smoke": ("tools/current_runtime/r54_smallint_reference_environment_v3/prepared/STDLIB_ONLY_SMOKE.py",
              3292, "d48f328a9bd976cec038f9b1aa273a49979fcc8a1b1350203170bdee44a8c1d3"),
    "downloads": ("tools/current_runtime/r54_smallint_reference_environment_v1/prepared/ORIGINAL_DOWNLOADS.json",
                  9971, "09659de0579c007bd2876f6daa133e8f1103fe51690f3357f3f99b6f4352dea0"),
    "historical_request": ("tools/current_runtime/r54_smallint_reference_environment_v1/prepared/ORIGINAL_ENVIRONMENT_REQUEST.json",
                          4905, "4632056396ff126962ff1102ee476285b26770c2bd09cb10bb0a64c47bc9fbfb"),
    "historical_installation": ("tools/current_runtime/r54_smallint_reference_environment_v1/prepared/ACTUAL_COMPARISON_INSTALLATION.json",
                               39555, "3aa2765279da59561c3e91f1ad9a7e1ba412130b3de38a38e5641c866e9312bc"),
}
REFERENCE_CONTROLS = {
    "BIND_CLASSIFICATION1799_REFERENCES.py": (48003, 'aeda95f8abc5aa67d85e87a4f999e4f5b810a14f2b4851536fdff0fe500d600c'),
    "RUN_CLASSIFICATION_REFERENCE_CI.py": (33649, '1c1438b5fb7bdb3d8d5fea910af42180f4322f2ea14de87cf127847ab922a3f7'),
    "ORIGINAL_ENVIRONMENT_PROOF_BINDER.py": (88457, "e05da08d1ec69af0b33eb23a1f3f0b7c8769769b459a54fb570091795fae8b49"),
}
ENVIRONMENT_PIPELINE_PIN = (18686, "12b4db3ccbae093501381552d3990b9cab48638e39ab41e2a7514e8af7745985")
WATCH = {}

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def whole(path, expected=None):
    path = Path(os.path.abspath(path))
    need(path.resolve(strict=True) == path, "physical whole CI input")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size <= 16777216,
         "bounded complete ordinary CI metadata")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    version = [getattr(before, name) for name in fields]
    need(version == [getattr(after, name) for name in fields] and len(raw) == before.st_size,
         "whole CI input remains unchanged")
    if expected is not None:
        need((len(raw), identity(raw)["sha256"]) == expected, "complete expected CI input")
    row = {"path": str(path), **identity(raw), "version": version}
    prior = WATCH.get(str(path))
    need(prior is None or prior == row, "one actual immutable CI metadata identity")
    WATCH[str(path)] = row
    return raw

def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "complete CI output readback")
    return {"path": str(path), **identity(raw)}

def read_result(root, status):
    path = root / "REPORT.json"
    raw = whole(path)
    result = json.loads(raw)
    need(result["status"] == status, "actual complete stage result: " + status)
    return result, {"path": str(path), **identity(raw)}

def invoke(work, label, family, run_id, attempt, command, cwd, owner, memory, wall, report):
    directory = work / ("launcher-" + label)
    directory.mkdir(mode=0o700, exist_ok=False)
    unit = "heptatorch-reference-" + family + "-" + run_id + "-" + attempt
    argv = ["/usr/bin/sudo", "-n", "/usr/bin/systemd-run", "--quiet", "--wait", "--pipe", "--collect",
            "--service-type=exec", "--unit=" + unit,
            "--property=User=" + owner, "--property=MemoryMax=" + str(memory),
            "--property=RuntimeMaxSec=" + str(wall) + "s", "--property=Nice=19",
            "--property=KillMode=control-group", "--property=WorkingDirectory=" + str(cwd),
            "--", *command]
    started = time.monotonic()
    save(directory / "EXECUTION_ARGS.json",
         {"argv": argv, "stage_service": unit, "service_RuntimeMax_seconds": wall,
          "caller_observation_timeout_seconds": wall + 10, "aggregate_memory_bytes": memory,
          "nice": 19, "CPUQuota_property": "omitted", "command": command, "cwd": str(cwd)})
    failure, code = None, None
    with (directory / "stdout").open("xb") as stdout, (directory / "stderr").open("xb") as stderr:
        try:
            process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                       cwd=cwd, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
            code = process.wait(timeout=wall + 10)
        except BaseException:
            failure = traceback.format_exc()
            subprocess.run(["/usr/bin/sudo", "-n", "/usr/bin/systemctl", "stop", unit],
                           stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=10, check=False)
            if "process" in locals() and process.poll() is None:
                process.kill()
                process.wait(timeout=5)
        stdout.flush()
        stderr.flush()
        os.fsync(stdout.fileno())
        os.fsync(stderr.fileno())
    record = {"argv": argv, "exit_code": code, "failure": failure,
              "elapsed_seconds": time.monotonic() - started, "unit": unit,
              "service_RuntimeMax_seconds": wall, "caller_observation_timeout_seconds": wall + 10,
              "stdout": {"path": str(directory / "stdout"), **identity(whole(directory / "stdout"))},
              "stderr": {"path": str(directory / "stderr"), **identity(whole(directory / "stderr"))},
              "stdout_EOF": True, "stderr_EOF": True,
              "CI_service_execution_qualification": None}
    row = save(directory / "PROCESS.json", record)
    report["launchers"].append(row)
    need(failure is None and code == 0, "genuine bounded CI stage completed: " + label)
    return unit

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--environment-controls", type=Path, required=True)
    parser.add_argument("--reference-controls", type=Path, required=True)
    parser.add_argument("--classification-bank", type=Path, required=True)
    parser.add_argument("--environment-report", type=Path, required=True)
    parser.add_argument("--environment-bytes", type=int, required=True)
    parser.add_argument("--environment-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--attempt", required=True)
    args = parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated assertion-enabled actual reference orchestration")
    need(re.fullmatch(r"[0-9a-f]{40}", args.head)
         and re.fullmatch(r"[1-9][0-9]*", args.run_id)
         and re.fullmatch(r"[1-9][0-9]*", args.attempt), "explicit immutable CI invocation")
    repo, environment_controls, controls = map(lambda p: Path(os.path.abspath(p)),
        (args.repo, args.environment_controls, args.reference_controls))
    work = Path(os.path.abspath(args.output))
    environment_report = Path(os.path.abspath(args.environment_report))
    need(all(p.resolve(strict=True) == p for p in (repo, environment_controls, controls, environment_report))
         and repo in environment_controls.parents and repo in controls.parents,
         "complete frozen controls in one fixed checkout and physical actual environment report")
    need(not work.exists() and not work.is_symlink()
         and work.parent.resolve(strict=True) == work.parent
         and repo != work and repo not in work.parents and work not in repo.parents
         and environment_report.parent != work and work not in environment_report.parents,
         "one create-only actual reference work root, distinct from source and environment outputs")
    actual_head = subprocess.check_output(["/usr/bin/git", "-C", str(repo), "rev-parse", "HEAD"],
        timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"}).decode().strip()
    need(actual_head == args.head, "actual immutable checkout")
    def committed(path, expected=None):
        raw = whole(path, expected)
        relative = path.relative_to(repo).as_posix()
        original = subprocess.check_output(
            ["/usr/bin/git", "--no-replace-objects", "-C", str(repo),
             "cat-file", "blob", args.head + ":" + relative],
            timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
        need(original == raw, "whole committed original reference control: " + relative)
        if path.suffix == ".py":
            ast.parse(raw, filename=str(path))
            compile(raw, str(path), "exec", dont_inherit=True)
        return raw
    committed(Path(__file__).resolve(strict=True))
    for name, expected in CONTROLS.items():
        committed(environment_controls / name, expected)
    committed(environment_controls / "RUN_REFERENCE_ENVIRONMENT_PIPELINE.py", ENVIRONMENT_PIPELINE_PIN)
    for name, expected in REFERENCE_CONTROLS.items():
        committed(controls / name, expected)
    environment_raw = whole(environment_report, (args.environment_bytes, args.environment_sha256))
    environment = json.loads(environment_raw)
    need(environment["schema"] == "heptatorch.logical-not.independent-environment-pipeline.v1"
         and environment["status"] == "PASS_INDEPENDENT_PREFIX_AND_FIXED11_ENVIRONMENT_ONLY"
         and environment["head"] == args.head and environment["run_id"] == args.run_id
         and environment["attempt"] == args.attempt
         and environment["source_populations"] == {"original": 731, "additional": 244, "total": 975}
         and environment["reference_qualification"] is None and environment["native_qualification"] is None
         and environment["H_original_qualification_inherited"] is False,
         "this actual independent job completed the entire new environment before both real captures")
    owner = pwd.getpwuid(os.geteuid()).pw_name
    python = str(Path(sys.executable).resolve(strict=True))
    work.mkdir(mode=0o700, exist_ok=False)
    report = {"schema": "heptatorch.classification1799.complete-reference-pipeline.v1",
              "status": "FAIL", "head": args.head, "run_id": args.run_id,
              "attempt": args.attempt, "actual_argv": list(sys.orig_argv), "launchers": [],
              "actual_environment_pipeline": {"path": str(environment_report), **identity(environment_raw)},
              "source_populations": {"original": 731, "additional": 1068, "total": 1799},
              "source_calls": {"original": 2193, "additional": 3204, "total": 5397},
              "reference_qualification": None, "native_qualification": None,
              "H_original_qualification_inherited": False, "native_executed": False}
    save(work / "START.json", dict(report))
    start, failure = time.monotonic(), None
    try:
        binding = work / "reference-binding"
        factory = controls / "BIND_CLASSIFICATION1799_REFERENCES.py"
        command = [python, "-I", "-S", "-B", str(factory),
                   "--pipeline-report", str(environment_report),
                   "--pipeline-bytes", str(args.environment_bytes),
                   "--pipeline-sha256", args.environment_sha256,
                   "--original-binder", str(controls / "ORIGINAL_ENVIRONMENT_PROOF_BINDER.py"),
                   "--environment-factory", str(environment_controls / "BIND_INDEPENDENT_LINUX_ENVIRONMENT.py"),
                   "--classification-bank", str(args.classification_bank.resolve(strict=True)),
                   "--output", str(binding)]
        invoke(work, "reference-binding", "references-binding", args.run_id, args.attempt,
               command, repo, owner, 2147483648, 95, report)
        preparation, preparation_row = read_result(binding, "PASS_INDEPENDENT_REFERENCE_BINDING_ONLY")
        need(preparation["output_files"] == 102 and preparation["source_files"] == 92
             and preparation["Python_AST_files"] == 73 and preparation["source_identity_changes"] == 0
             and preparation["other_complete_source_files_unchanged"] == 92
             and preparation["original_cases"] == 731 and preparation["additional_cases"] == 1068
             and preparation["total_cases"] == 1799
             and preparation["focused_metadata_negatives"] == 24 and preparation["marker_state_negative"] == 1
             and preparation["all_complete_forward_inverse_relations"] is True
             and preparation["all_complete_input_identities_unchanged"] is True
             and preparation["reference_qualification"] is None and preparation["native_qualification"] is None,
             "actual complete new environment/source/request binding before execution")
        report["reference_binding"] = preparation_row
        actual = {}
        for role, count in (("original731", 731), ("additional1068", 1068)):
            output = work / ("stage-" + role)
            unit = "heptatorch-reference-" + role + "-" + args.run_id + "-" + args.attempt
            command = [python, "-I", "-S", "-B", str(controls / "RUN_CLASSIFICATION_REFERENCE_CI.py"),
                       "--repo", str(repo), "--head", args.head, "--unit", unit,
                       "--factory", str(factory), "--binding-report", preparation_row["path"],
                       "--binding-report-bytes", str(preparation_row["bytes"]),
                       "--binding-report-sha256", preparation_row["sha256"],
                       "--role", role, "--output", str(output)]
            invoke(work, role, role, args.run_id, args.attempt, command, repo,
                   owner, 4294967296, 610, report)
            result, row = read_result(output, "PASS_COMPLETE_" + role.upper() + "_INDEPENDENT_TORCH_REFERENCE")
            need(result["head"] == args.head and result["role"] == role
                 and result["cases"] == count and result["calls"] == 3 * count and result["error_calls"] == 0
                 and result["preparation"]["actual_binding_report"] == preparation_row
                 and result["complete_original_reader_replayed_twice"] is True
                 and result["all_complete_input_bytes_and_versions_unchanged"] is True
                 and result["original_inner_timeout_seconds"] == 600
                 and result["original_supervisor_timeout_seconds"] == 610
                 and result["original_output_cap_bytes"] == 12582912
                 and result["original_free_floor_bytes"] == 402653184
                 and result["original_MemAvailable_floor_bytes"] == 2147483648
                 and result["genuine_new_Torch_execution"] is True
                 and result["historical_H_qualification_inherited"] is False
                 and result["native_executed"] is False and result["native_qualification"] is None,
                 "actual whole original numerical population and all original resource/readback gates")
            actual[role] = {"stage_report": row, "reference_report": result["reference_report"],
                            "complete_reference_readback": result["complete_reference_readback"],
                            "cases": count, "calls": 3 * count}
            report["actual_references"] = dict(actual)
        need(set(actual) == {"original731", "additional1068"}
             and sum(r["cases"] for r in actual.values()) == 1799 and sum(r["calls"] for r in actual.values()) == 5397, "both complete actual populations")
        for path, row in list(WATCH.items()):
            whole(Path(path), (row["bytes"], row["sha256"]))
            need(WATCH[path] == row, "all complete pipeline inputs and actual results remain unchanged")
        report.update(status="PASS_COMPLETE1799_GENUINE_INDEPENDENT_TORCH_REFERENCES",
                      actual_references=actual, cases=1799, calls=5397, error_calls=0,
                      all_complete_inputs_unchanged=True, complete_input_rows=list(WATCH.values()),
                      both_genuine_reference_populations_executed=True,
                      complete_native_comparison_still_required=True)
    except BaseException:
        failure = traceback.format_exc()
        report["error"] = failure
    report["elapsed_seconds"] = time.monotonic() - start
    row = save(work / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "report": row,
                      "native_qualification": None}, sort_keys=True), flush=True)
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0
if __name__ == "__main__":
    raise SystemExit(main())
