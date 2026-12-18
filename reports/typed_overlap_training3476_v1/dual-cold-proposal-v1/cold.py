#!/usr/bin/env python3
"""One fresh3478 cold with independent self/three-outer births; original builder bytes stay fixed."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import stat
import subprocess
import sys
import time
import traceback
import types

PLAN = (16078, "eb7fe236ba480de503c2ae36d03d8bac932c1b56b6969d6db5d33b21cfe6e432")
BUILDER = (16789, "d445eaf1649f5f4ae49640bc11ea7d8fba5f8d02a7999bef13b9d92eb5ed1d05")
REAL_POPEN = subprocess.Popen
ROOT_A = "/tmp/heptatorch-training3478-dual-cold-a-c10d-v2"
ROOT_B = "/tmp/heptatorch-training3478-dual-cold-b-c10d-v2"


def need(value, message):
    if not value:
        raise ValueError(message)


def same(left, right):
    return json.dumps(left, sort_keys=True, separators=(",", ":"), allow_nan=False) == json.dumps(right, sort_keys=True, separators=(",", ":"), allow_nan=False)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def signature(value):
    return {key: getattr(value, key) for key in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")}


def read(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical complete input")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary unaliased input")
    raw = path.read_bytes()
    need(len(raw) == before.st_size and signature(before) == signature(path.lstat()), "input changed during full read")
    actual = pin(raw)
    if expected is not None:
        need(same(actual, expected), "entire fixed input bytes")
    return raw, {"path": str(path), **actual, "physical": signature(before)}


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with Path(path).open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    return pin(raw)


def birth(pid):
    need(type(pid) is int and pid > 0, "actual positive process id")
    raw = Path("/proc/%d/stat" % pid).read_bytes()
    close = raw.rfind(b")")
    need(close > 0 and raw[:raw.find(b" ")] == str(pid).encode(), "complete actual proc stat pid")
    fields = raw[close + 2:].split()
    need(len(fields) >= 20 and fields[0] not in (b"Z", b"X", b"x"), "birth while process is alive")
    ticks = int(fields[19])
    need(ticks > 0, "actual kernel start ticks")
    return {"pid": pid, "start_ticks": ticks, "raw_proc_stat": raw.decode("utf-8", errors="strict"),
            "raw_proc_stat_sha256": hashlib.sha256(raw).hexdigest(), "observed_monotonic_ns": time.monotonic_ns()}


class Births:
    """Only the original builder's module-local subprocess reference is wrapped."""
    def __init__(self, directory, argv, cwd):
        self.directory = Path(directory)
        self.expected = argv
        self.cwd = str(cwd)
        self.rows = []

    def Popen(self, argv, **kwargs):
        index = len(self.rows)
        need(index < len(self.expected) and same(argv, self.expected[index]), "whole actual outer argv and order")
        need(set(kwargs) == {"cwd", "stdin", "stdout", "stderr", "start_new_session"}, "whole unchanged Popen argument set")
        need(str(kwargs["cwd"]) == self.cwd and kwargs["stdin"] == subprocess.DEVNULL
             and kwargs["stdout"] == subprocess.PIPE and kwargs["stderr"] == subprocess.PIPE
             and kwargs["start_new_session"] is True, "whole unchanged original Popen values")
        process = REAL_POPEN(argv, **kwargs)
        try:
            observed = birth(process.pid)
            need(all((x["pid"], x["start_ticks"]) != (observed["pid"], observed["start_ticks"]) for x in self.rows), "distinct new outer birth")
            row = {"index": index, "argv": list(argv), "cwd": self.cwd, **observed}
            save(self.directory / ("outer-birth-%02d.json" % index), row)
            self.rows.append(row)
        except BaseException:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate(timeout=15)
            save(self.directory / ("birth-failure-%02d.json" % index), {
                "pid": process.pid, "argv": argv, "traceback": traceback.format_exc(),
                "exit_code": process.returncode, "stdout": pin(stdout), "stderr": pin(stderr),
                "stdout_EOF": True, "stderr_EOF": True})
            (self.directory / ("birth-failure-%02d.stdout" % index)).write_bytes(stdout)
            (self.directory / ("birth-failure-%02d.stderr" % index)).write_bytes(stderr)
            raise
        return process


def expected_outers(plan, slot):
    argv = slot["argv"]
    values = {argv[index]: argv[index + 1] for index in range(5, len(argv), 2)}
    here = Path(plan["builder"]).parent
    out = Path(slot["output"])
    support = Path(values["--native-support-root"])
    partition = support / "tools/current_runtime/integrated_is_set_to1317_v1"
    flags = [sys.executable, "-I", "-S", "-B"]
    return [
        [*flags, str(here / "compose.py"), "--left3476", values["--left3476"],
         "--right2962", values["--parent"], "--base2960", values["--base2960"],
         "--training3392", values["--training3392"], "--basis", str(here / "basis-join3470.py"),
         "--checker", str(here / "basis-source-checker.py"), "--parser", str(here / "basis-full-parser.py"),
         "--output", str(out / "composed")],
        [*flags, str(partition / "partition_portable.py"), "--runtime", str(out / "aggregate.hepta"),
         "--rng", str(partition / "rng03.hepta"), "--owners", str(partition / "owners.hepta"),
         "--name", "typed-leaf-overlap3478-v1", "--prefix", "hiaoverlap3478", "--output", str(out / "partition")],
        [*flags, str(support / "tools/current_runtime/linker_image16_v1/portable.py"),
         "--manifest", str(out / "partition/manifest.json"), "--source-root", str(out / "partition"),
         "--compiler", values["--compiler"], "--linker", values["--linker-image16"],
         "--output", str(out / "native")],
    ]


def validate_plan(plan):
    need(plan["schema"] == "heptatorch.training3478.independent-double-cold-plan.v1"
         and plan["status"] == "SOURCE_ONLY_NOT_LAUNCHED", "frozen not-yet-executed plan")
    need(type(plan["direct_inputs"]) is int and plan["direct_inputs"] == 33
         and len(plan["complete_fixed_inputs"]) == 33, "all thirty-three original inputs")
    need(len(plan["original_launch_source_files"]) == 13
         and len({row["path"] for row in plan["original_launch_source_files"]}) == 13,
         "all thirteen original bootstrap source and inverse records")
    need(same(plan["inner_timeouts_seconds"], {"compose": 1200, "partition": 1200, "cold-native": 1800})
         and plan["native_tool_timeout_seconds"] == 120, "all original stage and tool budgets")
    need(set(plan["slots"]) == {"a", "b"}, "two separate requested births")
    old_output = plan["old_unknown"]["old_output_must_not_be_used"]
    for name, root in (("a", ROOT_A), ("b", ROOT_B)):
        item = plan["slots"][name]
        need(item["root"] == root and item["output"] == root + "/cold-v1" and item["output"] != old_output, "new fixed independent output root")
        need(item["argv"][:5] == ["/usr/bin/python3", "-I", "-S", "-B", plan["builder"]], "original builder invocation")
        need(item["argv"].count("--output") == 1 and item["argv"][-2:] == ["--output", item["output"]], "one fresh output")
        need(same(item["resource_limits"], {"timeout_seconds": 900, "cpu_quota_percent": 100,
             "memory_max_bytes": 2147483648, "nice": 10}), "original outer resource limits")
    left, right = plan["slots"]["a"]["argv"], plan["slots"]["b"]["argv"]
    need(left[:-1] == right[:-1] and left[-1] != right[-1], "only cold output differs")
    need(plan["old_unknown"]["historical_execution_outcome"] == "unknown"
         and plan["old_unknown"]["current_process_quiescence_verified"] is False
         and plan["old_unknown"]["future_original_launch_fenced"] is True,
         "old history remains unknown without current quiescence claim")
    need(plan["qualification_transferred"] is False and plan["native_application_execution_authorized_by_this_plan"] is False,
         "no numerical qualification or application execution")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--slot", choices=("a", "b"), required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated asserted process")
    plan_raw, plan_identity = read(args.plan, {"bytes": PLAN[0], "sha256": PLAN[1]})
    plan = json.loads(plan_raw)
    validate_plan(plan)
    slot = plan["slots"][args.slot]
    root = Path(slot["root"])
    need(root.parent.resolve(strict=True) == root.parent and not root.exists() and not root.is_symlink(), "fresh root; never resume or reuse a previous cold")
    need(shutil.disk_usage(root.parent).free >= plan["original_disk_floor_bytes"] + plan["new_cold_reserve_bytes"], "original20GiB floor plus1GiB reserve")
    before = {path: read(Path(path), expected)[1] for path, expected in plan["complete_fixed_inputs"].items()}
    need(len(before) == 33, "all fixed original build inputs before execution")
    evidence_before = {}
    for key in ("completed_source_preflight", "completed_support_preflight"):
        row = plan[key]
        _, evidence_before[key] = read(Path(row["path"]), {key: row[key] for key in ("bytes", "sha256")})
    original_launch_before = {row["path"]: read(Path(row["path"]),
        {key: row[key] for key in ("bytes", "sha256")})[1] for row in plan["original_launch_source_files"]}
    original_preflight = json.loads(read(Path(plan["completed_source_preflight"]["path"]))[0])
    need(original_preflight["status"] == "PASS_WHOLE2962_BUILDER_AND_DENSE_SUPPORT_SOURCE_ONLY"
         and original_preflight["whole_original_builder_recovered"] is True
         and original_preflight["dense_units"] == 30 and original_preflight["legacy_units"] == 66
         and original_preflight["cold_build_started"] is False
         and len(original_preflight["inverse_negative_controls"]) == 2
         and all(row["rejected"] is True for row in original_preflight["inverse_negative_controls"]),
         "all original bootstrap source-preflight predicates")
    builder_raw, builder_identity = read(Path(plan["builder"]), {"bytes": BUILDER[0], "sha256": BUILDER[1]})
    root.mkdir(exist_ok=False)
    capture = root / "births"
    capture.mkdir(exist_ok=False)
    own = birth(os.getpid())
    own["argv"] = list(sys.argv)
    save(capture / "cold-birth.json", own)
    save(root / "plan-original.json", plan)
    save(root / "inputs-physical-before.json", before)
    save(root / "source-evidence-before.json", evidence_before)
    save(root / "original-launch-source-before.json", original_launch_before)
    wrapper_raw, wrapper_identity = read(Path(__file__).resolve())
    save(root / "outer-source.json", {"wrapper": wrapper_identity, "plan": plan_identity, "builder": builder_identity,
                                      "original_builder_body_changed": False, "original_33_inputs_changed": False})
    module = types.ModuleType("training3478_unchanged_builder")
    module.__file__ = plan["builder"]
    module.__name__ = "training3478_unchanged_builder"
    exec(compile(builder_raw, plan["builder"], "exec", dont_inherit=True, optimize=0), module.__dict__)
    expected = expected_outers(plan, slot)
    births = Births(capture, expected, module.ROOT)
    # This proxy is local to the loaded builder. Its three original Popen calls
    # receive identical arguments and return their actual Popen object unchanged.
    module.subprocess = types.SimpleNamespace(Popen=births.Popen, TimeoutExpired=subprocess.TimeoutExpired,
                                             DEVNULL=subprocess.DEVNULL, PIPE=subprocess.PIPE)
    original_argv = sys.argv
    exit_code = 1
    try:
        sys.argv = [plan["builder"], *slot["argv"][5:]]
        module.main()
        report_raw, report_identity = read(Path(slot["output"]) / "build.json")
        report = json.loads(report_raw)
        need(report["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY"
             and report["functions"] == 3478 and report["units"] == 30 and report["native_processes"] == 31
             and report["direct_inputs"] == 33 and report["objects_reused"] is False,
             "complete original single-cold gates")
        need(len(births.rows) == len(report["processes"]) == 3, "three complete original outer processes")
        for index, (observed, receipt) in enumerate(zip(births.rows, report["processes"])):
            need(observed["index"] == index and same(observed["argv"], receipt["argv"])
                 and observed["pid"] == receipt["pid"] and receipt["exit_code"] == 0
                 and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                 and receipt["timed_out"] is False and receipt["stderr"]["bytes"] == 0,
                 "independent live birth joined to whole original outer terminal")
        after = {path: read(Path(path), expected)[1] for path, expected in plan["complete_fixed_inputs"].items()}
        need(same(before, after), "complete33 whole bytes and physical identities unchanged")
        evidence_after = {}
        for key in ("completed_source_preflight", "completed_support_preflight"):
            row = plan[key]
            _, evidence_after[key] = read(Path(row["path"]), {key: row[key] for key in ("bytes", "sha256")})
        need(same(evidence_before, evidence_after), "all historical source evidence unchanged")
        original_launch_after = {row["path"]: read(Path(row["path"]),
            {key: row[key] for key in ("bytes", "sha256")})[1] for row in plan["original_launch_source_files"]}
        need(same(original_launch_before, original_launch_after), "all13 original launch source records unchanged")
        save(root / "original-launch-source-after.json", original_launch_after)
        need(read(args.plan)[0] == plan_raw and read(Path(__file__).resolve())[0] == wrapper_raw
             and read(Path(plan["builder"]))[0] == builder_raw, "all new outer source and unchanged builder bytes")
        save(root / "inputs-physical-after.json", after)
        result = {"schema": "heptatorch.training3478.fresh-single-cold-birth.v1",
                  "status": "PASS_SINGLE_FRESH3478_COLD_AND_THREE_OUTER_BIRTHS",
                  "slot": args.slot, "cold_root": slot["output"], "cold_birth": own,
                  "outer_births": births.rows, "original_build_report": report_identity,
                  "original_functions": 3478, "original_inputs": 33, "native_units": 30,
                  "native_compile_link_receipts": 31, "nested_native_start_ticks_independently_observed": False,
                  "original_complete_native_process_checks_unchanged": True,
                  "all_input_bytes_and_physical_identities_unchanged": True,
                  "old_unknown_output_used": False, "old_unknown_qualification_transferred": False,
                  "native_application_executed": False, "Torch_executed": False,
                  "double_cold_binding_complete": False, "runtime_qualified": False}
        save(root / "report.json", result)
        print(json.dumps({"status": result["status"], "slot": args.slot, "native": report["native"]}), flush=True)
        exit_code = 0
    except BaseException:
        save(root / "failure.json", {"status": "FAIL_FRESH3478_COLD_OR_BIRTH_ADMISSION", "slot": args.slot,
                                     "traceback": traceback.format_exc(), "outer_births": births.rows})
        raise
    finally:
        sys.argv = original_argv
        save(root / "outer-completion.json", {"exit_code": exit_code, "cold_birth": own,
             "outer_birth_count": len(births.rows), "native_application_executed": False, "Torch_executed": False})


if __name__ == "__main__":
    main()
