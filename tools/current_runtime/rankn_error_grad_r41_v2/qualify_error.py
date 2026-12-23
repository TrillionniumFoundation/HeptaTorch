#!/usr/bin/env python3
"""Run the unchanged frozen actual-Torch backward-error gradient16 observer on a cold native product."""
import argparse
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

HERE = Path(__file__).resolve().parent
INDEX = {"bytes": 2591, "sha256": "5d89ab688b378929cc339190b1f6079d4cfb996652637df1931a725179721143"}
CLIENT_INDEX = {"bytes": 1649, "sha256": "749489676b122ea39a1de32e0ecaa901fbae3c3d9316b1a24014cbcf11be8813"}
SUPERVISOR = {"bytes": 29904, "sha256": "6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"}
ADAPTER = {"bytes": 17111, "sha256": "7a183f0651a53e02ffea888f372fb5eb01118e9daa336be623ac306ba8333cff"}
SELECTED = (
    "NATIVE_DERIVATION.json",
    "SCOPE.json",
    "native.py",
    "observe.py",
    "oracle/inputs-after.json",
    "oracle/inputs-before.json",
    "oracle/report.json",
    "oracle/request.json",
    "original_controller.py",
    "original_helper.py",
    "plan.json",
    "torch-reference.json",
    "torch_observer.py",
    "upstream-torch2/observer.py",
    "upstream-torch2/reference.json",
    "upstream-torch2/request.json",
)
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")
CLEANUP = ("cleanup_complete", "all_owned_children_reaped", "supervisor_reaped",
           "all_child_stream_descriptors_closed", "receipt_pipe_eof")

def need(value, message):
    if not value:
        raise RuntimeError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def direct(path):
    path = Path(path)
    need(path.is_absolute() and ".." not in path.parts
         and not any(p.is_symlink() for p in (path, *path.parents)), "direct absolute path required")
    return path

def physical(st):
    return {key: str(getattr(st, key)) for key in FIELDS}

def module(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result

class Qualification:
    def __init__(self, args):
        self.a = args
        self.repo, self.client, self.native, self.out = map(
            direct, (args.repository, args.client, args.native, args.output))
        need(self.repo.is_dir() and self.client.is_dir() and self.native.is_dir(),
             "repository, thirteen-module client directory and complete cold directory required")
        need(self.client.name == "heptatorch", "--client directly contains the thirteen .py modules")
        need(not self.out.exists() and self.out.parent.is_dir(), "fresh absent output required")
        need(all(self.out != p and self.out not in p.parents and p not in self.out.parents
                 for p in (self.client, self.native)), "disjoint products and output")
        self.out.mkdir(mode=0o700)
        self.watch = {}
        self.report = {
            "schema": "heptatorch.frozen-error-gradient16.qualification.r41.v2",
            "status": "RUNNING", "expected_cases": 16, "cases": 0, "passed": 0, "failed": 0,
            "not_run": 16, "complete_population": False, "lifetime_passed": 0,
            "wire_replay_passed": 0, "current_torch_execution": False,
            "original_commit_ref": None,
            "original_package": "tools/current_runtime/rankn_error_grad_r41_v1",
            "original_observer_reference_controller_bytes_unchanged": True,
            "supervisor_children": args.supervisor_children,
            "all_inputs_unchanged": False, "full_pytorch_rewrite_complete": False
        }
        self.read(Path(__file__))
        self.put(self.out / "invocation.json", encoded({
            "argv": sys.argv, "cwd": os.getcwd(), "timeout_seconds": args.timeout,
            "supervisor_children": args.supervisor_children, "automatic_retry": False
        }))

    def read(self, path, expected=None, watch=True):
        path = direct(path)
        with path.open("rb") as f:
            before = os.fstat(f.fileno())
            need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
                 "single regular input: " + str(path))
            raw = f.read()
            after = os.fstat(f.fileno())
        state = physical(after)
        need(physical(before) == state == physical(path.lstat()), "stable complete read")
        record = {"path": str(path), **pin(raw), "physical": state}
        if expected is not None:
            need(pin(raw) == {key: expected[key] for key in ("bytes", "sha256")},
                 "fixed complete bytes: " + str(path))
        if watch:
            need(str(path) not in self.watch or self.watch[str(path)] == record,
                 "previously accepted input changed: " + str(path))
            self.watch[str(path)] = record
        return raw, record

    def put(self, path, raw):
        path = direct(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        need(path.read_bytes() == raw, "complete written byte readback")
        return {"path": str(path), **pin(raw)}

    def restore(self):
        bundle = self.repo / "tools/current_runtime/rankn_error_grad_r41_v1"
        original, accepted_index = self.read(bundle / "OBSERVATION_INPUTS.json", INDEX)
        index = json.loads(original)
        need(set(index["files"]) == set(SELECTED), "complete byte-pinned frozen error16 resource closure")
        restored = self.out / "frozen-error16"
        self.put(restored / "OBSERVATION_INPUTS.json", original)
        proof = {}
        for name in SELECTED:
            need(not Path(name).is_absolute() and ".." not in Path(name).parts, "contained frozen resource")
            raw, source = self.read(bundle / name, index["files"][name])
            target = restored / name
            output = self.put(target, raw)
            repeated, copied = self.read(target, index["files"][name])
            need(repeated == raw, "entire frozen resource bytes, identity inverse")
            proof[name] = {"original": source, "executed_copy": copied,
                          "byte_transformations": [], "whole_original_byte_inverse": True,
                          "copied_bytes_equal": output["sha256"] == source["sha256"]}
        plan = json.loads((restored / "plan.json").read_text())
        reference = json.loads((restored / "torch-reference.json").read_text())
        need(len(plan) == len(reference) == 16 and len({x["id"] for x in plan}) == 16
             and {x["id"] for x in plan} == {x["id"] for x in reference}
             and all(x["status"] == "PASS" for x in reference), "complete frozen actual Torch population")
        self.plan, self.reference = plan, {x["id"]: x["observation"] for x in reference}
        self.original_index, self.restored = index, restored
        self.report["semantic_scope"] = json.loads((restored / "SCOPE.json").read_text())
        self.report["expected_error_attempts"] = 32
        restoration = {"schema": "heptatorch.frozen-error-gradient16.restore.v1",
                       "status": "PASS_RESTORED_ORIGINAL_BYTES", "original_index": accepted_index,
                       "selected_original_files": proof,
                       "all_controller_helper_plan_reference_bytes_unchanged": True,
                       "whole_original_byte_inverse": True, "numerical_policy_changes": [],
                       "current_torch_execution": False}
        self.report["restoration"] = self.put(self.out / "restoration.json", encoded(restoration))
        self.report["reference"] = index["files"]["torch-reference.json"]
        self.report["runner"] = index["files"]["native.py"]
        self.report["unchanged_regression_helper"] = index["files"]["original_helper.py"]

    def products(self):
        path = self.repo / "tools/current_runtime/rankn_f64_complex_joint_r41_v1/frontend-after-index.json"
        raw, _ = self.read(path, CLIENT_INDEX)
        modules = json.loads(raw)
        need(len(modules) == 13 and {p.name for p in self.client.iterdir()} == set(modules),
             "exact thirteen-module client without auxiliary imports")
        for name, expected in modules.items():
            self.read(self.client / name, expected)
        image, image_record = self.read(self.native / "heptatorch")
        runtime, runtime_record = self.read(self.native / "runtime.hepta")
        manifest, manifest_record = self.read(self.native / "manifest.json")
        raw_build, build_record = self.read(self.native / "build.json")
        b = json.loads(raw_build)
        need(os.access(self.native / "heptatorch", os.X_OK), "executable native image")
        need(b["status"] == "PASS_NATIVE_BUILD_ONLY" and b["functions"] == 3965
             and len(b["units"]) == 42 and len(b["processes"]) == 43
             and b["objects_reused"] is False, "complete fresh cold build")
        need(b["native_bytes"] == len(image) and b["native_sha256"] == pin(image)["sha256"]
             and b["source_sha256"] == pin(runtime)["sha256"]
             and b["manifest_sha256"] == pin(manifest)["sha256"],
             "cold build binds actual image, runtime and manifest bytes")
        for path, expected in b["inputs"].items():
            self.read(Path(path), expected)
        self.modules, self.image = modules, pin(image)
        self.report.update(client=modules, client_index=CLIENT_INDEX, image=self.image,
                           products={"image": image_record, "runtime": runtime_record,
                                     "manifest": manifest_record, "build": build_record})

    def supervisor(self):
        path = self.repo / "tools/current_runtime/grad_owned_f64_dag_r39_v1/process_supervisor.py"
        raw, accepted = self.read(path, SUPERVISOR)
        if self.a.supervisor_children == "proc-stat":
            adapter_path = self.repo / "tools/current_runtime/rankn_f64_entry_r41_v1/proc_supervisor_adapter.py"
            adapter_raw, adapter_record = self.read(adapter_path, ADAPTER)
            adapter = module(adapter_path, adapter_raw, "error_gradient16_explicit_proc_stat")
            self.owner, metadata = adapter.prepare(path, raw)
            adapter.qualify(self.owner, self.out / "supervisor-controls")
            control_raw, control_record = self.read(self.out / "supervisor-controls/report.json")
            need(json.loads(control_raw)["status"] == "PASS_EXPLICIT_PROC_STAT_ADAPTER_CONTROLS",
                 "all ten explicit process-enumeration controls")
            self.report["supervisor"] = {
                "selection": "proc-stat", "original": accepted, "adapter": adapter_record,
                "metadata": metadata, "controls": control_record}
        else:
            self.owner = module(path, raw, "error_gradient16_original_native_supervisor")
            self.report["supervisor"] = {"selection": "native", "original": accepted}

    def run_original(self):
        self.restore()
        self.products()
        self.supervisor()
        directory = self.out / "phase"
        directory.mkdir()
        argv = [
            sys.executable, "-I", "-S", "-B",
            str(self.restored / "native.py"),
            "--client", str(self.client.parent), "--binary", str(self.native / "heptatorch"),
            "--expected-image-sha256", self.image["sha256"],
            "--output", str(self.out / "observations")
        ]
        request = {
            "argv": argv, "cwd": str(self.out), "stdin_bytes": 0,
            "timeout_seconds": self.a.timeout, "automatic_retry": False,
            "adaptations": ["original CLI client parent", "explicit actual cold image SHA256",
                            "fresh native image and output paths"],
            "controller_source_rewritten": False, "oracle_changed": False, "complete_population": 16
        }
        self.report["request"] = self.put(directory / "request.json", encoded(request))
        started = time.monotonic()
        cwd = Path.cwd()
        receipt, error = {}, None
        try:
            os.chdir(self.out)
            with (directory / "stdout").open("xb") as so, (directory / "stderr").open("xb") as se:
                try:
                    receipt = self.owner.supervise(argv, so, se, self.a.timeout)
                except BaseException as caught:
                    error = caught
                    receipt = {"status": "EXCEPTION", "error_type": type(caught).__name__,
                               "error": str(caught), "traceback": traceback.format_exc()}
        finally:
            os.chdir(cwd)
        receipt_pin = self.put(directory / "supervision.json", encoded(receipt))
        terminal = {
            "exit_code": receipt.get("exit_code"), "timed_out": receipt.get("timed_out"),
            "elapsed_seconds": time.monotonic() - started,
            "entry_streams_closed": so.closed and se.closed,
            "all_owned_children_reaped": receipt.get("all_owned_children_reaped"),
            "all_child_stream_descriptors_closed": receipt.get("all_child_stream_descriptors_closed"),
            "supervision": receipt_pin,
            "stdout": self.read(directory / "stdout", watch=False)[1],
            "stderr": self.read(directory / "stderr", watch=False)[1], "automatic_retry": False
        }
        self.report["terminal"] = self.put(directory / "terminal.json", encoded(terminal))
        if error is not None:
            raise error
        need(receipt.get("exit_code") in (0, 2) and receipt.get("timed_out") is False
             and all(receipt.get(k) is True for k in CLEANUP),
             "original numerical terminal with complete owned-descendant cleanup")
        raw, accepted = self.read(self.out / "observations/report.json")
        original = json.loads(raw)
        need(original["cases"] == 16 and original["complete_population"] is True
             and original["image"] == self.image and original["client"] == self.modules
             and original["runner"] == self.report["runner"]
             and original["reference"] == self.report["reference"]
             and original["unchanged_regression_helper"] == self.report["unchanged_regression_helper"],
             "complete original sixteen-case result and input identities")
        need(original["all_inputs_unchanged"] is True and original["scope"] == self.report["semantic_scope"],
             "frozen observer scope and inner input stability")
        inner_raw, inner_record = self.read(self.out / "observations/inputs-after.json", original["inputs"])
        for path, item in json.loads(inner_raw).items():
            _, current = self.read(Path(path), item)
            need(current["physical"] == item["physical"], "inner input bytes and nine fields")
        self.report["inner_observer_inputs"] = inner_record
        need({r["id"] for r in original["results"]} == {c["id"] for c in self.plan}
             and len(original["results"]) == 16, "exact original population names")
        lifetime, wire, passed, result_records = 0, 0, 0, []
        observed_errors, matched_error_events = 0, 0
        for case in self.plan:
            case_dir = self.out / "observations/cases" / case["id"]
            raw, case_record = self.read(case_dir / "result.json")
            row = json.loads(raw)
            need(row["case"] == case, "entire original frozen case")
            events = row.get("observation", {}).get("attempts", [])
            observed_errors += len(events)
            matched_error_events += sum(a == b for a, b in zip(events, self.reference[case["id"]]["attempts"]))
            if row["status"] == "PASS":
                need(row["observation"] == self.reference[case["id"]],
                     "entire fixed actual Torch observation")
                passed += 1
            life_ok = (row["lifetime"]["status"] == "PASS"
                       and row["lifetime"]["all_public_handles_revoked"] is True
                       and not row["lifetime"]["errors"])
            lifetime += life_ok
            transports = {}
            for label in ("native", "replay"):
                t_raw, t_record = self.read(case_dir / label / "transport.json")
                transport = json.loads(t_raw)
                need(transport["clean_eof"] is True and transport["exit_code"] == 0,
                     "actual native and replay clean EOF")
                transports[label] = t_record
            wire_equal = True
            streams = {}
            for name in ("requests.frames.bin", "responses.frames.bin"):
                original_bytes, original_record = self.read(case_dir / "native" / name)
                replay_bytes, replay_record = self.read(case_dir / "replay" / name)
                wire_equal = wire_equal and bool(original_bytes) and original_bytes == replay_bytes
                streams[name] = {"native": original_record, "replay": replay_record}
            wire_ok = wire_equal and row["wire_replay"] is True and row["replayed_frames"] > 0
            wire += wire_ok
            result_records.append({
                "id": case["id"], "status": row["status"], "lifetime": row["lifetime"],
                "wire_replay": wire_ok, "error": row.get("error"), "result": case_record,
                "transports": transports, "streams": streams})
        need(passed == original["passed"] and original["failed"] == 16 - passed,
             "original complete result accounting")
        all_pass = passed == lifetime == wire == 16 and observed_errors == matched_error_events == 32
        need(receipt["exit_code"] == (0 if original["passed"] == 16 else 2),
             "unchanged original numerical exit semantics")
        if all_pass:
            need(receipt["status"] == "PASS", "passing original supervisor receipt")
        self.report.update(
            status="PASS" if all_pass else "FAILURES_PRESERVED",
            cases=16, passed=passed, failed=16 - passed, not_run=0, complete_population=True,
            lifetime_passed=lifetime, wire_replay_passed=wire,
            observed_error_attempts=observed_errors, matched_error_events=matched_error_events,
            native_sessions_attempted=original["native_sessions_attempted"],
            original_report=accepted, original_result_exit_code=receipt["exit_code"],
            whole_original_byte_inverse=True, results=result_records)
        return 0 if all_pass else 2

    def unchanged(self):
        for path, expected in list(self.watch.items()):
            self.read(Path(path), expected)
        self.report["all_inputs_unchanged"] = True
        self.report["all_input_bytes_and_nine_fields_unchanged"] = True

def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "client", "native", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--supervisor-children", choices=("native", "proc-stat"), default="native")
    p.add_argument("--timeout", type=float, default=900)
    a = p.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize, "run -I -S -B without optimization")
    need(math.isfinite(a.timeout) and a.timeout > 0, "positive finite timeout")
    q = Qualification(a)
    code = 1
    try:
        code = q.run_original()
    except BaseException as error:
        q.report.update(status="FAILURES_PRESERVED", error={
            "type": type(error).__name__, "message": str(error), "traceback": traceback.format_exc()})
    try:
        q.unchanged()
    except BaseException as error:
        code = 1
        q.report.update(status="FAILURES_PRESERVED", all_inputs_unchanged=False,
                        input_identity_error={"type": type(error).__name__, "message": str(error)})
    q.report["input_files"] = q.watch
    inputs_record = q.put(q.out / "inputs-after.json", encoded(q.watch))
    q.report["inputs"] = {key: inputs_record[key] for key in ("bytes", "sha256")}
    q.put(q.out / "report.json", encoded(q.report))
    print(json.dumps({key: q.report[key] for key in (
        "status", "cases", "passed", "failed", "complete_population",
        "lifetime_passed", "wire_replay_passed", "all_inputs_unchanged")}), flush=True)
    raise SystemExit(code)

if __name__ == "__main__":
    main()
