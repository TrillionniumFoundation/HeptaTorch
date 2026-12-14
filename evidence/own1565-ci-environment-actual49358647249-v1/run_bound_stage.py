#!/usr/bin/env python3
"""Run separately reviewed CI SOURCE/cold stages, with fresh environment and full original scope."""
import argparse
import copy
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

_COMMON_SHA = "1a3cf6de929a259cbbd7896f96607be4cdbd605ae3fe20b899bf6c1265824afb"
_WITNESS_SHA = "d6f1327dd2ecdbddd0e8a5c2780734316d030aef7f836281c955ed77ce4f30e1"
_CHILD_SHA = "7522405b60681be57ad8977707b331eca74470eaf5fd6a42aa05d2f3ee9b6d03"
_FROZEN_SHA = "e8f6dd489495f8cb022c5a6586b6fb6d2024a9b9cb33734c0defc93e4a17ea73"
HERE = Path(__file__).resolve().parent
BASE = Path("/home/qq/heptatorch-work/20261210-96be4b2d")
SOURCE_Q = BASE / "HeptaTorch/tools/current_runtime/tensor_rankn_overlap_view_vjp1565_source_gate_v3"
SOURCE_OUT = BASE / "tensor-rankn-overlap-view-vjp1565-draft-v1/source-v3"
MAX_LOG_BYTES = 67108864

def module(name, path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise RuntimeError("complete independent CI helper: " + str(path))
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result

C = module("heptatorch_ci_common", HERE / "ci_common.py", _COMMON_SHA)
C.regular(HERE / "environment_witness.py", {"sha256": _WITNESS_SHA})

def under_base(path):
    return C.relative(Path(path).relative_to(BASE).as_posix())

def mapped(layout, path, python):
    path = Path(path)
    if path == Path(python):
        return path
    return layout / under_base(path)

def check_derivation(args):
    raw, info = C.regular(args.derivation / "derivation.json",
                          {"sha256": args.derivation_sha256}, keep=True)
    record = C.decode(raw)
    C.need(record["schema"] == "heptatorch.own1565.independent-ci-environment-derivation.v2"
           and record["product_revision"] == "dual-closure-v3"
           and record["product_v2_to_v3_already_applied"] is True
           and record["generator"] == C.content_projection(C.regular(HERE / "derive_environment.py"))
           and record["status"] == "DERIVED_SOURCE_NOT_EXECUTED"
           and record["production_source_files"] == 261 and record["production_source_changes"] == 0
           and record["original_ai395_qualification_transferred"] is False,
           "whole reviewed independent derivation")
    C.need(C.census(args.derivation) == set(record["files"]) | {"derivation.json"},
           "complete derivation transport with no extra files")
    bodies = {}
    derivation_inputs = {}
    for name, spec in record["files"].items():
        bodies[name], derivation_inputs[name] = C.regular(args.derivation / C.relative(name),
                                C.identity_projection(spec), keep=True, single_link=True)
    frozen_raw = bodies["frozen-original-inputs.json"]
    C.need(C.sha(frozen_raw) == _FROZEN_SHA, "entire original scope input lock")
    frozen = C.decode(frozen_raw)
    original = C.decode(bodies["original/source-payload.json"])
    original_config = C.decode(bodies["original/source-config.json"])
    payload = C.decode(bodies["derived/source-payload.json"])
    config = C.decode(bodies["derived/source-config.json"])
    command = C.decode(bodies["derived/source-command.json"])
    environment = C.decode(bodies["actual-environment.json"])
    old_controller = bodies["original/source-controller.py"].decode()
    controller = bodies["derived/source-controller.py"].decode()
    C.need(C.apply_edits(old_controller, [record["original_controller_edit"]]) == controller
           and C.apply_edits(controller, [record["original_controller_edit"]], reverse=True) == old_controller,
           "full single-literal environment-only source controller inverse")
    controller_path = next(row["path"] for row in frozen["original_four_C"] if row["kind"] == "controller")
    C.need(frozen["product_revision"] == "dual-closure-v3"
           and frozen["original_source_request"]["args"] == ["-I", "-S", "-B", controller_path,
                               C.sha(bodies["original/source-config.json"])]
           and frozen["original_source_request"]["stdin"].encode() == bodies["original/source-config.json"],
           "original product v3 real-file request endpoints")
    C.need(command["args"] == ["-I", "-S", "-B", controller_path,
                               C.sha(bodies["derived/source-config.json"])]
           and command["stdin"].encode() == bodies["derived/source-config.json"]
           and command["cwd"] == str(BASE) and command["env"] == {}
           and command["timeout_seconds"] == 600 and command["cpu_quota_percent"] == 100
           and command["memory_max_bytes"] == 4294967296, "entire independently derived command")
    C.need(original["inline_files"] == payload["inline_files"] and len(payload["inline_files"]) == 30
           and original_config["copy_files"] == config["copy_files"] and len(config["copy_files"]) == 231,
           "all261 product sources unchanged")
    C.need(set(payload["auxiliary_files"]) == set(original["auxiliary_files"])
           and len(payload["auxiliary_files"]) == 9, "same nine auxiliary roles")
    for name in set(original["auxiliary_files"]) - {"source-controller.py", "source-controller-derivation.json"}:
        C.need(payload["auxiliary_files"][name] == original["auxiliary_files"][name],
               "complete unchanged original auxiliary: " + name)
    C.need(C.census(args.package) == set(frozen["source_files"]), "entire261 source transport")
    C.need(C.census(args.auxiliary) == set(frozen["auxiliary_files"]), "entire9 original auxiliary transport")
    for name, spec in frozen["source_files"].items():
        data, _ = C.regular(args.package / C.relative(name), C.content_projection(spec), keep=True)
        if name in original["inline_files"]:
            C.need(data == original["inline_files"][name]["text"].encode(), "all original inline bytes")
        else:
            C.need(all(spec[key] == original_config["copy_files"][name][key]
                       for key in ("bytes", "sha256", "git_blob_sha1", "mode", "path")),
                   "all original copy bindings")
    for name, spec in frozen["auxiliary_files"].items():
        data, _ = C.regular(args.auxiliary / C.relative(name), C.content_projection(spec), keep=True)
        C.need(data == original["auxiliary_files"][name]["text"].encode(), "all original auxiliary bytes")
    return record, info, bodies, frozen, payload, config, command, environment, derivation_inputs

def fresh_environment(args, output, environment, record):
    directory = output / "fresh-environment"
    C.need(not os.path.lexists(directory), "fresh independent environment output")
    argv = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
            str(HERE / "environment_witness.py"), "--phase", "after",
            "--output", str(directory), "--bootstrap", str(args.bootstrap),
            "--temporary", str(args.temporary), "--bootstrap-status", "success"]
    child_env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "LANG": "C",
                 "PYTHONDONTWRITEBYTECODE": "1"}
    for key in ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID",
                "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "RUNNER_OS", "RUNNER_ARCH",
                "RUNNER_NAME", "ImageOS", "ImageVersion"):
        if key in os.environ:
            child_env[key] = os.environ[key]
    process = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, timeout=600, env=child_env)
    C.put(output, "fresh-environment.stdout", process.stdout)
    C.put(output, "fresh-environment.stderr", process.stderr)
    C.save(output, "fresh-environment-launcher.json", dict(
        argv=argv, environment=child_env, exit_code=process.returncode,
        stdout=C.pin(process.stdout), stderr=C.pin(process.stderr),
        stdout_EOF=True, stderr_EOF=True))
    C.need(process.returncode == 0 and process.stderr == b"",
           "complete fresh standalone environment witness")
    fresh_raw, _ = C.regular(directory / "result.json", keep=True, single_link=True)
    fresh = C.decode(fresh_raw)
    C.need(C.decode(process.stdout) == fresh
           and fresh["status"] == "PASS_ACTUAL_CI_ENVIRONMENT_AND_PINNED_TOOLCHAIN"
           and fresh["errors"] == [], "actual complete fresh witness")
    runtime, toolchain = fresh["runtime"], fresh["toolchain"]
    C.need(runtime["compatibility_sha256"] == record["runtime_compatibility_sha256"]
           == environment["runtime"]["compatibility_sha256"],
           "entire actual Python/stdlib/host-tool environment matches reviewed witness")
    for label in ("compiler", "linker"):
        C.need(C.identity_projection(toolchain[label]["identity"]) ==
               C.identity_projection(environment["toolchain"][label]["identity"]),
               "fresh complete compiler/linker identity")
    return runtime, toolchain

def materialize(args, output, frozen, bodies, payload, config):
    layout = C.fresh_directory(output / "independent-layout")
    installed = {}
    for name, row in config["copy_files"].items():
        rel = under_base(row["path"])
        copy_info = C.copy_exact(args.package / name, layout, rel.as_posix(),
                                 C.content_projection(row), row["mode"])
        installed[row["path"]] = copy_info["destination"]
    contents = {
        "controller": bodies["derived/source-controller.py"],
        "derivation": bodies["derived/source-controller-derivation.json"],
        "payload": bodies["derived/source-payload.json"],
        # The old intent remains a byte-exact historical object; CI uses its own command.
        "intent": bodies["original/exact-source-intent.json"],
    }
    for row in frozen["original_four_C"]:
        raw = contents[row["kind"]]
        installed[row["path"]] = C.put(layout, under_base(row["path"]).as_posix(), raw, row["mode"])
    C.need(not (layout / under_base(SOURCE_Q)).exists()
           and not (layout / under_base(SOURCE_OUT)).exists(), "fresh SOURCE Q/O")
    C.save(output, "installed-inputs.json", installed)
    return layout, installed

def cli(output, name, argv, timeout=30):
    result = C.command(argv, timeout=timeout)
    C.save(output, name + ".json", result)
    C.need(result["returncode"] == 0, "independent CI administrative operation: " + name)
    return result

def mount_layout(output, layout, runtime):
    C.need(not os.path.lexists(BASE), "original path must be absent on independent runner")
    tools = runtime["host_tools"]
    sudo = tools["sudo"]["resolved_path"]
    install = tools["install"]["resolved_path"]
    mount = tools["mount"]["resolved_path"]
    cli(output, "create-independent-alias",
        [sudo, "-n", install, "-d", "-m", "0700", "-o", str(os.getuid()), "-g", str(os.getgid()), str(BASE)])
    C.need(BASE.is_dir() and not BASE.is_symlink() and not list(BASE.iterdir()), "fresh empty alias mountpoint")
    cli(output, "mount-independent-alias", [sudo, "-n", mount, "--bind", str(layout), str(BASE)])
    C.need((BASE.stat().st_dev, BASE.stat().st_ino) == (layout.stat().st_dev, layout.stat().st_ino),
           "same private layout inode at preserved absolute alias")
    C.put(output, "mountinfo-after-bind.txt", C.proc_text("/proc/self/mountinfo"))
    return sudo, tools["umount"]["resolved_path"]

def launch(output, label, request, runtime):
    phase = C.fresh_directory(output / label)
    request_raw = C.encoded(request)
    C.put(phase, "request.json", request_raw)
    C.put(phase, "stdin.bin", request["stdin"].encode())
    C.regular(HERE / "ci_stage_child.py", {"sha256": _CHILD_SHA})
    unit = "ht-own1565-ci-" + label.lower() + "-" + C.sha(str(phase).encode())[:24]
    tools = runtime["host_tools"]
    sudo, systemd_run = tools["sudo"]["resolved_path"], tools["systemd-run"]["resolved_path"]
    show = C.command([sudo, "-n", tools["systemctl"]["resolved_path"], "show",
                      unit + ".service", "--property=LoadState", "--value"])
    C.save(phase, "unit-before.json", show)
    C.need(show["stdout"].strip() == "not-found" and show["returncode"] in (0, 1),
           "fresh transient unit identity, never reconcile by a second launch")
    properties = {
        "Type": "exec", "User": str(os.getuid()), "Group": str(os.getgid()),
        "WorkingDirectory": str(BASE), "UMask": "0077", "CPUAccounting": "yes",
        "MemoryAccounting": "yes", "CPUQuota": "100%", "CPUQuotaPeriodSec": "100ms",
        "MemoryMax": str(request["memory_max_bytes"]), "MemorySwapMax": "0",
        "RuntimeMaxSec": str(request["timeout_seconds"]), "TimeoutStopSec": "15",
        "KillMode": "control-group"}
    argv = [sudo, "-n", systemd_run, "--unit=" + unit, "--wait", "--pipe", "--quiet"]
    argv.extend("--property=" + key + "=" + value for key, value in properties.items())
    argv.extend(["--", tools["env"]["resolved_path"], "-i", request["executable"],
                 "-I", "-S", "-B", str(HERE / "ci_stage_child.py"),
                 "--request", str(phase / "request.json"), "--request-sha256", C.sha(request_raw),
                 "--python-sha256", runtime["python"]["identity"]["sha256"],
                 "--receipt", str(phase / "child")])
    C.save(phase, "launch-intent.json", dict(argv=argv, unit=unit, properties=properties,
                                           source_request=C.pin(request_raw), retry_permitted=False))
    started = time.monotonic()
    streams = {}
    timed_out = False
    overflow = False
    stopped = False
    with open(phase / "stdin.bin", "rb") as stdin:
        process = subprocess.Popen(argv, stdin=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   cwd=output, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C", "LANG": "C"})
        C.save(phase, "first.json", dict(launcher_pid=process.pid, exact_argv=argv, unit=unit,
                                       started_monotonic=started, original_ai395_H=False))
        selector = selectors.DefaultSelector()
        handles = {}
        for name, pipe in (("stdout", process.stdout), ("stderr", process.stderr)):
            os.set_blocking(pipe.fileno(), False)
            selector.register(pipe, selectors.EVENT_READ, name)
            handles[name] = open(phase / ("start." + name), "xb")
            streams[name] = dict(bytes=0, EOF=False, fully_stored=True)
        try:
            while selector.get_map():
                elapsed = time.monotonic() - started
                if not stopped and (elapsed > request["timeout_seconds"] + 30 or overflow):
                    timed_out = elapsed > request["timeout_seconds"] + 30
                    stop = C.command([sudo, "-n", tools["systemctl"]["resolved_path"],
                                      "stop", unit + ".service"], timeout=30)
                    C.save(phase, "bounded-stop.json", stop)
                    stopped = True
                    if stop["returncode"] != 0:
                        process.kill()
                if elapsed > request["timeout_seconds"] + 120:
                    raise RuntimeError("original transient service termination unconfirmed")
                for key, _ in selector.select(0.25):
                    data = os.read(key.fileobj.fileno(), 65536)
                    name = key.data
                    if not data:
                        streams[name]["EOF"] = True
                        selector.unregister(key.fileobj)
                        key.fileobj.close()
                        continue
                    if streams[name]["bytes"] <= MAX_LOG_BYTES:
                        handles[name].write(data)
                        streams[name]["bytes"] += len(data)
                    else:
                        streams[name]["fully_stored"] = False
                    if streams[name]["bytes"] > MAX_LOG_BYTES:
                        overflow = True
            exit_code = process.wait(timeout=30)
        finally:
            selector.close()
            for stream in handles.values():
                stream.flush()
                os.fsync(stream.fileno())
                stream.close()
    for name in streams:
        streams[name]["stored"] = C.regular(phase / ("start." + name))
    terminal = dict(launcher_pid=process.pid, unit=unit, exit_code=exit_code,
                    timed_out=timed_out, log_bound_exceeded=overflow,
                    elapsed_seconds=time.monotonic()-started, streams=streams)
    C.save(phase, "terminal.json", terminal)
    C.need(exit_code == 0 and not timed_out and not overflow
           and all(row["EOF"] and row["fully_stored"] for row in streams.values()),
           "one original independent CI launcher completed with complete streams")
    child_raw, child_info = C.regular(phase / "child/terminal.json", keep=True, single_link=True)
    child = C.decode(child_raw)
    C.need(child["status"] == "PASS_ONE_INDEPENDENT_CI_CHILD"
           and child["child_exit_code"] == 0 and child["request"]["sha256"] == C.sha(request_raw)
           and child["exact_argv"] == [request["executable"], *request["args"]]
           and child["exact_stdin"] == C.pin(request["stdin"].encode()),
           "full child request/terminal/resource evidence")
    C.need((phase / "start.stderr").read_bytes() == b"", "complete successful stage stderr empty")
    return phase, dict(launcher=terminal, child=child_info)

def verify_source(layout, frozen, payload, command, phase):
    root = layout / under_base(SOURCE_OUT)
    report_raw, report_info = C.regular(root / "report.json", keep=True)
    report = C.decode(report_raw)
    C.need(C.decode((phase / "start.stdout").read_bytes()) == report,
           "complete SOURCE stdout and physical report JSON equivalence")
    C.need(report["status"] == "PASS_OVERLAP_VJP1565_COMPLETE_STAGE_INVERSES_FIXED_PARSER_PARTITION_AND18_SOURCE_IDENTITIES_ONLY",
           "complete SOURCE-only result")
    C.need(report["functions"] == 1565 and report["source_sha256"] == frozen["candidate"]["sha256"]
           and report["source_bytes"] == frozen["candidate"]["bytes"]
           and report["source_contract_sha256"] == frozen["source_contract_sha256"]
           and report["source_build_contract_sha256"] == frozen["source_build_contract_sha256"],
           "original complete SOURCE/build/candidate identities")
    for key, value in frozen["source_counts"].items():
        C.need(report[key] == value, "original full SOURCE denominator: " + key)
    for key in ("compiler_executed", "native_executed", "Torch_executed", "reference_executed",
                "HIA_interpreted", "old_qualification_transferred", "full_upstream_contract_qualified"):
        C.need(report[key] is False, "SOURCE execution boundary")
    C.need(report["all_inputs_unchanged"] and report["fixed_limits"] == frozen["limits"]
           and report["fixed_limits"]["parameters"] == 16,
           "all original functional gates and limits retained")
    C.need(len(report["outputs"]) == 15, "all15 whole SOURCE outputs")
    outputs = {}
    for name, row in report["outputs"].items():
        C.need(row["path"] == str(SOURCE_OUT / C.relative(name)), "declared output absolute alias")
        outputs[name] = C.regular(root / name, row, single_link=True)
    partition = C.decode(C.regular(root / "partition/manifest.json", keep=True)[0])
    C.need(partition == frozen["expected_partition_manifest"], "all30 exact partition descriptions")
    for entry in partition["units"]:
        outputs["partition/" + entry["path"]] = C.regular(
            root / "partition" / entry["path"], {"sha256": entry["sha256"]}, single_link=True)
    outputs["partition/runtime.hepta"] = C.regular(
        root / "partition/runtime.hepta", frozen["candidate"], single_link=True)
    outputs["report.json"] = report_info
    for name, row in payload["auxiliary_files"].items():
        outputs[name] = C.regular(root / C.relative(name), row, single_link=True)
    C.need(C.census(root) == set(outputs), "entire55 independent SOURCE output files")
    C.need(len(outputs) == 55, "complete SOURCE output denominator")
    source_root = layout / under_base(SOURCE_Q)
    C.need(C.census(source_root) == set(frozen["source_files"]), "entire261 installed source census")
    for name, row in frozen["source_files"].items():
        C.regular(source_root / C.relative(name), row, single_link=True)
    package = C.decode(C.regular(root / "package-source-manifest.json", keep=True)[0])
    C.need(len(package) == 261 and len({row["path"] for row in package}) == 261,
           "complete physical package manifest")
    for row in package:
        expected = frozen["source_files"][row["path"]]
        C.need(row["source_path"] == str(SOURCE_Q / row["path"])
               and all(row[key] == expected[key] for key in ("bytes", "sha256", "git_blob_sha1", "mode")),
               "all261 package manifest endpoints")
    regression = C.decode(C.regular(root / "block-parameter-regression.json", keep=True)[0])
    C.need(regression["fixed_parameter_limit"] == 16
           and regression["refusal"]["message"] == "block exceeds parameter limit: rankn_overlap_view_vjp_fill"
           and regression["compiler_executed"] is False and regression["HIA_executed"] is False,
           "retained exact17-parameter negative case")
    identities = C.decode(C.regular(root / "function-identities.json", keep=True)[0])
    C.need(len(identities) == 1565 and len({row["name"] for row in identities}) == 1565
           and sum(row["unchanged"] for row in identities) == 1547
           and sum(row["added"] for row in identities) == 10
           and sum(not row["unchanged"] and not row["added"] for row in identities) == 8,
           "all1565 function identities/1547 unchanged/10 added/8 revised")
    inventory = C.decode(C.regular(root / "input-inventory.json", keep=True)[0])
    bound_inputs = {}
    for name, row in inventory.items():
        path = mapped(layout, name, command["executable"])
        bound_inputs[name] = C.regular(path, row, single_link=name != command["executable"])
    C.need(command["executable"] in bound_inputs
           and bound_inputs[command["executable"]]["sha256"] ==
               C.regular(Path(command["executable"]))["sha256"],
           "fresh independently witnessed Python is included in SOURCE inventory")
    return dict(schema="heptatorch.own1565.ci-source-verification.v1", report=report_info,
                outputs=outputs, source_inputs=bound_inputs, functions=1565, source_files=261,
                source_variants=18, identity_refusals=36, typed_SSA_bodies=18,
                fixed_parser_regression_refusals=1, output_files=55, partition_units=30,
                original_ai395_qualification_transferred=False, native_numerical_qualification=False)

def verify_cold(layout, frozen, cold, phase):
    import struct
    raw, metadata = C.regular(cold / "build.json", keep=True)
    report = C.decode(raw)
    C.need(report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["functions"] == 1565
           and report["source_sha256"] == frozen["candidate"]["sha256"]
           and report["units_planned"] == 30 and report["limits"] == frozen["limits"],
           "independent own1565 complete cold report")
    for key in ("objects_reused", "historical_runtime_executed", "result_executable_executed",
                "torch_executed", "runtime_qualified", "full_pytorch_rewrite_complete"):
        C.need(report[key] is False, "no inherited or numerical qualification")
    C.need(report["all_inputs_unchanged"] is True
           and report["compiler_sha256"] == frozen["compiler_sha256"]
           and report["linker_sha256"] == frozen["linker_sha256"], "whole cold tool/input identities")
    units = frozen["expected_partition_manifest"]["units"]
    names = [row["name"] for row in units]
    C.need(len(names) == len(set(names)) == 30 and len(report["units"]) == 30,
           "exact30 fresh object files")
    processes = report["processes"]
    C.need([row["name"] for row in processes] == names + ["link"], "all31 ordered original compiler/linker children")
    expected_files = {"build.json", "manifest.json", "runtime.hepta", "link.request.bin", "link.stderr",
                      "heptatorch", "toolchain/stack-module-compiler", "toolchain/stack-linker-session"}
    objects = []
    for index, (expected, unit) in enumerate(zip(units, report["units"])):
        name = expected["name"]
        C.need(unit["name"] == name and unit["source_sha256"] == expected["sha256"], "ordered exact unit")
        source, _ = C.regular(cold / (name + ".hepta"), {"sha256": expected["sha256"]}, keep=True)
        obj, info = C.regular(cold / (name + ".o"), keep=True)
        C.need(info["bytes"] == unit["object_bytes"] and info["sha256"] == unit["object_sha256"],
               "entire new object bytes")
        row = processes[index]
        C.need(row["input_bytes"] == len(source) and row["input_sha256"] == C.sha(source)
               and row["stdout_bytes"] == len(obj) and row["stdout_sha256"] == C.sha(obj),
               "complete original compiler request and stdout")
        objects.append(obj)
        expected_files.update({name + ".hepta", name + ".o", name + ".stderr"})
    link = b"HIACGS01" + struct.pack("<3Q", 30, 4, 0) + b"step"
    link += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    C.need((cold / "link.request.bin").read_bytes() == link, "entire real link input")
    image, image_info = C.regular(cold / "heptatorch", keep=True)
    C.need(image_info["mode"] == 0o500 and image_info["bytes"] == report["native_bytes"]
           and image_info["sha256"] == report["native_sha256"], "actual unexecuted product ELF")
    C.need(processes[-1]["input_bytes"] == len(link) and processes[-1]["input_sha256"] == C.sha(link)
           and processes[-1]["stdout_bytes"] == len(image)
           and processes[-1]["stdout_sha256"] == C.sha(image), "complete original linker streams")
    for row in processes:
        C.need(row["started"] is True and row["exit_code"] == 0
               and row["stdout_EOF"] is True and row["stderr_EOF"] is True
               and not row.get("timed_out", False) and row["stderr_bytes"] == 0
               and row["stderr_sha256"] == C.sha(b"")
               and (cold / (row["name"] + ".stderr")).read_bytes() == b"",
               "all31 terminal states and complete dual EOF")
    C.need(C.census(cold) == expected_files and len(expected_files) == 98, "complete98 cold outputs")
    C.need(len(report["inputs"]) == 36, "whole36 builder inputs")
    for name, row in report["inputs"].items():
        C.regular(layout / under_base(name), row)
    summary = C.decode((phase / "start.stdout").read_bytes())
    C.need(summary == {key: report[key] for key in
                       ("status", "source_sha256", "functions", "units_planned", "native_sha256")}
                      | {"runtime_qualified": False}, "whole cold stdout summary")
    C.need(report["stack"]["maximum_path_bytes"] <= frozen["limits"]["stack_path_bytes"],
           "unchanged fixed stack budget")
    return dict(schema="heptatorch.own1565.ci-cold-verification.v1",
                report=metadata, executable=image_info, objects=30, tool_processes=31,
                outputs={name: C.regular(cold / name) for name in sorted(expected_files)},
                original_builder_inputs=report["inputs"], numerical_qualification=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("derivation", "package", "auxiliary", "bootstrap", "temporary", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--derivation-sha256", required=True,
                        help="ROOT-reviewed derivation.json whole SHA, produced only after an actual witness")
    parser.add_argument("--stage", choices=("source", "source-cold"), required=True)
    args = parser.parse_args()
    os.umask(0o077)
    C.need(sys.platform == "linux" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and sys.flags.optimize == 0, "isolated actual independent CPython3.12")
    for name in ("derivation", "package", "auxiliary", "bootstrap", "temporary", "output"):
        setattr(args, name, getattr(args, name).absolute())
    output = C.fresh_directory(args.output)
    result = dict(schema="heptatorch.own1565.independent-ci-result.v2",
                  status="STARTED", stage=args.stage, actual_CI_SOURCE=None, actual_CI_cold=None,
                  actual_CI_native=None, native_qualification=False, Torch_executed=False,
                  original_ai395_H_replayed=False, original_ai395_qualification_transferred=False,
                  original_controller_bytes_preserved_in_derivation=True,
                  product_revision="dual-closure-v3", production_source_changes=0,
                  adapter_sources={name: C.regular(HERE / name) for name in
                      ("ci_common.py", "environment_witness.py", "ci_stage_child.py", "run_bound_stage.py")},
                  run={key: os.environ.get(key) for key in
                       ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_JOB")})
    C.save(output, "initial.json", result)
    mounted = None
    failed = False
    try:
        gate = C.disk(output)
        C.save(output, "actual-disk-before-materialization.json", gate)
        C.need(gate["passed"], "actual statvfs gate before CI input installation")
        record, record_info, bodies, frozen, payload, config, command, environment, derivation_inputs = check_derivation(args)
        result["complete_derivation"] = record_info
        result["current_derivation_input_metadata"] = derivation_inputs
        runtime, toolchain = fresh_environment(args, output, environment, record)
        C.need(command["executable"] == runtime["python"]["resolved_path"], "same measured current Python path")
        result["fresh_runtime_compatibility_sha256"] = runtime["compatibility_sha256"]
        layout, installed = materialize(args, output, frozen, bodies, payload, config)
        mounted = mount_layout(output, layout, runtime)
        gate = C.disk(layout)
        C.save(output, "actual-disk-before-SOURCE.json", gate)
        C.need(gate["passed"], "actual16GiB gate remains satisfied immediately before SOURCE")
        source_phase, result["SOURCE_process"] = launch(output, "SOURCE", command, runtime)
        source_verification = verify_source(layout, frozen, payload, command, source_phase)
        result["actual_CI_SOURCE"] = C.save(output, "SOURCE-verification.json", source_verification)
        if args.stage == "source-cold":
            tool_paths = {}
            for label, name, expected in (
                ("compiler", "stack-module-compiler", frozen["compiler_sha256"]),
                ("linker", "stack-linker-session", frozen["linker_sha256"])):
                path = Path(toolchain[label]["path"])
                rel = Path("independent-ci-tools") / name
                installed[str(BASE / rel)] = C.copy_exact(
                    path, layout, rel.as_posix(), {"sha256": expected}, 0o500)["destination"]
                tool_paths[label] = str(BASE / rel)
            gate = C.disk(layout)
            C.save(output, "actual-disk-before-cold.json", gate)
            C.need(gate["passed"], "unchanged actual minimum17179869184 before cold")
            for name, row in source_verification["source_inputs"].items():
                C.regular(mapped(layout, name, command["executable"]), row)
            for name, row in source_verification["outputs"].items():
                C.regular(layout / under_base(SOURCE_OUT) / name, row, single_link=True)
            builder_name = "portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/build_portable.py"
            builder = SOURCE_OUT / builder_name
            C.regular(layout / under_base(builder), frozen["auxiliary_files"][builder_name])
            cold_path = BASE / "independent-ci-own1565-cold"
            C.need(not (layout / under_base(cold_path)).exists(), "fresh independent cold output")
            cold_command = dict(
                schema="heptatorch.own1565.independent-ci-cold-command.v1",
                executable=command["executable"],
                args=["-I", "-S", "-B", str(builder),
                      "--manifest", str(SOURCE_OUT / "partition/manifest.json"),
                      "--source-root", str(SOURCE_OUT / "partition"),
                      "--compiler", tool_paths["compiler"], "--linker", tool_paths["linker"],
                      "--output", str(cold_path)],
                cwd=str(BASE), stdin="", env={}, timeout_seconds=3600,
                cpu_quota_percent=100, memory_max_bytes=17179869184,
                authority="new CI portable-builder run; never an original ai395 cold SDK")
            cold_phase, result["cold_process"] = launch(output, "cold", cold_command, runtime)
            cold_verification = verify_cold(layout, frozen, layout / under_base(cold_path), cold_phase)
            result["actual_CI_cold"] = C.save(output, "cold-verification.json", cold_verification)
        # Source, helpers and all current inputs are fully read again after the last child.
        for name, row in installed.items():
            C.regular(layout / under_base(name), row, single_link=True)
        for name, row in source_verification["source_inputs"].items():
            C.regular(mapped(layout, name, command["executable"]), row)
        for name, row in source_verification["outputs"].items():
            C.regular(layout / under_base(SOURCE_OUT) / name, row, single_link=True)
        for name, row in frozen["source_files"].items():
            C.regular(layout / under_base(SOURCE_Q) / name, row, single_link=True)
        for name, row in derivation_inputs.items():
            current = C.regular(args.derivation / C.relative(name), row, single_link=True)
            C.need(current["physical_metadata"] == row["physical_metadata"],
                   "all current derivation inputs remained physically unchanged")
        final_derivation = C.regular(args.derivation / "derivation.json", record_info, single_link=True)
        C.need(final_derivation["physical_metadata"] == record_info["physical_metadata"],
               "exact current derivation manifest remained unchanged")
        finish = C.fresh_directory(output / "finish-environment")
        fresh_environment(args, finish, environment, record)
        result.update(status="PASS_INDEPENDENT_CI_SOURCE_AND_COLD_ONLY" if args.stage == "source-cold"
                      else "PASS_INDEPENDENT_CI_SOURCE_ONLY",
                      all_frozen_product_inputs_unchanged=True,
                      source_files=261, source_variants=18, identity_refusals=36,
                      typed_SSA_bodies=18, fixed_parser_regression_refusals=1,
                      fixed_limits=frozen["limits"],
                      fresh_object_count=30 if args.stage == "source-cold" else 0,
                      native_tool_processes=31 if args.stage == "source-cold" else 0,
                      result_ELF_executed=False)
    except BaseException as exc:
        failed = True
        result.update(status="FAIL_OR_UNCONFIRMED_INDEPENDENT_CI_STAGE",
                      error_type=type(exc).__name__, error=str(exc), traceback=traceback.format_exc())
    finally:
        if mounted is not None:
            sudo, umount = mounted
            try:
                cli(output, "unmount-independent-alias", [sudo, "-n", umount, str(BASE)], timeout=30)
                C.need(not list(BASE.iterdir()), "empty unmounted alias; actual files remain in independent artifact")
                result["alias_unmounted"] = True
            except BaseException:
                failed = True
                result["status"] = "FAIL_OR_UNCONFIRMED_INDEPENDENT_CI_STAGE"
                result["unmount_traceback"] = traceback.format_exc()
    result["disk_after"] = C.disk(output)
    C.save(output, "result.json", result)
    print(C.encoded(result).decode(), end="")
    return 1 if failed else 0

if __name__ == "__main__":
    raise SystemExit(main())
