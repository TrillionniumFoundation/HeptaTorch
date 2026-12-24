"""Real HIA forward/backward/SGD closure cases on one fixed current r46 image."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

P = Path(__file__).absolute().parent
spec = importlib.util.spec_from_file_location("sgd_closure_native_support", P / "case_support.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
need = C.need


class ClosureFailure(Exception):
    pass


class ClosureBaseFailure(BaseException):
    pass


class PublishedNoGradClosure(Exception):
    pass


def load_owner(inputs):
    pin = inputs.value["programs"]["owner_observer"]
    raw = inputs.read(pin)
    path = inputs.root / pin["path"]
    spec = importlib.util.spec_from_file_location("sgd_closure_exact_owner", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(C.whole(path, pin)[0] == raw, "unchanged complete original Owner observer")
    return module


def packed(dtype, values):
    return struct.pack("<" + str(len(values)) + ("f" if dtype == "float32" else "d"), *values)


def tensor_value(tensor, dtype, expected):
    raw = tensor.to_bytes()
    need(raw == packed(dtype, expected), "exact native value bytes")
    return dict(identity=C.identity(raw), hex=raw.hex(), expected=expected)


def complete_trace(directory, pid):
    raw, fact = C.whole(directory / "transport.json")
    value = json.loads(raw)
    need(value["pid"] == pid and value["exit_code"] == 0 and value["process_stopped"] is True
         and value["clean_eof"] is True and value["error"] is None
         and value["cleanup_errors"] == [] and value["stderr"]["bytes"] == 0
         and value["stdout_after_responses"]["bytes"] == 0
         and value["automatic_request_retry"] is False
         and value["attempted_frames"] == value["completed_frames"],
         "original native transport exit, both EOFs, complete frames and cleanup")
    facts = {}
    for name in ("requests.frames.bin", "responses.frames.bin", "frames.jsonl",
                 "stderr.bin", "stdout-after-responses.bin"):
        data, current = C.whole(directory / name)
        expected = value[name] if name in value else value["stderr" if name == "stderr.bin" else "stdout_after_responses"]
        need(current["identity"]["bytes"] == expected["bytes"]
             and current["identity"]["sha256"] == expected["sha256"], "complete native trace file")
        facts[name] = current
    return dict(fact=fact, value=value, complete_files=facts)


def lock_after_error(session):
    import threading
    observed = []
    def worker():
        ok = session._gate.acquire(timeout=2)
        observed.append(ok)
        if ok:
            session._gate.release()
    thread = threading.Thread(target=worker)
    thread.start()
    thread.join(3)
    need(not thread.is_alive() and observed == [True], "real native session lock released after closure exit")


def run_case(lib, owner_module, native, native_pin, case, directory):
    directory.mkdir(parents=True, exist_ok=False)
    dtype_name = case["dtype"]
    dtype = getattr(lib, dtype_name)
    session = observer = optimizer = None
    held = []
    primary = None
    cleanup = []
    result = dict(name=case["name"], phase=case["phase"], kind=case["kind"],
                  dtype=dtype_name, prior_grad_enabled=case["prior_grad_enabled"], status="RUNNING")
    try:
        session = lib.TensorSession(native, expected_sha256=native_pin["sha256"], timeout=20,
                                    trace_directory=directory / "native" / "trace")
        result["native_pid"] = session.native.pid
        parameter = session.tensor([2.0, -1.0], dtype=dtype, requires_grad=True)
        held.append(parameter)
        observer = owner_module.Collector(session.native, directory / "native" / "owners")
        result["root_owner"] = observer.bind_root(parameter._handle)
        result["root_descriptor"] = dict(observer.root)
        optimizer = lib.optim.SGD([parameter], **case["options"])
        initial_bytes, initial_version = parameter.to_bytes(), parameter._version
        need(initial_bytes == packed(dtype_name, [2.0, -1.0]), "actual native initial leaf")
        observations, updates = [], []
        last_loss = []
        returned_token = object()
        failure = ClosureBaseFailure("native closure BaseException") if case["kind"] == "base-exception" else ClosureFailure("native closure exception")
        def closure():
            entry = dict(grad_enabled=lib.is_grad_enabled())
            observations.append(entry)
            optimizer.zero_grad(set_to_none=True)
            if case["phase"] == "before":
                need(entry["grad_enabled"] is False, "actual published closure inherits disabled mode")
                loss = parameter.sum()
                held.append(loss)
                last_loss[:] = [loss]
                entry["loss_requires_grad"] = loss.requires_grad
                entry["loss"] = tensor_value(loss, dtype_name, [1.0])
                need(loss.requires_grad is False, "actual original HIA forward is untracked")
                raise PublishedNoGradClosure("published optimizer did not enable its training closure")
            need(entry["grad_enabled"] is True, "actual current closure enters enabled mode")
            if case.get("nested_no_grad"):
                with lib.no_grad():
                    detached = parameter.sum()
                    held.append(detached)
                    need(detached.requires_grad is False, "explicit nested no_grad still suppresses its own graph")
                    entry["nested_untracked_loss"] = tensor_value(detached, dtype_name, case["steps"][len(updates)]["loss"])
                need(lib.is_grad_enabled() is True, "nested no_grad restores enabled closure")
            if case["kind"] == "exception-before-backward":
                raise failure
            loss = parameter.sum()
            held.append(loss)
            last_loss[:] = [loss]
            need(loss.requires_grad is True, "real forward creates a differentiable HIA graph")
            entry["loss_requires_grad"] = loss.requires_grad
            entry["loss"] = tensor_value(loss, dtype_name, case["steps"][len(updates)]["loss"])
            loss.backward()
            gradient = parameter.grad
            need(gradient is not None, "real backward publishes native leaf gradient")
            held.append(gradient)
            entry["gradient"] = tensor_value(gradient, dtype_name, [1.0, 1.0])
            gradient.release()
            if case["kind"] in ("exception-after-backward", "base-exception"):
                raise failure
            return returned_token if case.get("sentinel_return") else loss

        with lib.set_grad_enabled(case["prior_grad_enabled"]):
            if case["phase"] == "before":
                caught = None
                try:
                    optimizer.step(closure)
                except PublishedNoGradClosure as error:
                    caught = error
                need(caught is not None and len(observations) == 1,
                     "original HIA no-grad closure defect actually observed")
                need(parameter.to_bytes() == initial_bytes and parameter._version == initial_version,
                     "baseline reproduction performs no optimizer update")
                result["observed_original_defect"] = dict(type=type(caught).__name__, message=str(caught))
            elif case["kind"] in ("exception-before-backward", "exception-after-backward", "base-exception"):
                caught = None
                try:
                    optimizer.step(closure)
                except BaseException as error:
                    caught = error
                need(caught is failure, "exact actual closure exception object propagated")
                need(parameter.to_bytes() == initial_bytes and parameter._version == initial_version,
                     "closure failure prevents every native SGD parameter update")
                result["closure_error"] = dict(type=type(caught).__name__, message=str(caught))
            elif case["kind"] == "invalid-closure":
                caught = None
                try:
                    optimizer.step(0)
                except TypeError as error:
                    caught = error
                need(caught is not None and str(caught) == "closure must be callable",
                     "original invalid closure type/message")
                need(parameter.to_bytes() == initial_bytes and parameter._version == initial_version
                     and observations == [], "invalid closure changes no parameter")
            elif case["kind"] == "no-closure-no-gradient":
                need(parameter.grad is None and optimizer.step() is None, "absent closure and absent gradient")
                need(parameter.to_bytes() == initial_bytes and parameter._version == initial_version,
                     "grad=None retains skip behavior")
            else:
                for step in case["steps"]:
                    before_version = parameter._version
                    returned = optimizer.step(closure)
                    need(returned is (returned_token if case.get("sentinel_return") else last_loss[0]),
                         "exact original closure return object")
                    need(parameter._version == before_version + 1, "one native parameter version increment")
                    record = dict(parameter=tensor_value(parameter, dtype_name, step["parameter"]),
                                  version_increment=1, exact_closure_return=True)
                    gradient = parameter.grad
                    need(gradient is not None, "step retains native gradient")
                    held.append(gradient)
                    record["gradient"] = tensor_value(gradient, dtype_name, [1.0, 1.0])
                    gradient.release()
                    if step.get("momentum") is not None:
                        buffer = optimizer.state[parameter]["momentum_buffer"]
                        held.append(buffer)
                        record["momentum"] = tensor_value(buffer, dtype_name, step["momentum"])
                    session.audit()
                    record["complete_owner"] = observer.capture("after-step-" + str(len(updates) + 1))["record"]
                    updates.append(record)
                    need(lib.is_grad_enabled() is case["prior_grad_enabled"], "ambient mode restored before next step")
            need(lib.is_grad_enabled() is case["prior_grad_enabled"],
                 "ambient native caller mode restored after closure success or failure")
        need(lib.is_grad_enabled() is True, "case outer mode restored")
        lock_after_error(session)
        result.update(status="PASS", closure_observations=observations, native_updates=updates,
                      closure_calls=len(observations), lock_released=True, original_return_preserved=True)
        session.audit()
        result["pre_cleanup_owner"] = observer.capture("before-public-release")["record"]
    except BaseException as error:
        primary = error
        result.update(status="FAIL", primary=dict(type=type(error).__name__, message=str(error),
                                                  traceback=traceback.format_exc()))
    finally:
        if session is not None:
            try:
                if not session.closed:
                    live = list(session._tensors.values())
                    if optimizer is not None:
                        optimizer.state.clear()
                    for tensor in reversed(live):
                        if not tensor._released:
                            tensor.release()
                    session.audit()
                    if observer is not None:
                        result["final_owner"] = observer.finish_after_release()
            except BaseException as error:
                cleanup.append(dict(stage="complete-public-release-and-owner", type=type(error).__name__,
                                    message=str(error), traceback=traceback.format_exc()))
            try:
                session.close()
            except BaseException as error:
                cleanup.append(dict(stage="original-native-close", type=type(error).__name__,
                                    message=str(error), traceback=traceback.format_exc()))
            try:
                result["complete_native_transport"] = complete_trace(directory / "native" / "trace", session.native.pid)
            except BaseException as error:
                cleanup.append(dict(stage="complete-native-trace-readback", type=type(error).__name__,
                                    message=str(error), traceback=traceback.format_exc()))
        result["cleanup_errors"] = cleanup
        if cleanup:
            result["status"] = "FAIL"
        if lib.is_grad_enabled() is not True:
            cleanup.append(dict(stage="gradient-mode-restore", type="AssertionError",
                                message="native case leaked Python grad mode"))
            result["status"] = "FAIL"
        C.put_json(directory / "case-report.json", result)
    return result


def verify_client(root, expected):
    actual = sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())
    need(actual == sorted(expected), "complete exact current client membership")
    return {name: C.whole(root / name, pin)[1] for name, pin in expected.items()}


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--repository", required=True, type=Path)
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--input-sha256", required=True)
    ap.add_argument("--native", required=True, type=Path)
    ap.add_argument("--client14", required=True, type=Path)
    ap.add_argument("--phase", required=True, choices=("before", "after"))
    ap.add_argument("--output", required=True, type=Path)
    a = ap.parse_args()
    inputs = C.Inputs(a.repository, a.input, a.input_sha256)
    output = inputs.fresh(a.output)
    native = C.direct(a.native)
    _, native_fact = C.whole(native, inputs.value["native"]["image"])
    client = C.direct(a.client14)
    expected = dict(inputs.value["native"]["client14_before"])
    if a.phase == "after":
        expected["heptatorch/optim.py"] = inputs.value["profiles"]["r46"]["after"]
    client_facts = verify_client(client, expected)
    lib = C.load_package(client / "heptatorch", "sgd_closure_actual_" + a.phase)
    owner = load_owner(inputs)
    plan = json.loads(inputs.read(inputs.value["programs"]["native_cases"]))
    cases = [x for x in plan["cases"] if x["phase"] == a.phase]
    need(len(cases) == (2 if a.phase == "before" else 26), "fixed actual functional case population")
    results = []
    for index, case in enumerate(cases):
        result = run_case(lib, owner, native, inputs.value["native"]["image"],
                          case, output / ("%02d-" % index + case["name"]))
        results.append(result)
        if result["cleanup_errors"]:
            break
    client_after = verify_client(client, expected)
    need(client_after == client_facts and C.whole(native, inputs.value["native"]["image"])[1] == native_fact,
         "all current client and executable bytes and physical facts unchanged")
    inputs.verify_unchanged()
    pids = [r["native_pid"] for r in results if "native_pid" in r]
    passed = (len(results) == len(cases) and len(pids) == len(cases)
              and len(set(pids)) == len(pids) and all(r["status"] == "PASS" for r in results))
    report = dict(schema="heptatorch.sgd-closure-grad-mode.actual-native-cases.v1",
                  status="PASS_ACTUAL_HIA_CLOSURE_CASES" if passed else "FAIL_ACTUAL_HIA_CLOSURE_CASES",
                  phase=a.phase, cases=results, expected_case_names=[x["name"] for x in cases],
                  actual_native_processes=len(pids), native=native_fact, complete_client14=client_facts,
                  complete_bound_input_facts=inputs.watch,
                  reference_arithmetic="fixed exact binary32/binary64 expectations; no Python Tensor implementation",
                  actual_Torch_reference_executed=False, fresh_HIA_compilation=False,
                  default_runtime_promoted=False, full_PyTorch_complete=False)
    C.put_json(output / "native-report.json", report)
    print(json.dumps(dict(status=report["status"], phase=a.phase, completed_cases=len(results),
                          expected_cases=len(cases), actual_native_processes=len(pids)), sort_keys=True), flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
