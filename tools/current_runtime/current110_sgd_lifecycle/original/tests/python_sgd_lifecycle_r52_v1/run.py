#!/usr/bin/env python3
"""Exercise SGD closure modes and real native gradient-reference lifetimes."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import traceback


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def write_json(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def plan():
    kinds = ("closure_enabled", "closure_disabled", "closure_error_enabled",
             "closure_error_disabled", "closure_baseerror_disabled",
             "step_hidden", "step_retained", "step_shared", "zero_none_hidden",
             "zero_value_hidden", "zero_value_shared", "native_failure", "no_gradient")
    return [{"name": dtype + "_" + kind, "dtype": dtype, "kind": kind}
            for dtype in ("float32", "float64") for kind in kinds]


def weak_alive(ht, session, weak):
    try:
        hold = session.native.command(43, weak)
    except ht.NativeError as error:
        need(error.status == 6, "expired Storage must reject weak lock with status 6")
        return False
    need(not hold.payload and hold.value != 0, "weak lock returned a public StrongHold")
    released = session.native.command(45, hold.value)
    need(released.value == 1 and not released.payload, "temporary StrongHold release")
    return True


def storage_words(session, handle):
    row = session.native.command(51, handle)
    need(row.value == handle and len(row.payload) == 64, "complete native Storage metadata")
    return list(struct.unpack("<8Q", row.payload))


def make_assignment(ht, session, dtype, *, shared=False, retained=False):
    parameters = [session.tensor([2.0, 3.0], dtype=dtype, requires_grad=True)]
    if shared:
        parameters.append(session.tensor([4.0, 5.0], dtype=dtype, requires_grad=True))
    gradient = session.tensor([4.0, 6.0], dtype=dtype)
    weak = session.native.command(42, gradient._handle)
    need(weak.value != 0 and not weak.payload, "native weak Storage reference")
    storage = gradient.metadata().storage_id
    for parameter in parameters:
        parameter.grad = gradient
    if not retained:
        gradient.release()
        gradient = None
    return parameters, gradient, weak.value, storage


def exercise_closure(ht, session, case, observation):
    dtype = getattr(ht, case["dtype"])
    enabled = case["kind"].endswith("_enabled")
    failing = "error" in case["kind"]
    base_error = "baseerror" in case["kind"]
    x = session.tensor([2.0, 3.0], dtype=dtype, requires_grad=True)
    optimizer = ht.optim.SGD([x], lr=0.125)
    before = x.to_bytes().hex(), x._version
    called, losses = [], []
    observation.update(closure_modes=called, caller_mode=enabled)

    class StopTraining(BaseException):
        pass

    error = StopTraining("caller stopped training") if base_error else RuntimeError("caller closure failure")

    def closure():
        called.append(ht.is_grad_enabled())
        need(ht.is_grad_enabled(), "SGD must enable gradients for its closure")
        if failing:
            raise error
        product = x * x
        loss = product.sum()
        losses.append((product, loss))
        need(loss.requires_grad, "closure loss must have a native gradient graph")
        loss.backward()
        return loss

    with ht.set_grad_enabled(enabled):
        if failing:
            try:
                optimizer.step(closure)
            except BaseException as actual:
                need(actual is error, "closure exception must propagate unchanged")
            else:
                raise AssertionError("closure exception was swallowed")
            need((x.to_bytes().hex(), x._version) == before,
                 "closure failure must precede optimizer mutation")
            result = None
        else:
            result = optimizer.step(closure)
            need(result is losses[0][1], "step must return the exact single closure result")
            need(result.item() == 13.0 and x.tolist() == [1.5, 2.25],
                 "actual native forward, backward and SGD values")
            gradient = x.grad
            need(gradient.tolist() == [4.0, 6.0], "actual native closure gradient")
            gradient.release()
        need(ht.is_grad_enabled() is enabled, "restore caller mode before step returns or raises")
    need(called == [True] and ht.is_grad_enabled(), "one closure invocation and outer mode restoration")
    observation.update({"closure_modes": called, "caller_mode": enabled,
                   "mode_restored": True, "raised_original_exception": failing,
                   "parameter": x.tolist(), "version_delta": x._version - before[1],
                   "loss": None if result is None else result.item()})
    for product, loss in losses:
        loss.release()
        product.release()
    x.grad = None
    x.release()
    return observation


def exercise_lifetime(ht, session, case, observations):
    dtype = getattr(ht, case["dtype"])
    kind = case["kind"]
    if kind == "no_gradient":
        x = session.tensor([2.0, 3.0], dtype=dtype, requires_grad=True)
        optimizer = ht.optim.SGD([x], lr=0.125)
        before = x.to_bytes().hex(), x._version
        for _ in range(5):
            need(optimizer.step() is None, "ordinary no-gradient step return")
            optimizer.zero_grad(set_to_none=False)
            optimizer.zero_grad(set_to_none=True)
        need(x.grad is None and (x.to_bytes().hex(), x._version) == before,
             "missing gradients must not allocate a gradient or mutate parameters")
        x.release()
        observations.update(steps=5, parameter_unchanged=True, gradient=None)
        return observations

    shared = kind in ("step_shared", "zero_value_shared", "native_failure")
    retained = kind == "step_retained"
    parameters, gradient, weak, storage = make_assignment(ht, session, dtype,
                                                        shared=shared, retained=retained)
    optimizer = ht.optim.SGD(parameters, lr=0.125)
    before = [(p.to_bytes().hex(), p._version) for p in parameters]
    observations["initial_storage"] = storage_words(session, storage)
    need(weak_alive(ht, session, weak), "bound gradient must initially retain Storage")
    if kind == "native_failure":
        request = session.native.request
        mutations = []

        def reject_late_update(commands):
            commands = tuple(commands)
            if commands and commands[0][0] in (9, 60130, 61130):
                need(len(commands) == 2 and all(c[0] == commands[0][0] for c in commands),
                     "both parameter updates must share one native transaction")
                mutations.append(commands)
                invalid = list(commands[-1])
                invalid[1 if invalid[0] == 9 else 2] = 0
                commands = commands[:-1] + (tuple(invalid),)
            return request(commands)

        session.native.request = reject_late_update
        try:
            try:
                optimizer.step()
            except ht.NativeError as error:
                need(error.status == 1, "actual invalid-handle rejection")
            else:
                raise AssertionError("native failure control did not reject")
        finally:
            session.native.request = request
        need(len(mutations) == 1 and [(p.to_bytes().hex(), p._version) for p in parameters] == before,
             "failed native transaction must preserve both parameter values and versions")
        observations["native_failure_status"] = 1
    elif kind.startswith("step_"):
        for _ in range(5):
            need(optimizer.step() is None, "ordinary native SGD return")
        expected = [[-0.5, -0.75], [1.5, 1.25]]
        need([p.tolist() for p in parameters] == expected[:len(parameters)],
             "five native SGD updates with an unchanged shared gradient")
        need([p._version for p in parameters] == [initial[1] + 5 for initial in before],
             "one native version increment per update")
        observations["steps"] = 5
    else:
        none = kind == "zero_none_hidden"
        for _ in range(5):
            optimizer.zero_grad(set_to_none=none)
        if none:
            need(all(p.grad is None for p in parameters), "set_to_none removes gradient bindings")
        else:
            for parameter in parameters:
                observed = parameter.grad
                need(observed.tolist() == [0.0, 0.0], "native zero_grad preserves and zeros the binding")
                observed.release()
                del observed
        observations["zero_grad_calls"] = 5

    observations["parameter_values"] = [p.tolist() for p in parameters]
    for parameter in parameters:
        parameter.grad = None
    if retained:
        need(gradient.tolist() == [4.0, 6.0] and weak_alive(ht, session, weak),
             "optimizer must preserve the caller's independently held gradient reference")
        observations["external_gradient_preserved"] = True
        gradient.release()
    observations["final_storage"] = storage_words(session, storage)
    observations["storage_expired"] = not weak_alive(ht, session, weak)
    need(observations["storage_expired"],
         "SGD leaked the temporary public gradient reference returned by opcode 91")
    need(observations["final_storage"][5] == 0 and observations["final_storage"][7] == 1,
         "complete Storage metadata must show zero strong obligations and released payload")
    released = session.native.command(44, weak)
    need(released.value == 1 and not released.payload, "final weak-reference release")
    for parameter in parameters:
        parameter.release()
    return observations


def check_trace(directory, native):
    terminal = json.loads((directory / "transport.json").read_text())
    need(terminal["clean_eof"] and terminal["process_stopped"] and terminal["exit_code"] == 0
         and not terminal["cleanup_errors"], "native process closed with clean EOF")
    need(terminal["binary_before"] == terminal["binary_after"] == native,
         "native executable unchanged across the process")
    events = [json.loads(line) for line in (directory / "frames.jsonl").read_text().splitlines()]
    need(len(events) == terminal["completed_frames"], "complete frame index")
    for filename, magic, key in (("requests.frames.bin", b"HTOWNR01", "request"),
                                 ("responses.frames.bin", b"HTOWNS01", "response")):
        raw = (directory / filename).read_bytes()
        offset = 0
        for number, event in enumerate(events, 1):
            need(offset + 16 <= len(raw) and raw[offset:offset + 8] == magic,
                 "whole native transport envelope")
            size, = struct.unpack_from("<Q", raw, offset + 8)
            end = offset + 16 + size
            need(end <= len(raw) and event["frame"] == number
                 and pin(raw[offset:end]) == event[key], "whole native frame readback")
            offset = end
        need(offset == len(raw), "no unindexed trailing transport bytes")
    return len(events)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--label", required=True)
    args = parser.parse_args()
    need(not sys.flags.optimize, "assertions must be enabled")
    client = args.client.resolve()
    paths = sorted((client / "heptatorch").glob("*.py"))
    need(len(paths) == 14, "complete fourteen-file client required")
    sources = {path.name: pin(path.read_bytes()) for path in paths}
    native = pin(args.binary.read_bytes())
    need(native["sha256"] == args.expected_sha256, "exact native image required")
    sys.path.insert(0, str(client))
    import heptatorch as ht
    need(Path(ht.__file__).resolve() == client / "heptatorch/__init__.py", "selected client import")
    args.output.mkdir(parents=True, exist_ok=False)
    cases = plan()
    write_json(args.output / "plan.json", cases)
    rows = []
    for case in cases:
        row = {"case": case, "status": "FAIL", "observation": {}}
        trace = args.output / case["name"]
        try:
            with ht.TensorSession(args.binary, expected_sha256=args.expected_sha256,
                                  trace_directory=trace, timeout=120) as session:
                try:
                    row["observation"] = (exercise_closure(ht, session, case, row["observation"])
                                          if case["kind"].startswith("closure_")
                                          else exercise_lifetime(ht, session, case, row["observation"]))
                    need(session.audit(), "complete native object obligation audit")
                except BaseException:
                    row["error"] = traceback.format_exc()
                else:
                    row["status"] = "PASS"
            row["frames"] = check_trace(trace, native)
        except BaseException:
            row["status"] = "FAIL"
            row["process_or_trace_error"] = traceback.format_exc()
        finally:
            ht.set_grad_enabled(True)
        rows.append(row)
        write_json(args.output / (case["name"] + ".json"), row)
        print(json.dumps({"case": case["name"], "status": row["status"],
                          "error": row.get("error", row.get("process_or_trace_error"))}), flush=True)
    unchanged = (sources == {path.name: pin(path.read_bytes()) for path in paths}
                 and native == pin(args.binary.read_bytes()))
    passed = sum(row["status"] == "PASS" for row in rows)
    report = {"schema": "heptatorch.sgd-lifecycle.native.r52.v1", "label": args.label,
              "status": "PASS" if unchanged and passed == len(cases) else "FAIL",
              "passed": passed, "total": len(cases), "cases": rows, "native": native,
              "client": str(client), "sources": sources, "all_inputs_unchanged": unchanged,
              "runner": pin(Path(__file__).read_bytes()),
              "frames": sum(row.get("frames", 0) for row in rows),
              "numerical_oracle": "independent exact dyadic arithmetic",
              "storage_lifetime_oracle": "native weak lock and all eight Storage metadata words",
              "tensor_arithmetic": "HIA native commands",
              "full_optimizer_contract_qualified": False, "full_pytorch_rewrite_complete": False}
    write_json(args.output / "report.json", report)
    print(json.dumps({"status": report["status"], "passed": passed, "total": len(cases),
                      "frames": report["frames"]}, sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
