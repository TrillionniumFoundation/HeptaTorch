#!/usr/bin/env python3
"""Launch the entire original1799-case/5397-call classification population in one bounded live CI service."""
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
import types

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
    "BIND_INDEPENDENT_ORIGINAL975_REFERENCES.py": (48106, "2d099b82d3cd52d3ae76f5d3dea91194358bae675b9012a5348cc081c057cfa1"),
    "RUN_ORIGINAL_REFERENCE_COLLECTION_CI.py": (33231, "c45a7d8671a74809ca63fd761cf95d1625d5f78f0fc546c0f016a906d7760f23"),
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
    unit = "heptatorch-classification1799-" + run_id + "-" + attempt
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
              "stdout_EOF": failure is None and code == 0, "stderr_EOF": failure is None and code == 0,
              "CI_service_execution_qualification": None}
    row = save(directory / "PROCESS.json", record)
    report["launchers"].append(row)
    need(failure is None and code == 0, "genuine bounded CI stage completed: " + label)
    return unit

NATIVE_CONTROLS = {'CI_CLASSIFICATION1799_AUTHORITY.py': {'bytes': 23327, 'sha256': '2a3c7908d5acb39eeb8cdd0e98e9e3ee625ca111bb3f76c7d0fde2e4f207ecd8'}, 'CI_CLASSIFICATION1799_PROVENANCE.py': {'bytes': 17120, 'sha256': '52b7d0687a4f2b770d7ebaab57b5a8f54aefd12f3bfe09139543a68e69acc80d'}, 'CI_ADMISSION.py': {'bytes': 34307, 'sha256': '350e251a7856b08263b61aac5f04041e13a06dae4ee6ee518976f3ce448c76f0'}, 'CURRENT_NATIVE_AUTHORITY.py': {'bytes': 15940, 'sha256': '193e934146d775727adead00866503d836ff595768c609a56dd79811f035e168'}, 'BIND_CI_CLASSIFICATION1799.py': {'bytes': 23795, 'sha256': '9afaf3938ecefbd20c8f608c21cc34216e9ff1c4ea096ed1d2d4bc02f4e7d2e2'}, 'RUN_CI_CLASSIFICATION1799.py': {'bytes': 44976, 'sha256': 'f2c0067420cdfa1aa2f14a4d210fbc939a74be6f14d4ee2c886b6fdb68c90f4b'}, 'BOUNDED_CLASSIFICATION_INVENTORIES.py': {'bytes': 13793, 'sha256': 'cc3ece535f95df61c245cc14f851ad0261681c322f7c9bd339b4224b5d1139da'}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repo", "controls", "reference-report", "native-report", "machine-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("head", "run-id", "attempt", "reference-sha256"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--reference-bytes", type=int, required=True)
    args = parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated assertion-enabled classification1799 orchestration")
    need(re.fullmatch(r"[0-9a-f]{40}", args.head)
         and re.fullmatch(r"[1-9][0-9]*", args.run_id)
         and re.fullmatch(r"[1-9][0-9]*", args.attempt)
         and args.reference_bytes > 0 and re.fullmatch(r"[0-9a-f]{64}", args.reference_sha256),
         "whole actual reference report and exact current checkout/run/attempt remain required")
    repo, controls, reference_path, native_path, machine_path = map(
        lambda p: Path(os.path.abspath(p)),
        (args.repo, args.controls, args.reference_report, args.native_report, args.machine_report))
    work = Path(os.path.abspath(args.output))
    need(all(p.resolve(strict=True) == p for p in (repo, controls, reference_path, native_path, machine_path))
         and repo in controls.parents, "all source and actual stage paths are ordinary and complete")
    base = native_path.parent.parent.parent
    need(base == machine_path.parent.parent.parent
         and base.name == "heptatorch-current110-" + args.run_id + "-" + args.attempt
         and work == base / "classification1799-launch" and not work.exists() and not work.is_symlink()
         and not (base / "classification1799").exists() and work.parent.resolve(strict=True) == work.parent
         and repo not in work.parents and work not in repo.parents,
         "fresh classification1799 launch and service outputs in the same actual65/machine run")
    current = subprocess.check_output(["/usr/bin/git", "-C", str(repo), "rev-parse", "HEAD"],
        timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"}).decode().strip()
    need(current == args.head, "same actual immutable checkout")
    def committed(path, expected=None):
        raw = whole(path, expected)
        relative = path.relative_to(repo).as_posix()
        git = subprocess.check_output(["/usr/bin/git", "--no-replace-objects", "-C", str(repo),
             "cat-file", "blob", args.head + ":" + relative], timeout=10,
             env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
        need(git == raw, "entire committed classification1799 control: " + relative)
        ast.parse(raw, filename=str(path)); compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        return raw
    committed(Path(__file__).resolve(strict=True))
    for name, expected in NATIVE_CONTROLS.items():
        committed(controls / name, (expected["bytes"], expected["sha256"]))
    inventory_path = controls / "BOUNDED_CLASSIFICATION_INVENTORIES.py"
    inventory_pin = NATIVE_CONTROLS[inventory_path.name]
    inventory_raw = committed(inventory_path, (inventory_pin["bytes"], inventory_pin["sha256"]))
    inventory_tools = types.ModuleType("_classification1799_pipeline_inventories")
    inventory_tools.__file__ = str(inventory_path)
    exec(compile(inventory_raw, str(inventory_path), "exec", dont_inherit=True, optimize=0), inventory_tools.__dict__)
    reference_raw = whole(reference_path, (args.reference_bytes, args.reference_sha256))
    reference = json.loads(reference_raw)
    need(reference["schema"] == "heptatorch.classification1799.complete-reference-pipeline.v1"
         and reference["status"] == "PASS_COMPLETE1799_GENUINE_INDEPENDENT_TORCH_REFERENCES"
         and reference["head"] == args.head and reference["run_id"] == args.run_id
         and reference["attempt"] == args.attempt and reference["cases"] == 1799 and reference["calls"] == 5397
         and reference["source_populations"] == {"original": 731, "additional": 1068, "total": 1799}
         and reference["H_original_qualification_inherited"] is False
         and reference["native_executed"] is False and reference["native_qualification"] is None,
         "two genuinely executed complete original references from this live run")
    for path in (native_path, machine_path):
        whole(path)
    owner = pwd.getpwuid(os.geteuid()).pw_name
    python = str(Path(sys.executable).resolve(strict=True))
    work.mkdir(mode=0o700, exist_ok=False)
    report = {"schema": "heptatorch.classification1799.ci-classification1799-pipeline.v1", "status": "FAIL",
              "head": args.head, "run_id": args.run_id, "attempt": args.attempt,
              "actual_argv": list(sys.orig_argv), "launchers": [],
              "reference_pipeline": {"path": str(reference_path), **identity(reference_raw)},
              "source_populations": {"original": 731, "additional": 1068, "total": 1799},
              "native_qualification": None, "historical_H_qualification_inherited": False,
              "full_SOURCE_admission": None, "full_3043_qualification": None,
              "full_pytorch_rewrite_complete": False}
    save(work / "START.json", dict(report))
    started, failure = time.monotonic(), None
    try:
        output = base / "classification1799"
        unit = "heptatorch-classification1799-" + args.run_id + "-" + args.attempt
        command = [python, "-I", "-S", "-B", str(controls / "RUN_CI_CLASSIFICATION1799.py"),
                   "--repo", str(repo), "--head", args.head, "--run-id", args.run_id,
                   "--attempt", args.attempt, "--unit", unit, "--controls", str(controls),
                   "--reference-report", str(reference_path), "--reference-bytes", str(args.reference_bytes),
                   "--reference-sha256", args.reference_sha256, "--native-report", str(native_path),
                   "--machine-report", str(machine_path), "--output", str(output)]
        invoke(work, "classification1799", "classification1799", args.run_id, args.attempt,
               command, repo, owner, 4294967296, 1200, report)
        result, row = read_result(output, "PASS_ORIGINAL731_ADDITIONAL1068_GENUINE_CI_NATIVE_TORCH_COMPARISON")
        need(result["head"] == args.head and result["run_id"] == args.run_id
             and result["attempt"] == args.attempt and result["cases"] == 1799 and result["calls"] == 5397
             and result["error_calls"] == 0 and result["actual_native_execution"] is True
             and result["all_complete_inputs_unchanged"] is True
             and result["all_original_numerical_and_negative_populations"] is True
             and result["original24MiB_resource_test_preserved"] is True
             and result["original120second_frame_timeout_preserved"] is True
             and result["original1200second_aggregate_and4GiB_preserved"] is True
             and result["complete_original_numerical_functions_unchanged"] is True
             and result["complete_original_source_interface_relations_replayed"] is True
             and result["historical_H_qualification_inherited"] is False
             and result["full_SOURCE_admission"] is None and result["full_3043_qualification"] is None,
             "entire actual classification1799 population, original refusals and limits completed")
        for key in ("native_result", "complete_output_readback", "preparation", "complete_original_generic_preflight"):
            item = result[key]
            whole(Path(item["path"]), (item["bytes"], item["sha256"]))
        item = result["complete_output_readback"]
        inventory = inventory_tools.parse(whole(Path(item["path"]), (item["bytes"], item["sha256"])))
        report["complete_inventory_readback"] = inventory_tools.verify_stage(output, result, inventory, whole)
        process = result["process"]
        need(process["exit_code"] == 0 and process["child_reaped"] is True
             and process["stdout_EOF"] is True and process["stderr_EOF"] is True
             and process["all_child_processes_terminated"] is True and process["child_cgroups"] == [],
             "original numerical process, complete streams and whole cgroup terminated")
        for name in ("stdout", "stderr"):
            item = process[name]
            whole(Path(item["path"]), (item["bytes"], item["sha256"]))
        for path, item in list(WATCH.items()):
            whole(Path(path), (item["bytes"], item["sha256"]))
            need(WATCH[path] == item, "all complete native orchestration input versions survive the full run")
        report.update(status="PASS_COMPLETE1799_GENUINE_CI_NATIVE_TORCH_COMPARISON",
                      actual_native_stage=row, native_result=result["native_result"],
                      complete_output_readback=result["complete_output_readback"],
                      cases=1799, calls=5397, error_calls=0,
                      all_complete_inputs_unchanged=True, all_original_numerical_controls_preserved=True)
    except BaseException:
        failure = traceback.format_exc(); report["error"] = failure
    report["elapsed_seconds"] = time.monotonic() - started
    report["complete_input_rows"] = list(WATCH.values())
    row = save(work / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "report": row,
                      "cases": report.get("cases", 0), "calls": report.get("calls", 0)}, sort_keys=True), flush=True)
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0


if __name__ == "__main__":
    raise SystemExit(main())
