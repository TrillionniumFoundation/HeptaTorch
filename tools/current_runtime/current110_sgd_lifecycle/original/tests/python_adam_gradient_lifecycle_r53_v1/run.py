#!/usr/bin/env python3
"""Run real HIA Adam/AdamW gradient ownership and zeroing regressions."""
import argparse
from fractions import Fraction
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
    kinds = (
        "step_hidden", "step_retained", "step_shared_hidden", "step_shared_retained",
        "step_amsgrad_retained", "step_amsgrad_shared_retained",
        "zero_none_hidden", "zero_none_retained", "zero_none_shared_hidden",
        "zero_none_shared_retained", "zero_value_hidden", "zero_value_retained",
        "zero_value_shared_hidden", "zero_value_shared_retained",
        "zero_value_tracked_leaf", "zero_value_nonleaf", "no_gradient",
        "initialization_failure", "native_state_failure", "closure_disabled",
    )
    return [{"name": optimizer + "_" + kind, "optimizer": optimizer, "kind": kind}
            for optimizer in ("Adam", "AdamW") for kind in kinds]


def weak_alive(ht, session, weak):
    try:
        row = session.native.command(43, weak)
    except ht.NativeError as error:
        need(error.status == 6, "expired Storage must reject a weak lock with status 6")
        return False
    need(row.value != 0 and not row.payload, "native weak lock must publish a StrongHold")
    released = session.native.command(45, row.value)
    need(released.value == 1 and not released.payload, "release temporary StrongHold")
    return True


def storage_words(session, handle):
    row = session.native.command(51, handle)
    need(row.value == handle and len(row.payload) == 64, "complete eight-word Storage record")
    return list(struct.unpack("<8Q", row.payload))


def expected_parameter(initial, steps, optimizer):
    # For beta1=beta2=eps=0 and positive gradients, normalized Adam subtracts
    # exactly 1/8. AdamW additionally multiplies by 15/16 at each step.
    # Solve the recurrence independently of native moment/rsqrt/update code.
    if optimizer == "Adam":
        return [float(Fraction(value) - Fraction(steps, 8)) for value in initial]
    ratio = Fraction(15, 16) ** steps
    return [float(ratio * (value + 2) - 2) for value in initial]


def make_optimizer(ht, case, parameters):
    return getattr(ht.optim, case["optimizer"])(
        parameters, lr=0.125, betas=(0.0, 0.0), eps=0.0,
        weight_decay=0.5 if case["optimizer"] == "AdamW" else 0.0,
        amsgrad="amsgrad" in case["kind"])


def release_state(optimizer):
    seen = set()
    for values in optimizer.state.values():
        for value in values.values():
            if hasattr(value, "_handle") and id(value) not in seen:
                seen.add(id(value))
                if not value._released:
                    value.release()
    optimizer.close()


def run_closure(ht, session, case, observation):
    parameter = session.tensor([2.0, 3.0], requires_grad=True)
    optimizer = make_optimizer(ht, case, [parameter])
    held, calls = [], []

    def closure():
        calls.append(ht.is_grad_enabled())
        product = parameter * parameter
        loss = product.sum()
        loss.backward()
        held.extend((product, loss, parameter.grad))
        return loss

    with ht.no_grad():
        loss = optimizer.step(closure)
        need(not ht.is_grad_enabled(), "Adam must restore the disabled caller gradient mode")
    need(calls == [True], "the closure must execute once with gradients enabled")
    need(loss is held[1] and loss.item() == 13.0, "retain the original native closure result")
    need(not held[2]._released and held[2].tolist() == [4.0, 6.0],
         "optimizer must preserve a gradient retained by its closure")
    need(parameter.tolist() == expected_parameter([2, 3], 1, case["optimizer"]),
         "native closure step must match the independent exact update")
    observation.update(closure_modes=calls, caller_mode_restored=True,
                       returned_original_loss=True, loss=loss.item(),
                       gradient=held[2].tolist(), parameter=parameter.tolist())
    parameter.grad = None
    for tensor in reversed(held):
        tensor.release()
    release_state(optimizer)
    parameter.release()


def run_case(ht, session, case, observation):
    kind = case["kind"]
    if kind == "closure_disabled":
        run_closure(ht, session, case, observation)
        return
    initials = [[2, 3], [4, 5]] if "shared" in kind else [[2, 3]]
    parameters = [session.tensor(values, dtype=ht.float32, requires_grad=True) for values in initials]
    optimizer = make_optimizer(ht, case, parameters)
    before = [(p.to_bytes().hex(), p._version) for p in parameters]
    if kind == "no_gradient":
        for _ in range(3):
            optimizer.step()
            optimizer.zero_grad(set_to_none=False)
            optimizer.zero_grad(set_to_none=True)
        need(not optimizer.state, "parameters without a gradient must not initialize Adam state")
        need([(p.to_bytes().hex(), p._version) for p in parameters] == before,
             "no-gradient operations must preserve parameter values and versions")
        observation.update(state_entries=0, parameter_unchanged=True, steps=3)
        optimizer.close()
        for parameter in parameters:
            parameter.release()
        return

    ancestors = []
    if kind == "zero_value_nonleaf":
        base = session.tensor([1.0, 2.0], requires_grad=True)
        factor = session.tensor([2.0, 2.0])
        gradient = base * factor
        ancestors.extend((base, factor))
        need(not gradient.is_leaf and gradient.requires_grad, "native nonleaf gradient fixture")
    else:
        gradient = session.tensor([2.0, 4.0], requires_grad=kind == "zero_value_tracked_leaf")
    storage = gradient.metadata().storage_id
    weak = session.native.command(42, gradient._handle)
    need(weak.value != 0 and not weak.payload, "native weak Storage reference")
    observation["storage_id"] = storage
    observation["weak_handle"] = weak.value
    observation["initial_storage"] = storage_words(session, storage)
    for parameter in parameters:
        parameter.grad = gradient
    retained = "hidden" not in kind
    if not retained:
        gradient.release()
        gradient = None
    need(weak_alive(ht, session, weak.value), "parameter binding must retain gradient storage")

    if kind.startswith("step_"):
        for _ in range(3):
            need(optimizer.step() is None, "ordinary native optimizer return")
        observed = [p.tolist() for p in parameters]
        expected = [expected_parameter(values, 3, case["optimizer"]) for values in initials]
        need(observed == expected, "three native steps must match independent exact dyadic updates")
        # Frozen upstream Adam uses one in-place addcdiv_; AdamW with nonzero
        # decay first performs an additional in-place mul_ on the parameter.
        increments = 6 if case["optimizer"] == "AdamW" else 3
        need([p._version for p in parameters] == [version + increments for _, version in before],
             "native versions must count the upstream parameter mutations")
        states = []
        for parameter in parameters:
            values = optimizer.state[parameter]
            state = {name: value.tolist() for name, value in values.items()}
            need(state["step"] == 3.0 and state["exp_avg"] == [2.0, 4.0]
                 and state["exp_avg_sq"] == [4.0, 16.0], "native moment and step values")
            if "amsgrad" in kind:
                need(state["max_exp_avg_sq"] == [4.0, 16.0], "native AMSGrad maxima")
            states.append(state)
        observation.update(parameter_values=observed, state_values=states, steps=3)
    elif kind.startswith("zero_"):
        none = kind.startswith("zero_none")
        for _ in range(3):
            optimizer.zero_grad(set_to_none=none)
        need([(p.to_bytes().hex(), p._version) for p in parameters] == before,
             "gradient zeroing must not change model parameter values or versions")
        need(not optimizer.state, "zero_grad must not initialize moment state")
        if none:
            need(all(p.grad is None for p in parameters), "set_to_none removes all gradient bindings")
        elif retained:
            need(not gradient._released and gradient.tolist() == [0.0, 0.0],
                 "native zeroing must preserve the caller's gradient wrapper")
            need(not gradient.requires_grad and gradient.is_leaf,
                 "native zero_grad must detach tracked gradients in place")
            need(all(p.grad is gradient for p in parameters), "shared native gradient identity is retained")
        else:
            for parameter in parameters:
                value = parameter.grad
                need(value.tolist() == [0.0, 0.0], "hidden native gradient is zeroed")
                value.release()
                del value
        observation.update(zero_grad_calls=3, set_to_none=none, state_entries=0,
                           parameter_unchanged=True)
    elif kind == "initialization_failure":
        optimizer.param_groups[0]["capturable"] = True
        try:
            optimizer.step()
        except NotImplementedError:
            pass
        else:
            raise AssertionError("unsupported native mode must refuse initialization")
        need([(p.to_bytes().hex(), p._version) for p in parameters] == before,
             "failed initialization must preserve parameters")
        need(not optimizer._live_handles and not optimizer.state[parameters[0]],
             "failed initialization must not retain a native optimizer or moment tensors")
        observation.update(initialization_refused=True, parameter_unchanged=True)
    elif kind == "native_state_failure":
        optimizer.step()
        parameter = parameters[0]
        values = optimizer.state[parameter]
        original_moment = values["exp_avg"]
        invalid_moment = session.tensor([1.0, 2.0, 3.0])
        values["exp_avg"] = invalid_moment
        before_error = parameter.to_bytes().hex(), parameter._version
        before_state = {name: value.to_bytes().hex() for name, value in values.items()}
        try:
            try:
                optimizer.step()
            except ht.NativeError as error:
                observation["native_error_status"] = error.status
            else:
                raise AssertionError("native state binding must reject an incompatible moment shape")
            need((parameter.to_bytes().hex(), parameter._version) == before_error,
                 "native binding failure must preserve parameter values and version")
            need({name: value.to_bytes().hex() for name, value in values.items()} == before_state,
                 "native binding failure must preserve all provided state values")
            need(not optimizer._live_handles, "failed native optimizer handle must be dropped")
            observation["state_and_parameter_unchanged"] = True
        finally:
            values["exp_avg"] = original_moment
            invalid_moment.release()
    else:
        raise AssertionError("unknown case")

    if retained:
        need(not gradient._released, "Adam released a caller-owned gradient Tensor")
        expected_gradient = [0.0, 0.0] if kind.startswith("zero_value") else [2.0, 4.0]
        need(gradient.tolist() == expected_gradient, "caller gradient remains usable with its original identity")
        observation["external_gradient_preserved"] = True
        observation["gradient_values"] = gradient.tolist()
    for parameter in parameters:
        parameter.grad = None
    if retained:
        need(weak_alive(ht, session, weak.value), "independent caller reference retains gradient Storage")
        gradient.release()
    observation["final_storage"] = storage_words(session, storage)
    observation["storage_expired"] = not weak_alive(ht, session, weak.value)
    need(observation["storage_expired"], "temporary native gradient query reference leaked")
    need(observation["final_storage"][5] == 0 and observation["final_storage"][7] == 1,
         "gradient Storage must have zero strong obligations and a released payload")
    dropped = session.native.command(44, weak.value)
    need(dropped.value == 1 and not dropped.payload, "drop final weak Storage reference")
    release_state(optimizer)
    for tensor in reversed(ancestors):
        tensor.release()
    for parameter in parameters:
        parameter.release()


def check_trace(directory, native):
    terminal = json.loads((directory / "transport.json").read_text())
    need(terminal["clean_eof"] and terminal["process_stopped"] and terminal["exit_code"] == 0
         and not terminal["cleanup_errors"], "native process must terminate with clean EOF")
    need(terminal["binary_before"] == terminal["binary_after"] == native,
         "exact native executable must remain unchanged")
    events = [json.loads(line) for line in (directory / "frames.jsonl").read_text().splitlines()]
    need(len(events) == terminal["completed_frames"], "complete frame index")
    for name, magic, key in (("requests.frames.bin", b"HTOWNR01", "request"),
                              ("responses.frames.bin", b"HTOWNS01", "response")):
        raw, offset = (directory / name).read_bytes(), 0
        for number, event in enumerate(events, 1):
            need(raw[offset:offset + 8] == magic, "complete transport magic")
            size, = struct.unpack_from("<Q", raw, offset + 8)
            end = offset + 16 + size
            need(end <= len(raw) and event["frame"] == number
                 and pin(raw[offset:end]) == event[key], "whole native frame identity")
            offset = end
        need(offset == len(raw), "no unindexed transport tail")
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
    need(len(paths) == 14, "complete fourteen-file native protocol client required")
    sources = {p.name: pin(p.read_bytes()) for p in paths}
    native = pin(args.binary.read_bytes())
    need(native["sha256"] == args.expected_sha256, "exact native executable identity required")
    sys.path.insert(0, str(client))
    import heptatorch as ht
    need(Path(ht.__file__).resolve() == client / "heptatorch/__init__.py", "selected client import")
    args.output.mkdir(parents=True, exist_ok=False)
    cases, results = plan(), []
    write_json(args.output / "plan.json", cases)
    for case in cases:
        row = {"case": case, "status": "FAIL", "observation": {}}
        trace = args.output / case["name"]
        try:
            with ht.TensorSession(args.binary, expected_sha256=args.expected_sha256,
                                  trace_directory=trace, timeout=120) as session:
                try:
                    run_case(ht, session, case, row["observation"])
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
        results.append(row)
        write_json(args.output / (case["name"] + ".json"), row)
        print(json.dumps({"case": case["name"], "status": row["status"],
                          "error": row.get("error", row.get("process_or_trace_error"))}), flush=True)
    unchanged = sources == {p.name: pin(p.read_bytes()) for p in paths} and native == pin(args.binary.read_bytes())
    passed = sum(row["status"] == "PASS" for row in results)
    report = {
        "schema": "heptatorch.adam-gradient-lifecycle.native.r53.v1",
        "label": args.label, "status": "PASS" if unchanged and passed == len(cases) else "FAIL",
        "passed": passed, "total": len(cases), "cases": results,
        "native": native, "sources": sources, "runner": pin(Path(__file__).read_bytes()),
        "all_inputs_unchanged": unchanged, "frames": sum(row.get("frames", 0) for row in results),
        "numerical_oracle": "independent exact rational closed-form Adam/AdamW updates",
        "storage_lifetime_oracle": "native weak lock and complete eight-word Storage metadata",
        "tensor_arithmetic": "HIA native commands", "full_optimizer_contract_qualified": False,
        "full_pytorch_rewrite_complete": False,
    }
    write_json(args.output / "report.json", report)
    print(json.dumps({"status": report["status"], "passed": passed, "total": len(cases),
                      "frames": report["frames"]}, sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
