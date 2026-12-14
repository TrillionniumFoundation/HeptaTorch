#!/usr/bin/env python3
"""Execute one independently bound product-v3 SOURCE/cold CI attempt; never retry."""
import argparse
import hashlib
import os
from pathlib import Path
import selectors
import signal
import subprocess
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
_COMMON_SHA = "1a3cf6de929a259cbbd7896f96607be4cdbd605ae3fe20b899bf6c1265824afb"
common_raw = (HERE / "ci_common.py").read_bytes()
if hashlib.sha256(common_raw).hexdigest() != _COMMON_SHA:
    raise RuntimeError("complete CI utility identity")
C = types.ModuleType("heptatorch_ci_common")
exec(compile(common_raw, str(HERE / "ci_common.py"), "exec"), C.__dict__)
ENV_KEYS = ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID",
            "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "RUNNER_OS", "RUNNER_ARCH",
            "RUNNER_NAME", "ImageOS", "ImageVersion")
MAX_LOG = 67108864

def capture(output, name, argv, timeout):
    directory = C.fresh_directory(output / name)
    environment = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "LANG": "C",
                   "PYTHONDONTWRITEBYTECODE": "1"}
    environment.update({key: os.environ[key] for key in ENV_KEYS if key in os.environ})
    C.save(directory, "intent.json", dict(argv=argv, env=environment, timeout_seconds=timeout,
                                          retry_permitted=False, original_ai395_H=False))
    started = time.monotonic()
    streams = {}
    selector = selectors.DefaultSelector()
    handles = {}
    timed_out = False
    overflow = False
    terminated_at = None
    process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, env=environment, cwd=str(output),
                               start_new_session=True)
    C.save(directory, "first.json", dict(pid=process.pid, argv=argv, started_monotonic=started))
    try:
        for label, pipe in (("stdout", process.stdout), ("stderr", process.stderr)):
            os.set_blocking(pipe.fileno(), False)
            selector.register(pipe, selectors.EVENT_READ, label)
            handles[label] = open(directory / label, "xb")
            streams[label] = dict(bytes=0, EOF=False, fully_stored=True)
        while selector.get_map():
            elapsed = time.monotonic() - started
            if terminated_at is None and (elapsed > timeout or overflow):
                timed_out = elapsed > timeout
                terminated_at = time.monotonic()
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
            if terminated_at is not None and time.monotonic() - terminated_at > 15:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            C.need(elapsed <= timeout + 60, "original CI adapter process termination unconfirmed")
            for key, _ in selector.select(0.25):
                block = os.read(key.fileobj.fileno(), 65536)
                label = key.data
                if not block:
                    streams[label]["EOF"] = True
                    selector.unregister(key.fileobj)
                    key.fileobj.close()
                    continue
                remaining = max(0, MAX_LOG - streams[label]["bytes"])
                handles[label].write(block[:remaining])
                streams[label]["bytes"] += len(block)
                if len(block) > remaining:
                    overflow = True
                    streams[label]["fully_stored"] = False
        code = process.wait(timeout=30)
    finally:
        selector.close()
        for handle in handles.values():
            handle.flush()
            os.fsync(handle.fileno())
            handle.close()
    for label in streams:
        streams[label]["stored"] = C.regular(directory / label, single_link=True)
    terminal = dict(pid=process.pid, exit_code=code, elapsed_seconds=time.monotonic()-started,
                    timed_out=timed_out, log_overflow=overflow, streams=streams)
    C.save(directory, "terminal.json", terminal)
    C.need(code == 0 and not timed_out and not overflow
           and all(row["EOF"] and row["fully_stored"] for row in streams.values()),
           "one original CI adapter stage did not complete successfully: " + name)
    C.need((directory / "stderr").read_bytes() == b"", "complete stage stderr must be empty")
    return terminal

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stage-lock", "bootstrap", "temporary", "base-package", "base-auxiliary", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--stage-lock-sha256", required=True)
    args = parser.parse_args()
    os.umask(0o077)
    C.need(sys.platform == "linux" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and sys.flags.optimize == 0, "isolated stdlib-only independent Python")
    for name in ("stage_lock", "bootstrap", "temporary", "base_package", "base_auxiliary", "output"):
        setattr(args, name, getattr(args, name).absolute())
    output = C.fresh_directory(args.output)
    state = dict(schema="heptatorch.own1565.ci-product-v3-pipeline.v1", status="STARTED",
                 product_revision="dual-closure-v3", original_ai395_H=False,
                 original_witness_rerun=False, SOURCE=None, cold=None, numerical_qualification=False,
                 product_ELF_executed=False, Torch_executed=False,
                 run={key: os.environ.get(key) for key in ENV_KEYS}, phases={})
    C.save(output, "initial.json", state)
    try:
        lock_raw, lock_info = C.regular(args.stage_lock, {"sha256": args.stage_lock_sha256},
                                        keep=True, single_link=True, maximum=1048576)
        lock = C.decode(lock_raw)
        C.need(lock["schema"] == "heptatorch.own1565.ci-product-v3-stage-lock.v1"
               and lock["product_revision"] == "dual-closure-v3"
               and args.stage_lock.parent == HERE, "complete independent stage lock")
        C.need(C.census(HERE) == set(lock["files"]) | {args.stage_lock.name},
               "entire finite adapter source and material census")
        source_inputs = {name: C.regular(HERE / C.relative(name), C.content_projection(row), single_link=True)
                         for name, row in lock["files"].items()}
        python = Path(sys.executable).resolve(strict=True)
        python_info = C.regular(python, lock["actual_environment"]["python"], single_link=True)
        C.need(str(python) == lock["actual_environment"]["python_path"], "exact original witnessed Python path")
        state["source_inputs"] = source_inputs
        state["stage_lock"] = lock_info
        state["current_python"] = python_info
        state["disk_before"] = C.disk(output)
        C.need(state["disk_before"]["passed"], "actual16GiB statvfs before any independent stage")
        py = [str(python), "-I", "-S", "-B"]
        state["phases"]["install_artifact"] = capture(output, "launcher-artifact", py + [
            str(HERE / "install_verified_artifact.py"),
            "--carrier", str(HERE / "original-artifact.zip.base64"),
            "--manifest", str(HERE / "original-artifact-members.json"),
            "--temporary", str(args.temporary), "--output", str(output / "artifact")], 300)
        state["phases"]["materialize_product"] = capture(output, "launcher-product", py + [
            str(HERE / "materialize_product_v3.py"),
            "--lock", str(HERE / "product-lock.json"),
            "--lock-sha256", lock["product_lock_sha256"],
            "--base-package", str(args.base_package), "--base-auxiliary", str(args.base_auxiliary),
            "--output", str(output / "product")], 300)
        product = output / "product"
        witness = output / "artifact/original/after"
        state["phases"]["derive_environment"] = capture(output, "launcher-derivation", py + [
            str(HERE / "derive_environment.py"),
            "--frozen", str(product / "frozen-original-inputs.json"),
            "--config", str(product / "source-config.json"),
            "--payload", str(product / "source-payload.json"),
            "--intent", str(product / "exact-source-intent.json"),
            "--environment", str(witness / "result.json"),
            "--environment-sha256", lock["actual_environment"]["complete_after_report"]["sha256"],
            "--output", str(output / "derivation")], 300)
        actual, actual_info = C.regular(output / "derivation/derivation.json",
                                        {"sha256": lock["expected_derivation_sha256"]},
                                        keep=True, single_link=True)
        expected, _ = C.regular(HERE / "expected/derivation.json",
                                C.content_projection(lock["files"]["expected/derivation.json"]),
                                keep=True, single_link=True)
        C.need(actual == expected, "whole live Python derivation equals independently predicted complete bytes")
        state["actual_derivation"] = actual_info
        state["phases"]["SOURCE_and_cold"] = capture(output, "launcher-execution", py + [
            str(HERE / "run_bound_stage.py"),
            "--derivation", str(output / "derivation"),
            "--derivation-sha256", lock["expected_derivation_sha256"],
            "--package", str(product / "package"), "--auxiliary", str(product / "support"),
            "--bootstrap", str(args.bootstrap), "--temporary", str(args.temporary),
            "--output", str(output / "execution"), "--stage", "source-cold"], 6300)
        result_raw, result_info = C.regular(output / "execution/result.json", keep=True, single_link=True)
        result = C.decode(result_raw)
        C.need(result["status"] == "PASS_INDEPENDENT_CI_SOURCE_AND_COLD_ONLY"
               and result["product_revision"] == "dual-closure-v3"
               and result["actual_CI_SOURCE"] is not None and result["actual_CI_cold"] is not None
               and result["source_files"] == 261 and result["fresh_object_count"] == 30
               and result["native_tool_processes"] == 31
               and result["fixed_limits"]["parameters"] == 16
               and result["native_qualification"] is False and result["Torch_executed"] is False
               and result["result_ELF_executed"] is False,
               "actual independently verified SOURCE and own cold only")
        for name, row in source_inputs.items():
            current = C.regular(HERE / C.relative(name), row, single_link=True)
            C.need(current["physical_metadata"] == row["physical_metadata"],
                   "all current adapter inputs unchanged")
        final_lock = C.regular(args.stage_lock, lock_info, single_link=True)
        C.need(final_lock["physical_metadata"] == lock_info["physical_metadata"], "stage lock unchanged")
        final_python = C.regular(python, python_info, single_link=True)
        C.need(final_python["physical_metadata"] == python_info["physical_metadata"], "same actual Python inode")
        state.update(status="PASS_INDEPENDENT_PRODUCT_V3_CI_SOURCE_AND_COLD_ONLY",
                     SOURCE=result["actual_CI_SOURCE"], cold=result["actual_CI_cold"],
                     complete_stage_result=result_info, full_inputs_unchanged=True,
                     expected_derivation_whole_bytes_equal=True,
                     product_files=261, auxiliary_files=9, fresh_objects=30, native_tools=31)
        C.save(output, "result.json", state)
        print(C.encoded(state).decode(), end="")
        return 0
    except BaseException as exc:
        state.update(status="FAIL_OR_UNCONFIRMED_INDEPENDENT_PRODUCT_V3_CI",
                     error_type=type(exc).__name__, error=str(exc), traceback=traceback.format_exc())
        C.save(output, "failure.json", state)
        print(C.encoded(state).decode(), end="")
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
