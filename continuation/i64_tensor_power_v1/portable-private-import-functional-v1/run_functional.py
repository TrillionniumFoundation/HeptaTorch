#!/usr/bin/env python3
"""Actual portable exact31a admission and the unchanged finite power workload.

Historical canonical producer facts and the current portable installation are
separate. Only this real -I-S-B consumer parent invokes the complete oracle
reader; the reference and native children consume its fixed request.
"""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

SUPPORT = {
    "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/support.py",
    "blob_sha": "716e9539168a446bebe24eea08f4ec6932d06938",
    "bytes": 23528,
    "sha256": "1d19299a48a4970c23110f315b2a564495ff7f05815d439af18e032fb23f8882"
}
REPORT_LIMIT = 64 << 20

def load_support(repository):
    path = Path(repository).absolute() / SUPPORT["path"]
    raw = path.read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                  bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if actual != {key: SUPPORT[key] for key in actual}:
        raise ValueError("complete fixed finite power support")
    module = types.ModuleType("_power_functional_support")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def paths(A, S, custody, I, root, modules, binding_path, binding_sha256, profile_root, output, mode):
    parameters, binding_pin = S.oracle_request(
        A, custody, I, root, modules, binding_path, binding_sha256)
    oracle_root = Path(parameters["installation_root"])
    profile_root, output = Path(profile_root).absolute(), Path(output).absolute()
    for p in (oracle_root, profile_root, output):
        A.no_links(p)
        A.need(p.parent.is_dir() and not p.is_relative_to(root)
               and not root.is_relative_to(p), "external complete execution inputs and output")
    A.need(oracle_root != profile_root and not oracle_root.is_relative_to(profile_root)
           and not profile_root.is_relative_to(oracle_root), "independent portable oracle and HIA profiles")
    protected = [oracle_root, profile_root, Path(parameters["producer_checkout"]),
                 Path(parameters["artifact_root"]), Path(parameters["artifact_archive"]),
                 Path(parameters["origin"]["path"]), Path(parameters["installation_readback"]["path"]),
                 Path(binding_pin["path"])]
    for p in protected:
        A.need(output != p and not output.is_relative_to(p) and not p.is_relative_to(output),
               "collector never alters any complete original or relocated source")
    ip = I["inputs"]["portable_oracle"]
    spec = A.decode(custody.read(root / ip["path"], ip))
    job = modules["portable_common"].consumer_context(root, oracle_root, spec, "read")
    expected = Path(os.environ["RUNNER_TEMP"]).resolve() / (
        "heptatorch-i64-power-portable-values-" + job["GITHUB_RUN_ID"] + "-" + job["GITHUB_RUN_ATTEMPT"])
    A.need(output == expected and Path.cwd() == root
           and (not output.exists() if mode == "run" else output.is_dir()),
           "real current consumer job and independent fresh run/attempt collector scope")
    return oracle_root, profile_root, output, job, parameters, binding_pin

def command_reference(I, root, request, request_pin, output):
    env = request["environment"]
    return ["/usr/bin/env", "-i", *[key + "=" + env[key] for key in sorted(env)],
            request["python"], "-I", "-B", str(root / I["programs"]["reference"]["path"]),
            "--repository", str(root), "--input", str(root / I["self_input_path"]),
            "--input-sha256", I["self_input_sha256"], "--request", request_pin["path"],
            "--request-sha256", request_pin["sha256"], "--output", str(output / "reference")]

def command_native(I, root, profile_root, output):
    return [str(Path(sys.executable).resolve()), "-I", "-S", "-B",
            str(root / I["programs"]["native"]["path"]), "--mode", "run",
            "--repository", str(root), "--input", str(root / I["self_input_path"]),
            "--input-sha256", I["self_input_sha256"],
            "--profile-root", str(profile_root), "--reference-request", str(output / "reference-request.json"),
            "--reference-output", str(output / "reference"), "--output", str(output / "native")]

def terminal(A, custody, modules, directory, argv, seconds, allowed, empty_stderr):
    B, supervisor = modules["profile"], modules["supervisor"]
    raw = custody.read(directory / "runner.json", limit=4 << 20)
    value = A.decode(raw)
    A.need("timed_out" not in value and "execution_error" not in value,
           "successful completion requires absence of both original supervisor error keys")
    result = B.stopped(A, custody, supervisor, directory, argv, seconds, value, allowed, empty_stderr)
    A.need(custody.read(directory / "supervisor-mirror.stdout", limit=REPORT_LIMIT)
           == custody.read(directory / "runner.stdout", limit=REPORT_LIMIT),
           "entire original stdout mirror")
    return result

def run_child(A, custody, modules, argv, directory, seconds, cwd):
    modules["profile"].run_process(A, custody, modules["supervisor"], argv, directory, seconds,
                                   cwd, {0, 1}, False)
    return terminal(A, custody, modules, directory, argv, seconds, {0, 1}, False)

def make_request(A, S, custody, I, root, modules, oracle, oracle_root, output):
    portable = oracle["portable_readback"]
    fresh = portable["fresh_installation"]["value"]
    installed = Path(fresh["environment"])
    raw, fact = modules["oracle"].read_bytes(oracle_root / "identity.json", 512 << 20)
    identity = A.decode(raw)
    A.need(identity["status"] == "PASS_EXACT_FROZEN_COMMIT_CPU_IDENTITY_ONLY"
           and A.same(identity, fresh["identity"])
           and installed == oracle_root / "work/installed"
           and fresh["python"] == str(installed / "bin/python"),
           "entire real current portable identity report and installed interpreter")
    cache = output / "cache"
    cache.mkdir(mode=0o700)
    for name in ("home", "tmp", "xdg", "torch", "inductor", "triton"):
        (cache / name).mkdir(mode=0o700)
    environment = dict(PATH=str(installed / "bin") + ":/usr/bin:/bin",
        LANG="C.UTF-8", LC_ALL="C.UTF-8", HOME=str(cache / "home"), TMPDIR=str(cache / "tmp"),
        XDG_CACHE_HOME=str(cache / "xdg"), TORCH_HOME=str(cache / "torch"),
        TORCHINDUCTOR_CACHE_DIR=str(cache / "inductor"), TRITON_CACHE_DIR=str(cache / "triton"),
        VIRTUAL_ENV=str(installed), LD_LIBRARY_PATH=str(installed / "lib"),
        PIP_NO_INDEX="1", PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1",
        OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    return dict(schema="heptatorch.i64-tensor-power.reference-request.v1",
        source_commit=S.COMMIT, build_version=I["oracle_build_version"],
        functional_input=dict(path=str(root / I["self_input_path"]),
            **A.identity(custody.read(root / I["self_input_path"]))),
        programs=I["programs"], cases=I["cases"], oracle=S.oracle_binding(A, oracle),
        original_identity_report=fact, identity_report_domain="current_portable_consumer",
        source=oracle["binding"]["value"]["artifact_root"],
        source_boundary="complete relocated producer archive; import exclusion root",
        installed=str(installed), python=str(installed / "bin/python"),
        output=str(output / "reference"), version=identity["version"], import_files=identity["files"],
        environment=environment, consumer_job=portable["consumer_context"],
        historical_producer_job=portable["producer_context"])

def run(repository, input_path, input_sha256, oracle_binding_path, oracle_binding_sha256,
        profile_root, output):
    S = load_support(repository)
    A, custody, I, root, bodies, modules, cases = S.bootstrap(
        repository, input_path, input_sha256, "runner")
    A.need(root / I["programs"]["runner"]["path"] == Path(__file__).absolute(), "exact parent program")
    I = dict(I, self_input_path=str(Path(input_path).absolute().relative_to(root)),
             self_input_sha256=input_sha256)
    oracle_root, profile_root, output, job, parameters, binding_pin = paths(
        A, S, custody, I, root, modules, oracle_binding_path, oracle_binding_sha256,
        profile_root, output, "run")
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.i64-tensor-power.portable-functional.v1",
        status="FAIL_PORTABLE_EXACT31A_POWER37_NATIVE_COMPARISON", complete=False,
        source_commit=S.COMMIT, source_runtime=I["source_runtime"], profile=S.PROFILE,
        actual_Torch_executed=False, actual_HIA_execution=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False,
        context=job, historical_producer_context=None,
        oracle_binding_request=binding_pin, oracle_parameters=parameters,
        repository=str(root), oracle_root=str(oracle_root),
        profile_root=str(profile_root), output=str(output), processes=[], primary_failure=None,
        input=dict(path=str(Path(input_path).absolute()), **A.identity(custody.read(Path(input_path).absolute()))),
        cases=37, calls_each=111, retained_existing_gates_unchanged=True)
    primary = None
    try:
        with S.deadline(I["oracle_read_seconds"], "complete portable exact31a oracle before"):
            oracle = S.oracle_read(A, I, root, modules, oracle_binding_path, oracle_binding_sha256)
        with S.deadline(I["profile_read_seconds"], "complete new power profile before"):
            profile = S.profile_read(A, I, root, modules, profile_root)
        report["historical_producer_context"] = oracle["portable_readback"]["producer_context"]
        report["oracle_before"], report["profile_before"] = S.oracle_binding(A, oracle), S.profile_binding(A, profile)
        for role in ("oracle", "profile"):
            A.json_report(output / (role + "-before.json"), report[role + "_before"])
        request = make_request(A, S, custody, I, root, modules, oracle, oracle_root, output)
        A.need(len(A.encode(request)) <= 1 << 20, "complete reference request retains its original fixed bound")
        request_pin = A.json_report(output / "reference-request.json", request)
        report["reference_request"] = request_pin
        (output / "reference").mkdir(mode=0o700)
        argv = command_reference(I, root, request, request_pin, output)
        report["actual_Torch_executed"] = None
        stopped = run_child(A, custody, modules, argv, output / "reference-process", 600, output / "reference")
        report["processes"].append(dict(role="reference", **stopped))
        reference_raw = custody.read(output / "reference/REPORT.json", limit=REPORT_LIMIT)
        partial = A.decode(reference_raw)
        A.need(A.same(partial["request"], request_pin), "complete child report request binding")
        report["actual_Torch_executed"] = partial["actual_Torch_executed"]
        A.need(stopped["value"]["exit_code"] == 0 and stopped["value"]["stderr_bytes"] == 0,
               "actual reference child completed without error")
        reference = S.inspect_reference(A, custody, I, root, modules, cases,
                                         output / "reference-request.json", output / "reference")
        A.need(reference["report"]["process"]["pid"] == stopped["value"]["pid"],
               "actual reference report belongs to this exact stopped child")
        report["reference"] = reference["report_pin"]
        argv = command_native(I, root, profile_root, output)
        report["actual_HIA_execution"] = None
        stopped = run_child(A, custody, modules, argv, output / "native-process", 600, root)
        report["processes"].append(dict(role="native", **stopped))
        partial = A.decode(custody.read(output / "native/REPORT.json", limit=REPORT_LIMIT))
        A.need(A.same(partial["functional_input"], report["input"]), "whole native child input binding")
        report["actual_HIA_execution"] = partial["actual_HIA_execution"]
        A.need(stopped["value"]["exit_code"] == 0 and stopped["value"]["stderr_bytes"] == 0,
               "actual public native child completed without error")
        np = I["programs"]["native"]
        N = A.load_module(bodies[np["path"]], root / np["path"], "_power_complete_native_reader")
        with S.deadline(600, "whole stopped ordinary native comparison"):
            native = N.read_native(root, input_path, input_sha256, profile_root,
                output / "reference-request.json", output / "reference", output / "native")
        A.need(native["report"]["process"]["pid"] == stopped["value"]["pid"],
               "actual native worker report belongs to the original stopped child")
        report["native"] = native["original_report"]
        report["profile_after"] = native["report"]["profile_after"]
        A.need(A.same(report["profile_after"], report["profile_before"]),
               "complete actual profile source/objects/binary/clients unchanged")
        with S.deadline(I["oracle_read_seconds"], "complete portable exact31a oracle after"):
            after = S.oracle_read(A, I, root, modules, oracle_binding_path, oracle_binding_sha256)
        A.need(A.same(after, oracle), "whole source/submodule/wheel/installed oracle unchanged after child use")
        report["oracle_after"] = S.oracle_binding(A, after)
        for role in ("oracle", "profile"):
            A.json_report(output / (role + "-after.json"), report[role + "_after"])
        custody.stable()
        report.update(status="PASS_PORTABLE_EXACT31A_POWER37_NATIVE_COMPARISON", complete=True,
            actual_Torch_executed=True, actual_HIA_execution=True, native_numeric_qualification=True,
            qualification_scope=dict(cases=37, public_forms=I["forms"], calls_each=111,
                overload="pow.Tensor_Tensor", dtype="int64", requires_grad=False,
                source_runtime=I["source_runtime"], source_commit=S.COMMIT,
                complete_shape_stride_dtype_version_and_values=True,
                original_owner_release_and_transport_gates=True))
    except BaseException as failure:
        primary = failure
        report["primary_failure"] = dict(type=type(failure).__name__, message=str(failure),
                                         traceback=traceback.format_exc())
        A.json_report(output / "FAILURE.json", dict(primary_failure=report["primary_failure"],
            actual_Torch_executed=report["actual_Torch_executed"],
            actual_HIA_execution=report["actual_HIA_execution"], native_numeric_qualification=False))
    try:
        report["artifacts"] = S.artifacts(A, custody, output)
    except BaseException as retention:
        report["retention_error"] = dict(type=type(retention).__name__, message=str(retention))
        if primary is None:
            primary = retention
    if primary is not None:
        report["status"], report["complete"], report["native_numeric_qualification"] = (
            "FAIL_PORTABLE_EXACT31A_POWER37_NATIVE_COMPARISON", False, False)
    pin = A.json_report(output / "REPORT.json", report)
    return dict(report=report, report_pin=pin)


def read_complete(repository, input_path, input_sha256, oracle_binding_path, oracle_binding_sha256,
                  profile_root, output):
    S = load_support(repository)
    A, custody, I, root, bodies, modules, cases = S.bootstrap(
        repository, input_path, input_sha256, "runner")
    I = dict(I, self_input_path=str(Path(input_path).absolute().relative_to(root)),
             self_input_sha256=input_sha256)
    oracle_root, profile_root, output, job, parameters, binding_pin = paths(
        A, S, custody, I, root, modules, oracle_binding_path, oracle_binding_sha256,
        profile_root, output, "read")
    report_raw = custody.read(output / "REPORT.json", limit=REPORT_LIMIT)
    report = A.decode(report_raw)
    report_pin = dict(path=str(output / "REPORT.json"), **A.identity(report_raw))
    A.need(report["schema"] == "heptatorch.i64-tensor-power.portable-functional.v1"
           and report["context"] == job and report["repository"] == str(root)
           and report["oracle_root"] == str(oracle_root) and report["profile_root"] == str(profile_root)
           and A.same(report["oracle_binding_request"], binding_pin)
           and A.same(report["oracle_parameters"], parameters)
           and report["output"] == str(output) and report["source_commit"] == S.COMMIT
           and report["profile"] == S.PROFILE and A.same(report["source_runtime"], I["source_runtime"])
           and report["cases"] == 37 and report["calls_each"] == 111
           and report["full_PyTorch_qualification"] is False
           and A.same(report["input"], dict(path=str(Path(input_path).absolute()),
                         **A.identity(custody.read(Path(input_path).absolute())))),
           "complete fixed actual job, source profile and finite parent report")
    pins = report["artifacts"]
    A.need([p["path"] for p in pins] == sorted({p["path"] for p in pins})
           and A.inventory(output) == sorted(["REPORT.json"] + [p["path"] for p in pins]),
           "all original actual collector outputs retained without omissions")
    files = {}
    for p in pins:
        files[p["path"]] = custody.read(output / p["path"], p, REPORT_LIMIT)
    if report["status"] != "PASS_PORTABLE_EXACT31A_POWER37_NATIVE_COMPARISON":
        A.need(report["status"] == "FAIL_PORTABLE_EXACT31A_POWER37_NATIVE_COMPARISON"
               and report["complete"] is False and report["native_numeric_qualification"] is False,
               "failed actual collector never gains numeric qualification")
        observed = []
        table = modules["supervisor"].process_table()
        for role in ("reference", "native"):
            prefix = role + "-process/"
            if prefix + "runner.json" not in files:
                continue
            value = A.decode(files[prefix + "runner.json"])
            for stream in ("stdout", "stderr"):
                data = files[prefix + "runner." + stream]
                pin = A.identity(data)
                A.need(pin["bytes"] == value[stream + "_bytes"]
                       and pin["sha256"] == value[stream + "_sha256"],
                       "whole failed original process stream")
            if value["started"] is True:
                A.need(type(value["exit_code"]) is int and value["running_descendants_after_cleanup"] == [],
                       "failed actual child has stopped")
                for row in value["tracked_processes"]:
                    now = table.get(row["pid"])
                    A.need(now is None or now["start_ticks"] != row["start_ticks"]
                           or now["state"] in ("Z", "X"), "failed exact original child incarnation stopped")
            observed.append(dict(role=role, receipt=value))
        custody.stable()
        return dict(schema="heptatorch.i64-tensor-power.portable-functional-readback.v1",
            status="PASS_COMPLETE_FAILED_PORTABLE_POWER_FUNCTIONAL_RETENTION",
            original_report=dict(pin=report_pin, value=report), complete_artifacts=pins,
            original_failed_processes=observed, native_numeric_qualification=False,
            actual_Torch_reexecuted=False, actual_HIA_reexecuted=False,
            full_PyTorch_qualification=False)
    A.need(report["complete"] is True and report["native_numeric_qualification"] is True
           and report["actual_Torch_executed"] is True and report["actual_HIA_execution"] is True
           and report["primary_failure"] is None and "retention_error" not in report,
           "complete successful finite native/reference population")
    with S.deadline(I["oracle_read_seconds"], "whole stopped portable exact31a source oracle"):
        oracle = S.oracle_read(A, I, root, modules, oracle_binding_path, oracle_binding_sha256)
    A.need(A.same(report["historical_producer_context"], oracle["portable_readback"]["producer_context"]),
           "historical producer context stays separate from the current consumer")
    with S.deadline(600, "whole stopped power source/profile"):
        profile = S.profile_read(A, I, root, modules, profile_root)
    for role, value in (("oracle", S.oracle_binding(A, oracle)), ("profile", S.profile_binding(A, profile))):
        for stage in ("before", "after"):
            A.need(A.same(report[role + "_" + stage], value)
                   and A.same(A.decode(files[role + "-" + stage + ".json"]), value),
                   "complete original before/after admission agrees with new whole readback")
    request_raw = files["reference-request.json"]
    request = A.decode(request_raw)
    request_pin = dict(path=str(output / "reference-request.json"), **A.identity(request_raw))
    A.need(A.same(request_pin, report["reference_request"])
           and request["source_commit"] == S.COMMIT and request["build_version"] == I["oracle_build_version"]
           and A.same(request["oracle"], S.oracle_binding(A, oracle))
           and request["consumer_job"] == job
           and A.same(request["historical_producer_job"], oracle["portable_readback"]["producer_context"])
           and request["identity_report_domain"] == "current_portable_consumer"
           and request["installed"] == str(oracle_root / "work/installed")
           and request["python"] == str(oracle_root / "work/installed/bin/python")
           and request["source"] == parameters["artifact_root"]
           and request["source_boundary"] == "complete relocated producer archive; import exclusion root"
           and request["output"] == str(output / "reference")
           and A.same(request["functional_input"], report["input"])
           and A.same(request["programs"], I["programs"]) and A.same(request["cases"], I["cases"]),
           "whole actual request bound to the current portable installation and historical source build")
    identity_raw, identity_pin = modules["oracle"].read_bytes(oracle_root / "identity.json", 512 << 20)
    identity = A.decode(identity_raw)
    A.need(A.same(request["original_identity_report"], identity_pin)
           and request["version"] == identity["version"] and request["import_files"] == identity["files"]
           and A.same(identity, oracle["portable_readback"]["fresh_installation"]["value"]["identity"]),
           "original full installed identity, not a self-declared Git string")
    reference = S.inspect_reference(A, custody, I, root, modules, cases,
                                     output / "reference-request.json", output / "reference")
    expected_commands = [command_reference(I, root, request, request_pin, output),
                         command_native(I, root, profile_root, output)]
    A.need([p["role"] for p in report["processes"]] == ["reference", "native"],
           "both original children, in order, with no retries")
    processes = []
    for role, argv, original in zip(("reference", "native"), expected_commands, report["processes"]):
        stopped = terminal(A, custody, modules, output / (role + "-process"), argv, 600, {0}, True)
        A.need(A.same(original, dict(role=role, **stopped)), "entire original stopped supervisor result")
        processes.append(stopped)
    A.need(reference["report"]["process"]["pid"] == processes[0]["value"]["pid"]
           and A.same(report["reference"], reference["report_pin"]),
           "complete reference report belongs to exact stopped child")
    ref_stdout = A.decode(files["reference-process/runner.stdout"])
    A.need(ref_stdout == dict(status=reference["report"]["status"], report=reference["report_pin"],
                              actual_Torch_executed=True), "entire actual reference stdout")
    np = I["programs"]["native"]
    N = A.load_module(bodies[np["path"]], root / np["path"], "_power_stopped_native")
    with S.deadline(600, "whole stopped ordinary values and Owner"):
        native = N.read_native(root, input_path, input_sha256, profile_root,
            output / "reference-request.json", output / "reference", output / "native")
    A.need(native["report"]["process"]["pid"] == processes[1]["value"]["pid"]
           and A.same(report["native"], native["original_report"])
           and A.same(native["report"]["profile"], S.profile_binding(A, profile)),
           "whole new native report and actual exact profile binding")
    native_stdout = A.decode(files["native-process/runner.stdout"])
    A.need(native_stdout == dict(status=native["status"], original_report=native["original_report"],
        cases=37, actual_calls=111, native_numeric_qualification=False, requires_parent_oracle_admission=True),
        "entire actual native driver stdout")
    expected_scope = dict(cases=37, public_forms=I["forms"], calls_each=111,
        overload="pow.Tensor_Tensor", dtype="int64", requires_grad=False,
        source_runtime=I["source_runtime"], source_commit=S.COMMIT,
        complete_shape_stride_dtype_version_and_values=True, original_owner_release_and_transport_gates=True)
    A.need(A.same(report["qualification_scope"], expected_scope), "only the actual finite power scope qualifies")
    custody.stable()
    return dict(schema="heptatorch.i64-tensor-power.portable-functional-readback.v1",
        status="PASS_COMPLETE_PORTABLE_EXACT31A_POWER37_FUNCTIONAL_READBACK",
        original_report=dict(pin=report_pin, value=report), complete_artifacts=pins,
        complete_reference=reference, complete_native=native, complete_processes=processes,
        exact_oracle_binding=S.oracle_binding(A, oracle), profile_binding=S.profile_binding(A, profile),
        qualification_scope=expected_scope, native_numeric_qualification=True,
        actual_Torch_reexecuted=False, actual_HIA_reexecuted=False, full_PyTorch_qualification=False)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    for name in ("repository", "input", "input-sha256", "oracle-binding", "oracle-binding-sha256",
                 "profile-root", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--read-output")
    args = parser.parse_args()
    S = load_support(args.repository)
    A = S.utility(args.repository)
    code, summary = 1, None
    try:
        if args.mode == "read":
            A.need(args.read_output is not None, "explicit fresh complete readback destination")
            read_output = Path(args.read_output).absolute()
            A.no_links(read_output)
            A.need(read_output.parent.is_dir() and not read_output.exists()
                   and all(not read_output.is_relative_to(Path(p).absolute())
                           for p in (args.output, args.repository, args.oracle_binding, args.profile_root)),
                   "readback never changes an original tree")
        else:
            A.need(args.read_output is None, "run only creates its fresh original output")
        with S.deadline(7800 if args.mode == "run" else 4200, "complete finite portable collector " + args.mode):
            if args.mode == "run":
                result = run(args.repository, args.input, args.input_sha256,
                             args.oracle_binding, args.oracle_binding_sha256, args.profile_root, args.output)
                report = result["report"]
                summary = dict(status=report["status"], report=result["report_pin"],
                    actual_Torch_executed=report["actual_Torch_executed"],
                    actual_HIA_execution=report["actual_HIA_execution"],
                    native_numeric_qualification=report["native_numeric_qualification"],
                    full_PyTorch_qualification=False)
                code = 0 if report["complete"] else 1
            else:
                result = read_complete(args.repository, args.input, args.input_sha256,
                                      args.oracle_binding, args.oracle_binding_sha256, args.profile_root, args.output)
                parameters = result["original_report"]["value"]["oracle_parameters"]
                for name in ("installation_root", "producer_checkout", "artifact_root", "artifact_archive"):
                    A.need(not read_output.is_relative_to(Path(parameters[name])),
                           "new collector readback does not change any portable source")
                for name in ("origin", "installation_report", "installation_readback"):
                    A.need(read_output != Path(parameters[name]["path"]),
                           "readback preserves every complete original evidence file")
                pin = A.json_report(read_output, result)
                summary = dict(status=result["status"], readback=pin,
                               native_numeric_qualification=result["native_numeric_qualification"],
                               full_PyTorch_qualification=False)
                code = 0
    except BaseException as failure:
        summary = dict(status="FAIL_POWER_FUNCTIONAL_DRIVER", error=dict(type=type(failure).__name__,
                       message=str(failure), traceback=traceback.format_exc()),
                       native_numeric_qualification=False, full_PyTorch_qualification=False)
    print(A.encode(summary).decode(), end="", flush=True)
    return code

if __name__ == "__main__":
    raise SystemExit(main())
