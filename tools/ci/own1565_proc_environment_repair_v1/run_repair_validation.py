#!/usr/bin/env python3
"""Verify two fresh complete runtime witnesses using existing tool bytes; no build or product run."""
import argparse
import base64
import hashlib
import os
from pathlib import Path
import re
import sys
import subprocess
import traceback
import types

_COMMON_SHA = "0d734d24f8f7f56bfe4efdcf12b5c5612331fc107256a2708998e998150f95f3"
HERE = Path(__file__).resolve().parent
_common = (HERE / "ci_common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != _COMMON_SHA:
    raise RuntimeError("complete repaired common identity")
C = types.ModuleType("own1565_repaired_common")
exec(compile(_common, str(HERE / "ci_common.py"), "exec"), C.__dict__)

def source_inputs(args):
    raw, info = C.regular(args.lock, {"sha256": args.lock_sha256}, keep=True, single_link=True)
    lock = C.decode(raw)
    C.need(lock["schema"] == "heptatorch.own1565.proc-environment-repair-source-lock.v1"
           and C.census(HERE) == set(lock["files"]) | {"source-lock.json"}, "complete locked independent inputs")
    rows = {name: C.regular(HERE / C.relative(name), dict(spec, mode=0o644), single_link=True)
            for name, spec in lock["files"].items()}
    return lock, info, rows

def actual_limits(unit, baseline):
    raw = C.proc_text("/proc/self/cgroup", 1048576)
    lines = raw.decode().splitlines()
    C.need(len(lines) == 1 and lines[0].startswith("0::/"), "actual unified cgroup")
    name = lines[0][3:]
    C.need(name == "/system.slice/" + unit + ".service", "this independently bounded systemd unit")
    root = Path("/sys/fs/cgroup") / name.lstrip("/")
    values = {key: C.proc_text(root / key, 1048576).decode()
              for key in ("memory.max", "memory.swap.max", "cpu.max", "memory.events")}
    C.need(values["memory.max"].strip() == str(baseline["cgroup"]["memory_max_bytes"])
           and values["memory.swap.max"].strip() == "0", "actual 512MiB memory and no swap")
    quota, period = values["cpu.max"].split()
    C.need(quota != "max" and int(quota) * 100 == int(period) * 100,
           "actual 100-percent CPU quota")
    return {"proc_cgroup": raw.decode(), "files": values}

def child(argv, output, label, seconds):
    process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C", "LANG": "C"})
    timeout_error = None
    try:
        stdout, stderr = process.communicate(timeout=seconds)
        complete = True
    except subprocess.TimeoutExpired as exc:
        timeout_error = {"type": type(exc).__name__, "message": str(exc)}
        process.kill()
        try:
            stdout, stderr = process.communicate(timeout=10)
            complete = True
        except subprocess.TimeoutExpired as tail:
            stdout, stderr = tail.output or b"", tail.stderr or b""
            complete = False
    C.need(len(stdout) <= 16777216 and len(stderr) <= 16777216, "bounded child output")
    C.put(output, label + ".stdout", stdout)
    C.put(output, label + ".stderr", stderr)
    row = {"argv": argv, "returncode": process.returncode,
           "stdout": stdout.decode("utf-8"), "stderr": stderr.decode("utf-8"),
           "stdout_pin": C.pin(stdout), "stderr_pin": C.pin(stderr),
           "stdout_EOF": complete, "stderr_EOF": complete, "timeout_error": timeout_error}
    C.save(output, label + "-launcher.json", row)
    C.need(process.returncode == 0 and stderr == b"" and complete and timeout_error is None,
           "complete successful child: " + label)
    return row

def emit_complete_evidence(output, report):
    names = C.census(output)
    C.need(len(names) <= 128, "bounded complete repair evidence census")
    old_manifest = C.decode((HERE / "original-artifact-members.json").read_bytes())
    known = {"artifact/original/" + row["path"]: C.content_projection(row) for row in old_manifest["files"]}
    baseline = C.decode((HERE / "baseline.json").read_bytes())
    known["tools-root/hepta-stack-budget/native/stack-module-compiler"] = {
        key: baseline["expected_tool_identities"]["compiler"][key]
        for key in ("bytes", "sha256", "git_blob_sha1")}
    known["tools-root/hepta-current-entropy/generator-session-linker"] = {
        key: baseline["expected_tool_identities"]["linker"][key]
        for key in ("bytes", "sha256", "git_blob_sha1")}
    rows = []
    selected = {}
    total = 0
    for name in sorted(names):
        raw, info = C.regular(output / C.relative(name), keep=True, single_link=True, maximum=2097152)
        total += len(raw)
        C.need(total <= 16777216, "bounded complete evidence bytes")
        reuse = name in known
        if reuse:
            C.need(C.content_projection(info) == known[name], "complete known original member bytes")
        else:
            selected[name] = raw
        rows.append({"path": name, **info, "body_transport": "known-fixed-original-artifact" if reuse else "full-log"})
    C.need(sum(len(raw) for raw in selected.values()) <= 8388608, "bounded all new evidence log bytes")
    def emit(row):
        sys.stdout.write("HT_OWN1565_PROC_ENV_REPAIR_V1 " + C.encoded(row).decode().replace("\n", "") + "\n")
    emit({"kind": "start", "run_id": report["run_id"], "attempt": report["attempt"], "head": report["head"],
          "product_executed": False, "original_product_conclusion": "failure"})
    emit({"kind": "manifest", "files": rows, "all_file_count": len(rows), "all_bytes": total,
          "known_original_body_count": sum(row["body_transport"] != "full-log" for row in rows),
          "selected_file_count": len(selected), "selected_bytes": sum(len(raw) for raw in selected.values())})
    for name, raw in sorted(selected.items()):
        for offset in range(0, len(raw), 8192):
            chunk = raw[offset:offset + 8192]
            emit({"kind": "chunk", "path": name, "offset": offset, "bytes": len(chunk),
                  "sha256": C.sha(chunk), "base64": base64.b64encode(chunk).decode("ascii")})
        emit({"kind": "file-complete", "path": name, **C.pin(raw)})
    C.need(C.census(output) == names, "complete evidence namespace unchanged")
    for row in rows:
        expected = {key: row[key] for key in ("bytes", "sha256", "git_blob_sha1", "mode", "physical_metadata")}
        C.need(C.regular(output / C.relative(row["path"]), expected, single_link=True) == expected,
               "whole original evidence unchanged after readback")
    emit({"kind": "complete", "status": report["status"], "files": len(rows),
          "selected_files": len(selected), "selected_bytes": sum(len(raw) for raw in selected.values()),
          "result_pin": C.pin(C.encoded(report)), "new_product_qualification": False})
    sys.stdout.flush()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lock", type=Path, required=True)
    parser.add_argument("--lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--head-sha", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--attempt", required=True)
    parser.add_argument("--unit", required=True)
    args = parser.parse_args()
    os.umask(0o077)
    C.need(re.fullmatch("[0-9a-f]{40}", args.head_sha) and args.run_id.isdecimal()
           and args.attempt.isdecimal()
           and args.unit == "ht-own1565-proc-env-" + args.run_id + "-" + args.attempt, "exact new attempt")
    lock, lock_info, inputs = source_inputs(args)
    baseline = C.decode((HERE / "baseline.json").read_bytes())
    output = C.fresh_directory(args.output)
    report = {"schema": "heptatorch.own1565.proc-environment-repair-validation.v1", "status": "STARTED",
              "head": args.head_sha, "run_id": args.run_id, "attempt": args.attempt,
              "input_lock": lock_info, "inputs": inputs, "original_run": 49344264769,
              "original_product_conclusion": "failure", "product_SOURCE_executed": False,
              "product_cold_executed": False, "product_native_or_Torch_executed": False,
              "compiler_linker_executed": False, "historical_qualification_added": False}
    C.save(output, "initial.json", report)
    try:
        C.need(str(Path(sys.executable).resolve()) == baseline["expected_Python"]["path"]
               and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
               and sys.flags.optimize == 0, "exact isolated Python invocation")
        report["python"] = C.regular(Path(sys.executable).resolve(),
                                     baseline["expected_Python"], single_link=True)
        report["limits"] = actual_limits(args.unit, baseline)
        report["disk_before"] = C.disk(output)
        C.need(report["disk_before"]["passed"], "actual 16GiB free-space gate retained")
        tools_root = C.fresh_directory(output / "tools-root")
        installer = [sys.executable, "-I", "-S", "-B", str(HERE / "install_verified_artifact.py"),
                     "--carrier", str(HERE / "original-artifact.zip.base64"),
                     "--manifest", str(HERE / "original-artifact-members.json"),
                     "--temporary", str(tools_root), "--output", str(output / "artifact")]
        report["artifact_install"] = child(installer, output, "artifact-install", 60)
        installed = C.decode((output / "artifact/result-install.json").read_bytes())
        C.need(installed["status"] == "PASS_COMPLETE_ORIGINAL_TOOL_ARTIFACT_INSTALLED_NOT_EXECUTED"
               and C.decode(report["artifact_install"]["stdout"]) == installed,
               "complete fixed original artifact installed without execution")
        results = {}
        for label in ("first", "last"):
            directory = output / label
            argv = [sys.executable, "-I", "-S", "-B", str(HERE / "runtime_probe.py"),
                    "--lock", str(args.lock), "--lock-sha256", args.lock_sha256,
                    "--output", str(directory), "--tools-root", str(tools_root), "--label", label]
            report[label + "_launcher"] = child(argv, output, label, 90)
            raw, info = C.regular(directory / "result.json", keep=True, single_link=True)
            current = C.decode(raw)
            C.need(current["status"] == "PASS_COMPLETE_REPAIRED_RUNTIME_OBSERVATION_ONLY"
                   and C.decode(report[label + "_launcher"]["stdout"]) == current,
                   "complete fresh runtime report and original stdout: " + label)
            results[label] = current
            report[label + "_result"] = info
        first, last = results["first"], results["last"]
        C.need(first["runtime"]["compatibility"] == last["runtime"]["compatibility"]
               and first["runtime"]["compatibility_sha256"] == last["runtime"]["compatibility_sha256"],
               "strict complete repaired environment compatibility equality")
        C.need((output / "first/python-stdlib.json").read_bytes() ==
               (output / "last/python-stdlib.json").read_bytes(), "complete stdlib bytes unchanged")
        C.need(first["mapped_library_set_complete_to_actual_EOF"]
               and last["mapped_library_set_complete_to_actual_EOF"], "both complete actual map streams")
        for label in ("compiler", "linker"):
            C.need(C.identity_projection(first["compiler_and_linker"][label]) ==
                   C.identity_projection(last["compiler_and_linker"][label]) ==
                   baseline["expected_tool_identities"][label], "same full unexecuted tool bytes")
        for name, old in inputs.items():
            C.need(C.regular(HERE / C.relative(name), old, single_link=True) == old,
                   "all locked source bytes and metadata unchanged: " + name)
        C.need(C.regular(args.lock, lock_info, single_link=True) == lock_info, "source lock unchanged")
        report["disk_after"] = C.disk(output)
        C.need(report["disk_after"]["passed"], "actual final 16GiB disk gate retained")
        report.update(status="PASS_INDEPENDENT_REPAIRED_ENVIRONMENT_READERS_ONLY",
                      complete_runtime_compatibility_sha256=first["runtime"]["compatibility_sha256"],
                      complete_mapped_library_names=sorted(first["runtime"]["compatibility"]["mapped_libraries"]),
                      both_maps_actual_EOF=True, full_compatibility_equal=True,
                      old_partial_baseline_not_reclassified=True)
        C.save(output, "result.json", report)
        emit_complete_evidence(output, report)
        return 0
    except BaseException as exc:
        report.update(status="FAIL_OR_UNCONFIRMED_ENVIRONMENT_REPAIR_VALIDATION",
                      error_type=type(exc).__name__, error=str(exc), traceback=traceback.format_exc())
        C.save(output, "failure.json", report)
        emit_complete_evidence(output, report)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
