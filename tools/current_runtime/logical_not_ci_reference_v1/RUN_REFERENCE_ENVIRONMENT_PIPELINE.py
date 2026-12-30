#!/usr/bin/env python3
"""Execute the complete independent Linux prefix and fixed11 environment CI route."""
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
    "BUILD_OFFICIAL_CPYTHON_PREFIX.py": (20155, "95a8bcb9bc8c71b8840e23c42ff1cb5eaedfa151dd800538a75cacd5911790b6"),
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
    parser.add_argument("--controls", type=Path, required=True)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--attempt", required=True)
    args = parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated assertion-enabled CI orchestration")
    need(re.fullmatch(r"[0-9a-f]{40}", args.head)
         and re.fullmatch(r"[1-9][0-9]*", args.run_id)
         and re.fullmatch(r"[1-9][0-9]*", args.attempt), "explicit immutable CI invocation")
    repo, controls, checkpoint = map(lambda p: Path(os.path.abspath(p)),
                                    (args.repo, args.controls, args.checkpoint))
    work = Path(os.path.abspath(args.output))
    need(repo.resolve(strict=True) == repo and controls.resolve(strict=True) == controls
         and checkpoint.resolve(strict=True) == checkpoint and repo in controls.parents
         and repo in checkpoint.parents, "all controls and checkpoint are in the fixed checkout")
    need(not work.exists() and work.parent.resolve(strict=True) == work.parent
         and repo != work and repo not in work.parents and work not in repo.parents,
         "one fresh CI work root outside the checkout")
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
        need(original == raw, "complete committed CI source: " + relative)
        if path.suffix == ".py":
            ast.parse(raw, filename=str(path))
            compile(raw, str(path), "exec", dont_inherit=True)
        return raw
    committed(Path(__file__).resolve(strict=True))
    for name, expected in CONTROLS.items():
        committed(controls / name, expected)
    old = {}
    for name, (relative, size, digest) in ORIGINAL.items():
        old[name] = repo / relative
        committed(old[name], (size, digest))
    owner = pwd.getpwuid(os.geteuid()).pw_name
    python = str(Path(sys.executable).resolve(strict=True))
    work.mkdir(mode=0o700, exist_ok=False)
    report = {"schema": "heptatorch.logical-not.independent-environment-pipeline.v1",
              "status": "FAIL", "head": args.head, "run_id": args.run_id,
              "attempt": args.attempt, "actual_argv": list(sys.orig_argv), "launchers": [],
              "source_populations": {"original": 731, "additional": 244, "total": 975},
              "reference_qualification": None, "native_qualification": None,
              "H_original_qualification_inherited": False}
    save(work / "START.json", dict(report))
    start, failure = time.monotonic(), None
    try:
        bank = work / "source-bank"
        command = [python, "-I", "-S", "-B", str(controls / "RESTORE_PORTABLE_975_INPUTS.py"),
                   "--repo", str(repo), "--checkpoint", str(checkpoint), "--output", str(bank)]
        invoke(work, "source-bank", "bank", args.run_id, args.attempt, command, repo,
               owner, 268435456, 35, report)
        bank_result, bank_row = read_result(bank, "PASS_EXACT123_INDEPENDENT_SOURCE_BANK_ONLY")
        need(bank_result["all_target_files"] == 123 and bank_result["original_reference_AST"] == 71
             and bank_result["all_complete_input_versions_unchanged"] is True,
             "actual complete immutable source bank")
        report["source_bank"] = bank_row
        namespaces = work / "namespace"
        command = [python, "-I", "-S", "-B", str(controls / "CHECK_RESTORED_975_NAMESPACES.py"),
                   "--repository", str(bank / "reference-inputs/repository"),
                   "--checkpoint", str(bank / "checkpoint/source"),
                   "--original-cases", str(bank / "reference-inputs/ORIGINAL731_FIXED_INPUT.json"),
                   "--additional-cases", str(bank / "reference-inputs/ADDITIONAL244_PROJECTED_INPUT.json"),
                   "--output", str(namespaces)]
        invoke(work, "namespace", "namespace", args.run_id, args.attempt, command, repo,
               owner, 268435456, 35, report)
        namespace_result, namespace_row = read_result(namespaces, "PASS_COMPLETE975_SOURCE_AND_NAMESPACE_REPLAY_ONLY")
        report["namespace"] = namespace_row
        prefix_build = work / "official-python"
        prefix_unit = "heptatorch-reference-python-" + args.run_id + "-" + args.attempt
        command = [python, "-I", "-S", "-B", str(controls / "BUILD_OFFICIAL_CPYTHON_PREFIX.py"),
                   "--repo", str(repo), "--head", args.head, "--unit", prefix_unit,
                   "--driver", str(controls / "RUN_INDEPENDENT_ENVIRONMENT_CI.py"),
                   "--observer", str(controls / "OBSERVE_INDEPENDENT_LINUX_PYTHON.py"),
                   "--original-controller", str(old["controller"]), "--original-smoke", str(old["smoke"]),
                   "--output", str(prefix_build)]
        invoke(work, "official-python", "python", args.run_id, args.attempt, command, repo,
               owner, 4294967296, 610, report)
        prefix_result, prefix_row = read_result(prefix_build, "PASS_INDEPENDENT_OFFICIAL_CPYTHON_PREFIX_ONLY")
        need(prefix_result["actual_processes"] == 4
             and prefix_result["all_original_source_members_unchanged"] is True
             and prefix_result["all_committed_controls_and_actual_tools_unchanged"] is True
             and prefix_result["complete_source_prefix_observed"] is True,
             "genuine complete official source build before environment binding")
        report["official_prefix"] = prefix_row
        observation_path = Path(prefix_result["observation_report"]["path"])
        observation_row = {k: prefix_result["observation_report"][k] for k in ("path", "bytes", "sha256")}
        need(observation_path == prefix_build / "observation/REPORT.json",
             "actual source-builder observer output")
        observation_raw = whole(observation_path, (observation_row["bytes"], observation_row["sha256"]))
        observation = json.loads(observation_raw)
        need(observation["actual_executable"] == prefix_result["prefix_python"]["path"],
             "the observed prefix is the newly compiled official interpreter")
        binding = work / "environment-binding"
        command = [python, "-I", "-S", "-B", str(controls / "BIND_INDEPENDENT_LINUX_ENVIRONMENT.py")]
        factory_inputs = dict(old)
        factory_inputs.update(observer=controls / "OBSERVE_INDEPENDENT_LINUX_PYTHON.py",
            source_restorer=controls / "RESTORE_PORTABLE_975_INPUTS.py",
            namespace_checker=controls / "CHECK_RESTORED_975_NAMESPACES.py")
        for name, path in factory_inputs.items():
            command += ["--" + name.replace("_", "-"), str(path)]
        for name, row in (("observation", observation_row), ("source-bank", bank_row), ("namespace", namespace_row)):
            command += ["--" + name + "-report", row["path"],
                        "--" + name + "-bytes", str(row["bytes"]),
                        "--" + name + "-sha256", row["sha256"]]
        command += ["--environment-output", str(work / "environment"), "--output", str(binding)]
        invoke(work, "environment-binding", "binding", args.run_id, args.attempt, command, repo,
               owner, 268435456, 35, report)
        binding_result, binding_row = read_result(binding, "PASS_PURE_INDEPENDENT_LINUX_ENVIRONMENT_BINDING_ONLY")
        need(binding_result["output_files"] == 8 and binding_result["metadata_negatives"] == 15
             and binding_result["all_whole_forward_inverse_relations"] is True,
             "real pure factory completed all eight outputs and original refusal controls")
        report["environment_binding"] = binding_row
        environment_stage = work / "environment-stage"
        unit = "heptatorch-reference-environment-" + args.run_id + "-" + args.attempt
        command = [python, "-I", "-S", "-B", str(controls / "RUN_INDEPENDENT_ENVIRONMENT_CI.py"),
                   "--unit", unit, "--repo", str(repo), "--head", args.head,
                   "--output", str(environment_stage),
                   "--binding-factory", str(controls / "BIND_INDEPENDENT_LINUX_ENVIRONMENT.py"),
                   "--binding-report", binding_row["path"],
                   "--binding-report-bytes", str(binding_row["bytes"]),
                   "--binding-report-sha256", binding_row["sha256"]]
        invoke(work, "environment", "environment", args.run_id, args.attempt, command, repo,
               owner, 4294967296, 610, report)
        environment_result, environment_row = read_result(
            environment_stage, "PASS_INDEPENDENT_REFERENCE_ENVIRONMENT_ONLY")
        actual_environment = environment_result["environment_result"]
        need(actual_environment["source_python"] == prefix_result["prefix_python"]
             and actual_environment["observed_pip_version"] == prefix_result["observed_pip_version"]
             and environment_result["preparation"]["actual_binding_report"] == binding_row,
             "actual fresh source build, original observer, pure binding and pip execution agree")
        need(environment_result["process"]["stdin_consumed_complete"] is True
             and environment_result["process"]["stdin_complete_bytes_unchanged"] is True
             and environment_result["process"]["all_child_processes_terminated"] is True
             and environment_result["all_watched_inputs_unchanged"] is True,
             "whole genuine stdin, complete process termination and all final reads")
        report["environment_stage"] = environment_row
        report["actual_environment_report"] = {
            "path": str(work / "environment/REPORT.json"),
            **identity(whole(work / "environment/REPORT.json"))}
        for path, row in list(WATCH.items()):
            raw = whole(Path(path), (row["bytes"], row["sha256"]))
            need(WATCH[path] == row, "all complete orchestrator inputs and actual results unchanged")
        report.update(status="PASS_INDEPENDENT_PREFIX_AND_FIXED11_ENVIRONMENT_ONLY",
                      all_complete_inputs_unchanged=True, complete_input_rows=list(WATCH.values()),
                      actual_environment_source_python=prefix_result["prefix_python"],
                      actual_environment_python=actual_environment["python"],
                      actual_reference_collection_still_required=True,
                      actual_native_comparison_still_required=True)
    except BaseException:
        failure = traceback.format_exc()
        report["status"] = "FAIL"
        report["error"] = failure
    report["elapsed_seconds"] = time.monotonic() - start
    row = save(work / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "report": row,
                      "reference_qualification": None, "native_qualification": None}, sort_keys=True), flush=True)
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0

if __name__ == "__main__":
    raise SystemExit(main())
