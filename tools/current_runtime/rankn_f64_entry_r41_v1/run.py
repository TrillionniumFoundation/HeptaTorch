#!/usr/bin/env python3
"""Restore, cold-build and qualify the explicit F64 rank-N candidate.

This entry never edits live bindings or regenerates a numerical expectation.
Every executed phase has its complete request, streams and owned-process
supervision receipt saved before the next phase is admitted.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import stat
import sys
import time
import traceback
import types


CAPACITY = "tools/current_runtime/f64_numeric_capacity_r40_v1"
CAPACITY_INPUTS = "816c2ed1bdbdd096b29f0c6fa6e19cd0b73a01e72a78513c35e79b2c86616840"
CAPACITY_EVIDENCE = "7424601e27ce495f07b5f542bf8d00dfb18fdbd3f23e1f3dc77dc0b1acf9dbb6"
REFERENCE = "tools/current_runtime/rankn_strided_public_ad_r40_v1"
REFERENCE_EVIDENCE = "74010abe7cc232552a9c94c337fbd817c8404484b31b9184f46bc4e5f031e914"
REFERENCE_CASES = "f489ce37421847c56354d439236ecd483ab1cd38e0e0d620bfb600c769e6c3d1"
NATIVE_PATCH = "tools/current_runtime/rankn_f64_tracked_r41_v1"
FRONTEND = "tools/current_runtime/rankn_f64_frontend_r41_v1"
REGRESSION = "tools/current_runtime/rankn_f64_regression_r41_v1"
ENTRY = "tools/current_runtime/rankn_f64_entry_r41_v1"
SOURCE = "tools/current_runtime/source"
SUPERVISOR = "tools/current_runtime/grad_owned_f64_dag_r39_v1/process_supervisor.py"
SUPERVISOR_PIN = {"bytes": 29904, "sha256": "6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def direct(value):
    path = Path(value)
    require(path.is_absolute() and ".." not in path.parts and str(path) == str(value),
            "absolute canonical path required: " + str(value))
    require(not any(item.is_symlink() for item in (path, *path.parents)),
            "symbolic links are not accepted: " + str(path))
    return path


def read(path, expected=None):
    path = direct(path)
    before = path.stat()
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
            "single-link regular input required: " + str(path))
    raw = path.read_bytes()
    after = path.stat()
    physical = {key: str(getattr(before, key)) for key in FIELDS}
    require(physical == {key: str(getattr(after, key)) for key in FIELDS}
            and len(raw) == before.st_size, "input changed while reading: " + str(path))
    identity = {"path": str(path), **pin(raw), "physical": physical}
    if expected is not None:
        require(identity["sha256"] == expected["sha256"]
                and ("bytes" not in expected or identity["bytes"] == expected["bytes"]),
                "input bytes differ: " + str(path))
    return raw, identity


def put(path, raw):
    path = direct(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        require(stream.write(raw) == len(raw), "short output write")
        stream.flush()
        os.fsync(stream.fileno())
    actual, identity = read(path)
    require(actual == raw, "output readback differs: " + str(path))
    return identity


def load_module(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


class PhaseFailure(RuntimeError):
    def __init__(self, phase, receipt):
        self.phase, self.receipt = phase, receipt
        super().__init__("phase failed: " + phase + "; status=" + str(receipt.get("status"))
                         + "; exit=" + str(receipt.get("exit_code")))


class EntryRun:
    def __init__(self, args):
        self.args, self.started, self.inputs = args, time.monotonic(), {}
        self.python = [sys.executable, "-I", "-S", "-B"]
        self.report = {"schema": "heptatorch.rankn-f64.end-to-end.r41.v1", "status": "RUNNING",
                       "started_utc": datetime.now(timezone.utc).isoformat(), "phases": [],
                       "supervisor_children": args.supervisor_children,
                       "default_runtime_promoted": False, "live_bindings_changed": False,
                       "torch_executed": False, "whole_pytorch_rewrite_complete": False}

    def save(self):
        self.report["elapsed_seconds"] = time.monotonic() - self.started
        raw = encoded(self.report)
        temporary = self.args.output / ".report.json.next"
        put(temporary, raw)
        os.replace(temporary, self.args.output / "report.json")
        require(read(self.args.output / "report.json")[0] == raw, "report readback differs")

    def phase(self, name, argv):
        folder = self.args.output / "phases" / name
        folder.mkdir(parents=True, exist_ok=False)
        request = {"argv": [str(item) for item in argv], "cwd": str(self.args.output),
                   "environment": {"PATH": ""}, "stdin_bytes": 0,
                   "timeout_seconds": self.args.timeout, "automatic_retry": False,
                   "supervisor_children": self.args.supervisor_children,
                   "stream_kind": "distinct regular files"}
        put(folder / "request.json", encoded(request))
        started = time.monotonic()
        stdout = stderr = None
        receipt = {"status": "ENTRY_EXCEPTION", "exit_code": None, "started": False,
                   "cleanup_complete": False, "all_owned_children_reaped": False,
                   "supervisor_reaped": False, "all_child_stream_descriptors_closed": False}
        error = None
        try:
            with (folder / "stdout.bin").open("xb") as stdout, (folder / "stderr.bin").open("xb") as stderr:
                previous_cwd = Path.cwd()
                try:
                    os.chdir(self.args.output)
                    receipt = self.supervisor.supervise(request["argv"], stdout, stderr, self.args.timeout)
                finally:
                    os.chdir(previous_cwd)
                    for stream in (stdout, stderr):
                        stream.flush()
                        os.fsync(stream.fileno())
        except BaseException as exception:
            error = {"type": type(exception).__name__, "message": str(exception),
                     "traceback": traceback.format_exc()}
        put(folder / "supervision.json", encoded(receipt))
        terminal = {"schema": "heptatorch.rankn-f64-entry.phase-terminal.r41.v1",
                    "exit_code": receipt.get("exit_code"), "started": receipt.get("started", False),
                    "timed_out": receipt.get("timed_out", False),
                    "supervisor_status": receipt.get("status"),
                    "entry_streams_closed": bool(stdout is not None and stderr is not None
                                                  and stdout.closed and stderr.closed),
                    "process_stopped": bool(receipt.get("all_owned_children_reaped") is True
                                             and receipt.get("supervisor_reaped") is True),
                    "cleanup_complete": receipt.get("cleanup_complete", False),
                    "all_child_stream_descriptors_closed": receipt.get("all_child_stream_descriptors_closed", False),
                    "native_pipe_eof_evidence_location": "inner native transport reports",
                    "entry_regular_files_are_not_pipe_eof_evidence": True,
                    "elapsed_seconds": time.monotonic() - started, "exception": error}
        passed = (error is None and receipt.get("status") == "PASS"
                  and type(receipt.get("exit_code")) is int and receipt["exit_code"] == 0
                  and receipt.get("started") is True and not receipt.get("timed_out", False)
                  and terminal["entry_streams_closed"] and terminal["process_stopped"]
                  and terminal["cleanup_complete"] is True
                  and terminal["all_child_stream_descriptors_closed"] is True)
        terminal["status"] = "PASS" if passed else "FAILURES_PRESERVED"
        put(folder / "terminal.json", encoded(terminal))
        files = {}
        for filename in ("request.json", "supervision.json", "terminal.json", "stdout.bin", "stderr.bin"):
            path = folder / filename
            if path.exists():
                files[filename] = self.checked(path)[1]
        self.report["phases"].append({"name": name, "status": terminal["status"], "files": files,
                                       "exit_code": terminal["exit_code"],
                                       "elapsed_seconds": terminal["elapsed_seconds"]})
        self.save()
        print(json.dumps({"phase": name, "status": terminal["status"],
                          "exit_code": terminal["exit_code"], "timed_out": terminal["timed_out"]},
                         sort_keys=True), flush=True)
        if not passed:
            raise PhaseFailure(name, receipt)
        return folder

    def checked(self, path, expected=None):
        raw, identity = read(path, expected)
        previous = self.inputs.get(str(path))
        require(previous is None or previous == identity,
                "accepted bytes or nine physical fields changed: " + str(path))
        self.inputs[str(path)] = identity
        return raw, identity

    def json_report(self, path, expected=None):
        raw, identity = self.checked(path, expected)
        value = json.loads(raw)
        require(isinstance(value, dict), "JSON object required: " + str(path))
        return value, identity

    def preflight(self):
        repo = self.args.repository
        require(repo / ENTRY / "run.py" == Path(__file__).absolute(),
                "execute the entry belonging to the selected repository")
        self.capacity, capacity_pin = self.json_report(repo / CAPACITY / "INPUTS.json",
                                                       {"sha256": CAPACITY_INPUTS})
        self.checked(repo / CAPACITY / "EVIDENCE_INPUTS.json", {"sha256": CAPACITY_EVIDENCE})
        self.checked(repo / REFERENCE / "EVIDENCE_INPUTS.json", {"sha256": REFERENCE_EVIDENCE})
        for name in ("restore.py", "public_common.py", "invoke_json.py", "placement.py",
                     "placement-input.json", "restore_evidence.py"):
            self.checked(repo / CAPACITY / name, self.capacity["files"][name])
        native_index, native_index_pin = self.json_report(repo / NATIVE_PATCH / "INPUTS.json")
        require(set(native_index["files"]) == {"apply.py", "CONTRACT.json", "functions.json",
                                               "manifest-before.json", "manifest-after.json", "unit-layout.json.gz.b64"},
                "complete six-file static native apply package")
        for name, identity in native_index["files"].items():
            self.checked(repo / NATIVE_PATCH / name, identity)
        groups = {NATIVE_PATCH: ("self_mul_patch.py",),
                  FRONTEND: ("apply.py", "before-index.json", "after-index.json",
                             "self_mul.py", "self-mul-after-index.json"),
                  REGRESSION: ("run.py", "reduce.py", "freeze_reduce.py", "reduction-fixtures.json",
                               "fixture-recovery.json", "seed_controls.py", "self_mul_controls.py"),
                  ENTRY: ("run.py", "qualify.py", "legacy.py", "restore_tools.py",
                          "runtime_template.py", "python_template.py", "example_template.py", "test_launcher.py"),
                  REFERENCE: ("restore_evidence.py",)}
        for directory, names in groups.items():
            for name in names:
                self.checked(repo / directory / name)
        self.report["fixed_inputs"] = {"capacity_index": capacity_pin,
                                       "native_package_index": native_index_pin,
                                       "capacity_evidence_sha256": CAPACITY_EVIDENCE,
                                       "reference_evidence_sha256": REFERENCE_EVIDENCE,
                                       "reference_case_results_sha256": REFERENCE_CASES}
        self.save()

    def tools(self):
        args = self.args
        if args.compiler is None:
            self.phase("restore-native-tools", self.python + [args.repository / ENTRY / "restore_tools.py",
                       "--repository", args.repository, "--output", args.output / "toolchain"])
            compiler = args.output / "toolchain/stack-module-compiler"
            linker = args.output / "toolchain/stack-linker-session"
            self.json_report(args.output / "toolchain/toolchain.json")
        else:
            compiler, linker = args.compiler, args.linker
        identities = {}
        for name, path in (("compiler", compiler), ("linker", linker)):
            identities[name] = self.checked(path, self.capacity["tools"][name])[1]
            require(os.access(path, os.X_OK), "native tool must be executable: " + str(path))
        self.report["tools"] = identities
        self.save()
        return compiler, linker

    def cold_result(self):
        native = self.args.output / "native"
        build, build_pin = self.json_report(native / "build.json")
        manifest, manifest_pin = self.json_report(native / "manifest.json")
        runtime, runtime_pin = self.checked(native / "runtime.hepta")
        image, image_pin = self.checked(native / "heptatorch",
                                        {"bytes": build["native_bytes"], "sha256": build["native_sha256"]})
        require(build["schema"] == "heptatorch.complete-runtime-build.v1"
                and build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["all_inputs_unchanged"] is True
                and build["objects_reused"] is False and build["link_exit"] == 0,
                "complete fresh native cold build required")
        require(build["units_planned"] == len(build["units"]) == 42 and len(build["processes"]) == 43,
                "all forty-two compiler processes and one linker must run")
        require(build["limits"] == self.capacity["limits"] and len(build["limits"]) == 14,
                "all fourteen original limits must remain fixed")
        require(build["compiler_sha256"] == self.capacity["tools"]["compiler"]["sha256"]
                and build["linker_sha256"] == self.capacity["tools"]["linker"]["sha256"]
                and build["stack_inspector_sha256"] == self.capacity["source_outputs"]["tools/stack_budget/inspect_stack.py"]["sha256"],
                "fixed native compiler, linker and stack inspector")
        for path, expected in build["inputs"].items():
            self.checked(Path(path), expected)
        require(manifest_pin["sha256"] == build["manifest_sha256"]
                and runtime_pin["sha256"] == build["source_sha256"] == manifest["runtime"]["sha256"],
                "whole runtime and manifest must match the cold products")
        require(build["functions"] == build["complete_core_bodies_matched"] == manifest["runtime"]["functions"]
                and runtime.count(b"\nfn ") == build["functions"] and build["functions"] >= 3941,
                "complete function-body inventory must match")
        require(all(build[key] == manifest["runtime"][key] for key in ("blocks", "instructions")),
                "complete block and instruction census must match")
        units = {item["name"]: item for item in build["units"]}
        manifest_units = {item["name"]: item for item in manifest["units"]}
        processes = {item["name"]: item for item in build["processes"]}
        require(len(units) == len(manifest_units) == 42 and len(processes) == 43
                and set(units) == set(manifest_units) and set(processes) == set(units) | {"link"},
                "unique complete units and native processes required")
        for name, unit in units.items():
            require(Path(name).name == name and name not in ("", ".", ".."), "single unit basename")
            require(unit["source_sha256"] == manifest_units[name]["sha256"]
                    and unit["compiler_exit"] == unit["compiler_stderr_bytes"] == 0,
                    "successful compiler and complete source identity")
            self.checked(native / (name + ".hepta"), {"sha256": unit["source_sha256"]})
            self.checked(native / (name + ".o"), {"bytes": unit["object_bytes"], "sha256": unit["object_sha256"]})
        for name, process in processes.items():
            require(process["started"] is True and type(process["exit_code"]) is int
                    and process["exit_code"] == 0 and process["stdout_EOF"] is True
                    and process["stderr_EOF"] is True and process["stderr_bytes"] == 0
                    and not process.get("timed_out", False), "every native compiler/linker stream must complete")
            input_name, output_name = (("link.request.bin", "heptatorch") if name == "link"
                                       else (name + ".hepta", name + ".o"))
            self.checked(native / input_name, {"bytes": process["input_bytes"], "sha256": process["input_sha256"]})
            self.checked(native / output_name, {"bytes": process["stdout_bytes"], "sha256": process["stdout_sha256"]})
            self.checked(native / (name + ".stderr"), {"bytes": process["stderr_bytes"], "sha256": process["stderr_sha256"]})
        limits, stack = build["limits"], build["stack"]
        require(image[:6] == b"\x7fELF\x02\x01" and len(image) <= limits["image_bytes"],
                "bounded complete native ELF image required")
        require(stack["maximum_path_bytes"] <= limits["stack_path_bytes"]
                and stack["required_stack_bytes"] <= limits["stack_bytes"]
                and stack["required_stack_bytes"] == stack["maximum_path_bytes"] + limits["stack_reserve_bytes"]
                and stack["reserved_helper_and_startup_bytes"] == limits["stack_reserve_bytes"],
                "original whole-native stack admission required")
        products = {"build": build_pin, "manifest": manifest_pin, "runtime": runtime_pin, "image": image_pin}
        self.report.update(products=products, native_compilations=42, native_links=1,
                           functions=build["functions"], original_limits_retained=True)
        self.save()
        return products

    def client(self):
        modules, _ = self.json_report(self.args.repository / FRONTEND / "self-mul-after-index.json")
        folder = self.args.output / "client/heptatorch"
        require(len(modules) == 13 and {path.name for path in folder.iterdir()} == set(modules),
                "exact complete thirteen-module paired client")
        for name, expected in modules.items():
            require(Path(name).name == name and name.endswith(".py"), "client module basename")
            self.checked(folder / name, expected)
        return modules

    def regression(self, script, output_name, count, products):
        output = self.args.output / output_name
        self.phase(output_name, self.python + [self.args.repository / REGRESSION / script,
                   "--client", self.args.output / "client", "--binary", self.args.output / "native/heptatorch",
                   "--expected-image-sha256", products["image"]["sha256"], "--output", output])
        report, identity = self.json_report(output / "report.json")
        require(report["status"] == "PASS" and report["cases"] == report["passed"] == count
                and report["failed"] == 0 and report["complete_population"] is True
                and len(report["results"]) == count,
                "complete independent population must pass: " + output_name)
        require(report["image"] == {key: products["image"][key] for key in ("bytes", "sha256")}
                and report["client"] == self.client(), "same native image and complete client: " + output_name)
        require(all(row["status"] == "PASS" and row["lifetime"]["status"] == "PASS"
                    and row["wire_replay"] is True for row in report["results"]),
                "every case needs successful lifetime and complete wire replay: " + output_name)
        if script == "reduce.py":
            require(report["all_inputs_unchanged"] is True and report["diagnostic_image"] is False
                    and report["original_full_field_oracle"] is False,
                    "unchanged lifted original-reference scope and cold candidate")
        self.report[output_name] = identity
        self.save()
        return report

    def install_launcher(self, products):
        modules = self.client()
        profile = {"schema": "heptatorch.rankn-f64-runtime.r41.v1",
                   "image": {"path": "native/heptatorch", **{key: products["image"][key]
                                                              for key in ("bytes", "sha256")}},
                   "client": {"directory": "client/heptatorch", "modules": modules},
                   "source_sha256": products["runtime"]["sha256"],
                   "manifest_sha256": products["manifest"]["sha256"],
                   "whole_pytorch_rewrite_complete": False}
        profile_pin = put(self.args.output / "runtime-profile.json", encoded(profile))
        template, _ = self.checked(self.args.repository / ENTRY / "runtime_template.py")
        require(template.count(b"__PROFILE_SHA256__") == 1, "unique profile template marker")
        helper = template.replace(b"__PROFILE_SHA256__", profile_pin["sha256"].encode("ascii"))
        helper_pin = put(self.args.output / "heptatorch_runtime.py", helper)
        template, _ = self.checked(self.args.repository / ENTRY / "python_template.py")
        require(template.count(b"__HELPER_SHA256__") == 1, "unique helper template marker")
        launcher = template.replace(b"__HELPER_SHA256__", helper_pin["sha256"].encode("ascii"))
        launcher_pin = put(self.args.output / "python.py", launcher)
        example, _ = self.checked(self.args.repository / ENTRY / "example_template.py")
        example_pin = put(self.args.output / "example.py", example)
        installed = {"profile": profile_pin, "runtime_helper": helper_pin,
                     "launcher": launcher_pin, "example": example_pin}
        for identity in installed.values():
            self.checked(Path(identity["path"]), identity)
        self.report["paired_launcher"] = installed
        self.save()

    def execute(self):
        self.preflight()
        self.prepare_supervisor()
        compiler, linker = self.tools()
        args, repo, output = self.args, self.args.repository, self.args.output
        basis, source = output / "capacity-source", output / "source"
        self.phase("restore-capacity-source", self.python + [repo / CAPACITY / "restore.py",
                   "--repository", repo, "--output", basis, "--inputs-sha256", CAPACITY_INPUTS])
        restored, restored_pin = self.json_report(basis / "restore-report.json")
        require(restored["status"] == "PASS_EXACT_60_FILE_CAPACITY_RECONSTRUCTION" and restored["files"] == 60,
                "complete fixed capacity source restoration")
        for relative, expected in self.capacity["source_outputs"].items():
            self.checked(basis / relative, expected)
        self.report["capacity_restore"] = restored_pin
        self.phase("apply-native-source", self.python + [repo / NATIVE_PATCH / "apply.py",
                   "--basis", basis, "--output", source])
        native_report, native_pin = self.json_report(source / "apply-report.json")
        require(native_report["status"] == "PASS" and native_report["complete_aggregate_inverse"] is True
                and native_report["unchanged_unrelated_bodies"] is True, "whole static native package inverse")
        for path, expected in native_report["outputs"].items():
            self.checked(Path(path), expected)
        self.report["native_apply"] = native_pin
        self.phase("apply-core-frontend", self.python + [repo / FRONTEND / "apply.py",
                   "--basis", basis / "client/heptatorch", "--output", output / "rankn-client"])
        frontend, frontend_pin = self.json_report(output / "rankn-client/frontend-report.json")
        require(frontend["status"] == "PASS" and frontend["direction"] == "forward"
                and frontend["proof"]["complete_tensor_byte_inverse"] is True,
                "whole paired core frontend inverse")
        self.report["core_frontend_apply"] = frontend_pin
        self.phase("apply-self-mul-frontend", self.python + [repo / FRONTEND / "self_mul.py",
                   "--basis", output / "rankn-client/heptatorch", "--output", output / "client"])
        frontend, frontend_pin = self.json_report(output / "client/frontend-self-mul-report.json")
        require(frontend["status"] == "PASS" and frontend["direction"] == "forward"
                and frontend["proof"]["complete_tensor_byte_inverse"] is True,
                "whole explicit self-multiply frontend inverse")
        self.report["self_mul_frontend_apply"] = frontend_pin
        self.client()
        for relative in ("tools/current_runtime/build.py", "tools/stack_budget/inspect_stack.py"):
            self.checked(source / relative, self.capacity["source_outputs"][relative])
        self.phase("cold-native-build", self.python + [source / "tools/current_runtime/build.py",
                   "--manifest", source / SOURCE / "manifest.json", "--source-root", source / SOURCE,
                   "--compiler", compiler, "--linker", linker, "--output", output / "native"])
        products = self.cold_result()
        self.phase("restore-capacity-evidence", self.python + [repo / CAPACITY / "restore_evidence.py",
                   "--output", output / "capacity-evidence", "--inputs-sha256", CAPACITY_EVIDENCE])
        self.phase("restore-reference-evidence", self.python + [repo / REFERENCE / "restore_evidence.py",
                   "--output", output / "reference-evidence"])
        self.checked(output / "reference-evidence/reference32-case-results.jsonl", {"sha256": REFERENCE_CASES})
        self.phase("original32-multiview8", self.python + [repo / ENTRY / "qualify.py",
                   "--repository", repo, "--client", output / "client/heptatorch", "--native", output / "native",
                   "--capacity-evidence", output / "capacity-evidence",
                   "--reference-evidence", output / "reference-evidence", "--output", output / "qualification32-8"])
        qualified, qualified_pin = self.json_report(output / "qualification32-8/qualification.json")
        require(qualified["status"] == "PASS" and qualified["passed32"] == qualified["lifetime32"] == 32
                and qualified["passed8"] == 8 and qualified["all_wire_equal32"] is True
                and qualified["all_wire_equal8"] is True and qualified["all_inputs_unchanged"] is True,
                "all original frozen 32 and multiview 8 cases must pass unchanged")
        self.report["original32_multiview8"] = qualified_pin
        self.regression("run.py", "regression16", 16, products)
        self.regression("reduce.py", "reduction6", 6, products)
        self.regression("seed_controls.py", "seed-controls6", 6, products)
        self.regression("self_mul_controls.py", "self-mul16", 16, products)
        self.finish(products)

    def finish(self, products):
        args, repo, output = self.args, self.args.repository, self.args.output
        self.phase("legacy2130-protocol14", self.python + [repo / ENTRY / "legacy.py",
                   "--repository", repo, "--client", output / "client/heptatorch", "--native", output / "native",
                   "--output", output / "legacy2130", "--timeout", str(math.ceil(args.timeout)),
                   "--supervisor-children", args.supervisor_children])
        legacy, legacy_pin = self.json_report(output / "legacy2130/report.json")
        require(legacy["status"] == "PASS_ORIGINAL_2130_AND_14_ON_EXPLICIT_42_UNIT_BINDING"
                and legacy["original_numerical_cases"] == 2130 and legacy["declared_protocol_cases"] == 14
                and legacy["numerical_fields"] == 358756
                and legacy["all_input_product_bytes_and_nine_fields_unchanged"] is True,
                "all original 2130 numerical cases and 14 protocol checks must pass")
        self.report["legacy2130_protocol14"] = legacy_pin
        self.install_launcher(products)
        phase = self.phase("paired-client-example", self.python + [output / "python.py", output / "example.py",
                           output / "example-native"])
        example = json.loads(self.checked(phase / "stdout.bin")[0])
        require(example["status"] == "PASS", "actual paired-client example must pass")
        transport, _ = self.json_report(output / "example-native/transport.json")
        require(transport["clean_eof"] is True and transport["exit_code"] == 0
                and transport["process_stopped"] is True and transport["cleanup_errors"] == [],
                "paired-client native process must terminate with real clean EOF")
        self.phase("launcher-controls", self.python + [repo / ENTRY / "test_launcher.py",
                   "--repository", repo, "--native", output / "native", "--client", output / "client/heptatorch",
                   "--output", output / "launcher-controls", "--timeout", str(min(args.timeout, 60.0)),
                   "--supervisor-children", args.supervisor_children])
        launcher, launcher_pin = self.json_report(output / "launcher-controls/report.json")
        require(launcher["status"] == "PASS" and launcher["cases_passed"] == len(launcher["cases"]) == 6
                and launcher["ordinary_native_sessions_passed"] == 4
                and launcher["single_byte_refusals_before_native_start"] == 2
                and launcher["original_inputs_unchanged"] is True
                and launcher["native_image_sha256"] == products["image"]["sha256"]
                and all(row["status"] == "PASS" for row in launcher["cases"]),
                "all real paired-launcher sessions and single-byte startup refusals must pass")
        self.report["launcher_controls"] = launcher_pin
        for path, expected in self.inputs.items():
            require(read(Path(path))[1] == expected, "accepted input changed: " + path)
        self.report.update(status="PASS", original32_passed=32, lifetime32_passed=32, multiview8_passed=8,
                           independent_regression16_passed=16, lifted_reduction6_passed=6,
                           seed_admission_controls6_passed=6, self_multiply_controls16_passed=16,
                           legacy_numerical_cases=2130, declared_protocol_cases=14, legacy_numerical_fields=358756,
                           paired_client_example_passed=True,
                           launcher_positive_sessions_passed=4, launcher_startup_refusal_controls_passed=2,
                           all_accepted_input_bytes_and_physical_fields_unchanged=True,
                           actual_elf_external_calls=legacy["actual_elf_external_calls"],
                           remaining_external_call_capacity=legacy["remaining_external_call_capacity"],
                           input_files=self.inputs)
        self.save()

    def prepare_supervisor(self):
        path = self.args.repository / SUPERVISOR
        raw, identity = self.checked(path, SUPERVISOR_PIN)
        if self.args.supervisor_children == "proc-stat":
            adapter_path = self.args.repository / ENTRY / "proc_supervisor_adapter.py"
            adapter_raw, adapter_pin = self.checked(adapter_path)
            adapter = load_module(adapter_path, adapter_raw, "rankn_f64_entry_supervisor_adapter")
            self.supervisor, metadata = adapter.prepare(path, raw)
            self.report["process_supervisor"] = {"selection": "proc-stat", "source": identity,
                                                 "adapter": adapter_pin, "transformation": metadata}
            self.save()
            controls_path = self.args.output / "supervisor-adapter-controls"
            controls = adapter.qualify(self.supervisor, controls_path)
            for item in sorted(controls_path.rglob("*")):
                if item.is_file():
                    self.checked(item)
            require(controls["status"] == "PASS_EXPLICIT_PROC_STAT_ADAPTER_CONTROLS"
                    and controls["case_count"] == 10
                    and all(row["status"] == "PASS" for row in controls["cases"]),
                    "all ten owned-descendant supervisor controls must pass")
            self.report["process_supervisor"]["controls"] = self.checked(controls_path / "report.json")[1]
        else:
            self.supervisor = load_module(path, raw, "rankn_f64_entry_original_supervisor")
            self.report["process_supervisor"] = {"selection": "native", "source": identity,
                                                 "executed_supervisor_source_is_original_bytes": True}
        self.save()


def main():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "use unoptimized Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--linker", type=Path)
    parser.add_argument("--timeout", type=float, default=1800, help="Maximum seconds per outer phase")
    parser.add_argument("--supervisor-children", choices=("native", "proc-stat"), default="native",
                        help="Explicit proc-stat adapter for hosts without proc children files")
    args = parser.parse_args()
    args.repository, args.output = direct(args.repository), direct(args.output)
    require(args.repository.is_dir() and args.output.parent.is_dir()
            and not args.output.exists(), "existing repository and absent output with existing parent required")
    require((args.compiler is None) == (args.linker is None), "supply both --compiler and --linker or neither")
    require(math.isfinite(args.timeout) and args.timeout > 0, "finite positive phase timeout required")
    if args.compiler is not None:
        args.compiler, args.linker = direct(args.compiler), direct(args.linker)
    os.umask(0o077)
    args.output.mkdir(mode=0o700)
    run = EntryRun(args)
    put(args.output / "request.json", encoded({"argv": sys.argv, "repository": str(args.repository),
        "output": str(args.output), "compiler": str(args.compiler) if args.compiler else None,
        "linker": str(args.linker) if args.linker else None, "timeout": args.timeout,
        "supervisor_children": args.supervisor_children, "python": sys.executable,
        "automatic_retry": False, "default_runtime_promoted": False}))
    run.checked(args.output / "request.json")
    run.save()
    try:
        run.execute()
    except BaseException as error:
        run.report.update(status="FAILURES_PRESERVED", error={"type": type(error).__name__,
            "message": str(error), "traceback": traceback.format_exc()}, input_files=run.inputs)
        if isinstance(error, PhaseFailure):
            run.report["failed_phase"] = error.phase
        run.save()
        print(json.dumps({"status": run.report["status"], "report": str(args.output / "report.json"),
                          "error": str(error)}, sort_keys=True), flush=True)
        return 2
    print(json.dumps({"status": run.report["status"], "report": str(args.output / "report.json"),
                      "launcher": str(args.output / "python.py"), "image_sha256": run.report["products"]["image"]["sha256"]},
                     sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
