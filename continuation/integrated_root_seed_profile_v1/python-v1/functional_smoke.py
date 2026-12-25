"""Exercise an installed HIA profile through its public Python factory.

Three finite exact-arithmetic examples verify installation, import, native
execution and clean process exit. They do not qualify full PyTorch semantics.
"""
import argparse
import hashlib
import importlib
import json
from pathlib import Path
import struct
import sys
import traceback

PROFILE = "operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1"
CASES = (
    dict(name="f32_square_sum_default_backward", dtype="float32", format="f",
         values=[2.0], loss=4.0, gradient=[4.0], selected=False),
    dict(name="f64_square_sum_default_backward", dtype="float64", format="d",
         values=[1.5, -2.0], loss=6.25, gradient=[3.0, -4.0], selected=False),
    dict(name="f32_square_sum_selected_leaf_backward", dtype="float32", format="f",
         values=[-3.0, 0.0, 2.0], loss=13.0, gradient=[-6.0, 0.0, 4.0], selected=True),
)
TRACE_FILES = (
    ("requests.frames.bin", "requests.frames.bin"),
    ("responses.frames.bin", "responses.frames.bin"),
    ("frames.jsonl", "frames.jsonl"),
    ("stderr.bin", "stderr"),
    ("stdout-after-responses.bin", "stdout_after_responses"),
)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def error_record(error):
    return dict(type=type(error).__name__, message=str(error),
                traceback=traceback.format_exc(),
                notes=list(getattr(error, "__notes__", ())))


def write_json(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
    need(path.read_bytes() == raw, "complete functional report readback")
    return identity(raw)


def read_transport(trace, binary, pid):
    original = (trace / "transport.json").read_bytes()
    report = json.loads(original)
    need(type(report) is dict, "original native transport object")
    checks = dict(
        same_actual_pid=type(pid) is int and pid > 0 and report.get("pid") == pid,
        exit_zero=report.get("exit_code") == 0,
        stopped=report.get("process_stopped") is True,
        clean_eof=report.get("clean_eof") is True,
        no_cleanup_errors=report.get("cleanup_errors") == [],
        no_transport_error=report.get("error") is None,
        no_retry=report.get("automatic_request_retry") is False,
    )
    attempted, completed = report.get("attempted_frames"), report.get("completed_frames")
    checks["complete_actual_calls"] = (
        type(attempted) is int and attempted > 0 and attempted == completed)
    expected = {name: binary[name] for name in ("bytes", "sha256")}
    checks["same_binary_before"] = report.get("binary_before") == expected
    checks["same_binary_after"] = report.get("binary_after") == expected
    files = {}
    for filename, field in TRACE_FILES:
        complete = (trace / filename).read_bytes()
        pin = identity(complete)
        files[filename] = pin
        checks["whole_" + filename] = report.get(field) == pin
    checks["empty_stderr"] = files["stderr.bin"]["bytes"] == 0
    checks["empty_stdout_tail"] = files["stdout-after-responses.bin"]["bytes"] == 0
    return dict(
        original_transport=dict(path=str(trace / "transport.json"), **identity(original)),
        original_report=report, complete_trace_files=files, checks=checks)


def run_case(profile, case, output, timeout):
    root = output / case["name"]
    root.mkdir()
    trace = root / "native"
    record = dict(
        name=case["name"], expected=dict(case),
        status="FAIL", checks={}, error=None, retention_errors=[])
    session = None
    try:
        api = profile.api
        binary = profile.binary
        with profile.session(timeout=timeout, trace_directory=trace) as session:
            record["pid"] = session.native.pid
            record["binary_before"] = dict(session.native.identity)
            x = session.tensor(case["values"], dtype=getattr(api, case["dtype"]),
                               requires_grad=True)
            squared = x.square()
            loss = squared.sum()
            loss_bytes = loss.to_bytes()
            loss_item = loss.item()
            loss_shape = list(loss.shape)
            loss_dtype = loss.dtype.name
            if case["selected"]:
                backward_result = loss.backward(inputs=[x])
            else:
                backward_result = loss.backward()
            gradient = x.grad
            if gradient is None:
                gradient_bytes, gradient_values = None, None
                gradient_shape, gradient_dtype = None, None
            else:
                gradient_bytes = gradient.to_bytes()
                gradient_values = gradient.tolist()
                gradient_shape = list(gradient.shape)
                gradient_dtype = gradient.dtype.name
            record["observed"] = dict(
                loss_bytes_hex=loss_bytes.hex(), loss_item_repr=repr(loss_item),
                loss_shape=loss_shape, loss_dtype=loss_dtype,
                gradient_present=gradient is not None,
                gradient_bytes_hex=None if gradient_bytes is None else gradient_bytes.hex(),
                gradient_values_repr=repr(gradient_values),
                gradient_shape=gradient_shape, gradient_dtype=gradient_dtype,
                backward_returned_none=backward_result is None)
        expected_loss = struct.pack("<" + case["format"], case["loss"])
        expected_gradient = struct.pack(
            "<" + case["format"] * len(case["gradient"]), *case["gradient"])
        record["checks"] = dict(
            expected_profile=profile.profile == PROFILE,
            binary_matches_profile=record["binary_before"] == {
                name: binary[name] for name in ("bytes", "sha256")},
            scalar_shape=loss_shape == [],
            loss_dtype=loss_dtype == case["dtype"],
            loss_bytes=loss_bytes == expected_loss,
            loss_item=loss_item == case["loss"],
            backward_returns_none=backward_result is None,
            gradient_present=gradient is not None,
            gradient_shape=gradient_shape == [len(case["values"])],
            gradient_dtype=gradient_dtype == case["dtype"],
            gradient_bytes=gradient_bytes == expected_gradient,
            gradient_values=gradient_values == case["gradient"],
            session_closed=session.closed is True,
        )
    except BaseException as error:
        record["error"] = error_record(error)
    finally:
        if session is not None:
            record["session_closed_after_context"] = session.closed
        try:
            if (trace / "transport.json").is_file():
                record["transport"] = read_transport(trace, profile.binary, record.get("pid"))
            else:
                record["retention_errors"].append("Original native transport report is absent.")
        except BaseException as error:
            record["retention_errors"].append(error_record(error))
    transport_ok = (
        "transport" in record and all(record["transport"]["checks"].values()))
    passed = (record["error"] is None and not record["retention_errors"]
              and bool(record["checks"]) and all(record["checks"].values())
              and transport_ok)
    record["status"] = "PASS" if passed else "FAIL"
    record["complete_case_report"] = dict(
        path=str(root / "case.json"),
        **write_json(root / "case.json", record))
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--installation", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--timeout", type=float, default=120)
    args = parser.parse_args()
    installation = args.installation.resolve(strict=True)
    output = args.output.resolve()
    need(not output.exists(), "functional output must be fresh")
    need(not output.is_relative_to(installation), "evidence must be outside the installation")
    output.mkdir(parents=True)
    initial_program = Path(__file__).read_bytes()
    report = dict(
        schema="heptatorch.installed-integrated-operator-profile.functional-smoke.v1",
        status="FAIL", profile=PROFILE, installation=str(installation),
        program=dict(path=str(Path(__file__).resolve()), **identity(initial_program)),
        expected_case_names=[case["name"] for case in CASES],
        cases=[], error=None, profile_context_closed_normally=False,
        complete_trace_readback=False,
        reference="Exact finite sum-of-squares values and gradients; no Torch execution.",
        actual_Torch_execution=False, source506_qualification=False,
        complete_native_workload_qualification=False,
        full_PyTorch_qualification=False,
        new_protocol_test_cases=False, new_memory_stress_cases=False)
    old_path = list(sys.path)
    try:
        need("heptatorch_integrated" not in sys.modules,
             "functional worker requires a fresh profile-loader import")
        sys.path.insert(0, str(installation))
        loader = importlib.import_module("heptatorch_integrated")
        origin = Path(loader.__file__).resolve(strict=True)
        need(origin.is_relative_to(installation), "loader must come from this installation")
        report["loader"] = dict(path=str(origin), **identity(origin.read_bytes()))
        with loader.open_profile(installation, profile=PROFILE) as profile:
            report["client_namespace"] = profile.api.__name__
            report["profile_binary"] = profile.binary
            report["profile_qualification_before"] = profile.qualification
            need(profile.profile == PROFILE, "exact requested profile")
            for case in CASES:
                result = run_case(profile, case, output, args.timeout)
                report["cases"].append(result)
                if result["error"] is not None or result["retention_errors"]:
                    break
                if ("transport" not in result
                        or not all(result["transport"]["checks"].values())):
                    break
            report["profile_qualification_after"] = profile.qualification
        report["profile_context_closed_normally"] = True
        need(Path(__file__).read_bytes() == initial_program,
             "functional program changed during execution")
    except BaseException as error:
        report["error"] = error_record(error)
    finally:
        sys.path[:] = old_path
    complete = (
        [case["name"] for case in report["cases"]] == report["expected_case_names"]
        and all(case["status"] == "PASS" for case in report["cases"])
        and report["error"] is None and report["profile_context_closed_normally"])
    report["status"] = "PASS_INSTALLED_PROFILE_FUNCTIONAL_SMOKE" if complete else "FAIL"
    report["complete_trace_readback"] = (
        len(report["cases"]) == len(CASES)
        and all("transport" in case and all(case["transport"]["checks"].values())
                and not case["retention_errors"] for case in report["cases"]))
    report["passed_cases"] = sum(case["status"] == "PASS" for case in report["cases"])
    report["native_processes_observed"] = sum(
        type(case.get("pid")) is int and case["pid"] > 0 for case in report["cases"])
    report["original_profile_qualification_unchanged"] = (
        report.get("profile_qualification_before") is not None
        and report.get("profile_qualification_before") == report.get("profile_qualification_after"))
    complete = complete and report["original_profile_qualification_unchanged"]
    if not complete:
        report["status"] = "FAIL"
    pin = write_json(output / "functional-report.json", report)
    print(json.dumps(dict(status=report["status"], cases=report["passed_cases"],
                          report=pin), sort_keys=True, allow_nan=False))
    return 0 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
