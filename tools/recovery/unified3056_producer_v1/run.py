#!/usr/bin/env python3
"""Restore the frozen repository inputs and run the complete3056 source producer once."""
import concurrent.futures
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import stat
import sys
import time
import traceback
import urllib.request

GROUP = Path("/tmp/HeptaTorch-unified3056-source-production-H-v1")
ROOT = GROUP / "repository"
EXISTING = Path("/tmp/HeptaTorch-canonical2971-source-v1/repository")
SOURCE_COMMIT = "35c7298f15507b15ea5d8cd1de30c9e94a587b0f"
PRODUCER_COMMIT = "50fa550bd300efd1ce309b583a28b75288b58530"
PREFIX = "tools/current_runtime/typed_training_unified_inplace_v1/"
NEW_PINS = {
  "tools/current_runtime/typed_training_unified_inplace_v1/produce.py": {
    "bytes": 16225,
    "sha256": "bd63edf194940a22c3f0c0cee0265dbd2d62e9c8c82b31a04991ac980d877f7f"
  },
  "tools/current_runtime/typed_training_unified_inplace_v1/producer-lock.json": {
    "bytes": 71761,
    "sha256": "59eaeb2bcede388ce6a0642d235c104220b11645b0949287c0f85cc4cb860a17"
  },
  "tools/current_runtime/typed_training_unified_inplace_v1/PRODUCE.md": {
    "bytes": 2879,
    "sha256": "516627d152635a9c846669b30410126ffb8cb5ff45c703e457f7a5a58dfa5c89"
  }
}
LIMITS = dict(startup_disk_bytes=8*(1 << 30), disk_reserve_bytes=2*(1 << 30),
              startup_memory_bytes=3*(1 << 30), memory_reserve_bytes=2*(1 << 30),
              group_output_cap_bytes=512*(1 << 20), stop_before_group_bytes=480*(1 << 20),
              sample_interval_seconds=2, timeout_seconds=600)
RESOURCE = "tools/ci/common2699_original_groups_v1/resource.py"
RESOURCE_PIN = {"bytes": 7709, "sha256": "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    p = Path(path)
    a = p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink(), "regular full input " + str(p))
    raw = p.read_bytes()
    z = p.lstat()
    need(len(raw) == a.st_size and all(getattr(a, k) == getattr(z, k) for k in FIELDS),
         "complete source unchanged during read")
    return raw


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def check(raw, expected, name):
    actual = identity(raw)
    need(actual["sha256"] == expected["sha256"]
         and ("bytes" not in expected or actual["bytes"] == expected["bytes"]),
         "full fixed source mismatch " + name)
    return actual


def restore(relative, expected, commit, allow_existing):
    p = Path(relative)
    need(not p.is_absolute() and ".." not in p.parts and str(p) == relative, "bounded fixed repository path")
    previous = EXISTING / p
    if allow_existing and previous.exists():
        before = previous.lstat()
        need(previous.resolve(strict=True) == previous, "no existing source symlink traversal")
        raw = read(previous)
        pin = check(raw, expected, relative)
        after = previous.lstat()
        need(all(getattr(before, k) == getattr(after, k) for k in FIELDS),
             "whole existing frozen source unchanged")
        origin = dict(method="verified_complete_existing_source_copy", path=str(previous),
                      physical={k: getattr(after, k) for k in FIELDS})
    else:
        url = "https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/" + commit + "/" + relative
        with urllib.request.urlopen(url, timeout=30) as response:
            raw = response.read(2*(1 << 20) + 1)
            need(response.status == 200, "complete immutable Git response")
            origin = dict(method="immutable_public_Git", url=url, response_status=response.status)
        need(len(raw) <= 2*(1 << 20), "bounded source input response")
        pin = check(raw, expected, relative)
    destination = ROOT / p
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as stream:
        stream.write(raw)
    destination.chmod(0o644)
    need(read(destination) == raw, "complete restored source readback")
    return relative, dict(pin, mode=0o644, origin=origin)


def terminal(directory, receipt, argv):
    need(receipt["argv"] == argv and receipt["exit_code"] == 0 and receipt["started"] is True
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
         and not receipt.get("execution_error") and not receipt.get("cleanup_errors")
         and not receipt.get("running_descendants_after_cleanup")
         and not receipt.get("terminated_process_groups")
         and receipt.get("resource_violation") is None, "complete actual source process")
    for channel in ("stdout", "stderr"):
        need(identity(read(directory / ("runner." + channel)))
             == dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]),
             "complete original source stream")
    need(receipt["stderr_bytes"] == 0 and json.loads(read(directory / "runner.json")) == receipt,
         "clean exact original source receipt")


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated asserted source restoration")
    GROUP.mkdir(parents=True, exist_ok=False)
    ROOT.mkdir()
    result = dict(schema="heptatorch.unified3056.complete-source-recovery.v1", status="RUNNING",
                  native_executed=False, numerical_qualification_granted=False,
                  default_profile_modified=False, registry_modified=False)
    started = time.monotonic()
    try:
        initial = dict(disk_free_bytes=shutil.disk_usage(GROUP).free,
                       memory_available_bytes=int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines()
                                                       if x.startswith("MemAvailable:"))) * 1024)
        dump(GROUP / "startup.json", dict(profile=LIMITS, actual=initial))
        need(initial["disk_free_bytes"] >= LIMITS["startup_disk_bytes"]
             and initial["memory_available_bytes"] >= LIMITS["startup_memory_bytes"], "source startup guards")
        restored = {}
        for name, pin in sorted(NEW_PINS.items()):
            relative, row = restore(name, pin, PRODUCER_COMMIT, False)
            restored[relative] = row
        lock = json.loads(read(ROOT / PREFIX / "producer-lock.json"))
        need(len(lock["files"]) == 289, "full fixed source population")
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            futures = [pool.submit(restore, p, pin, SOURCE_COMMIT, True)
                       for p, pin in sorted(lock["files"].items())]
            for future in concurrent.futures.as_completed(futures):
                relative, row = future.result()
                need(relative not in restored, "unique restored source")
                restored[relative] = row
        need(len(restored) == 292 and sum(v["bytes"] for v in restored.values()) < 64*(1 << 20),
             "complete bounded repository source restoration")
        dump(GROUP / "restored-source-inputs.json", restored)
        check(read(ROOT / RESOURCE), RESOURCE_PIN, RESOURCE)
        spec = importlib.util.spec_from_file_location("unified3056_recovery_original_resource", ROOT / RESOURCE)
        resource = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(resource)
        resource_before = resource.observation(GROUP, GROUP)
        need(resource.violation(resource_before, LIMITS, startup=True) is None, "whole restored group startup guards")
        producer = ROOT / PREFIX / "produce.py"
        argv = [sys.executable, "-I", "-S", "-B", str(producer), "--repository", str(ROOT),
                "--output", str(GROUP / "source")]
        dump(GROUP / "source-request.json", dict(argv=argv, limits=LIMITS, outer_timeout_seconds=4800,
                                                original_source_stage_timeout_seconds=600,
                                                total_stages=8, no_native_execution=True))
        plan_argv = argv + ["--plan"]
        plan = resource.execute(plan_argv, GROUP / "plan-control", 60, GROUP, GROUP, LIMITS)
        terminal(GROUP / "plan-control", plan, plan_argv)
        plan_body = json.loads(read(GROUP / "plan-control/runner.stdout"))
        need(plan_body["status"] == "PASS_COMPLETE_SOURCE_PLAN_ONLY"
             and len(plan_body["source_inputs"]) == 292 and len(plan_body["stages"]) == 8,
             "actual full frozen source plan")
        process = resource.execute(argv, GROUP / "source-control", 4800, GROUP, GROUP, LIMITS)
        terminal(GROUP / "source-control", process, argv)
        report = json.loads(read(GROUP / "source/report.json"))
        need(report["status"] == "PASS_ALL_ORIGINAL_SOURCE_GATES_REPRODUCED_EXACT3056"
             and report["complete_original_stage_count"] == 8 and report["functions"] == 3056
             and report["native_executed"] is False and report["numerical_qualification_granted"] is False,
             "all complete original source admissions")
        after = {p: identity(read(ROOT / p)) for p in restored}
        need(all(after[p] == {k: v[k] for k in ("bytes", "sha256")} for p, v in restored.items()),
             "all restored sources unchanged")
        dump(GROUP / "restored-source-after.json", after)
        final = resource.observation(GROUP, GROUP)
        need(resource.violation(final, LIMITS) is None, "whole group original source resource guards")
        result.update(status="PASS_COMPLETE_REPOSITORY_ONLY3056_SOURCE_PRODUCTION",
                      source=report["source"], functions=3056, source_inputs=292,
                      restored_source_inventory=identity(read(GROUP / "restored-source-inputs.json")),
                      original_plan_process=plan, original_source_process=process,
                      source_report=identity(read(GROUP / "source/report.json")),
                      complete_output_inventory=report["complete_output_inventory"],
                      final_resource=final)
    except BaseException:
        result.update(status="FAIL_SOURCE_RECOVERY_RETAINED", traceback=traceback.format_exc())
        raise
    finally:
        result["elapsed_seconds"] = time.monotonic() - started
        dump(GROUP / "report.json", result)
    print(json.dumps({k: result[k] for k in ("status", "source", "functions",
                                            "source_report", "elapsed_seconds",
                                            "native_executed", "numerical_qualification_granted")},
                     sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
