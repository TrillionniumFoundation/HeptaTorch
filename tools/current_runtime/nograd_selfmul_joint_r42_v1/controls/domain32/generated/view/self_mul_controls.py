#!/usr/bin/env python3
"""Independent binary64, saved-version and lifetime controls for rank-N self-multiply.

This driver leaves the original 16-case run.py unchanged. The numerical oracle
uses exact rational products and sums followed by independent binary64 rounding.
Operation order and retained-gradient identity follow the fixed upstream source
files in SELF_MUL_SCOPE.json. Torch is not executed.
"""
import argparse
from fractions import Fraction
import importlib
import json
import math
from pathlib import Path
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
HELPER_PATH = HERE / "run.py"
HELPER_RAW = HELPER_PATH.read_bytes()
BASE = types.ModuleType("heptatorch_r41_unchanged_helper")
BASE.__file__ = str(HELPER_PATH)
exec(compile(HELPER_RAW, str(HELPER_PATH), "exec"), BASE.__dict__)
KINDS = ("normal_backward", "released_input", "version_after_success",
         "bound_257", "distinct_operands", "invalid_seed_dtype",
         "strided_seed_refused", "nonfinite_contribution")
need, pack, save, pin = BASE.require, BASE.pack, BASE.save, BASE.pin
snapshot, check_gradient = BASE.snapshot, BASE.check_gradient


def negative(value):
    return math.copysign(1.0, value) < 0.0


def product(left, right):
    """Exact finite multiplication followed by one binary64 rounding."""
    exact = Fraction.from_float(left) * Fraction.from_float(right)
    if not exact:
        return -0.0 if negative(left) != negative(right) else 0.0
    return float(exact)


def addition(left, right):
    """Exact addition followed by binary64 rounding and IEEE zero sign."""
    exact = Fraction.from_float(left) + Fraction.from_float(right)
    if not exact:
        return -0.0 if left == right == 0.0 and negative(left) and negative(right) else 0.0
    return float(exact)


def cumulative(previous, contribution):
    if previous is None:
        return contribution[:]
    need(len(previous) == len(contribution), "complete accumulation geometry")
    return [addition(old, new) for old, new in zip(previous, contribution)]


def plan():
    return [{"id": "self-mul-rank" + str(rank) + "-" + kind, "rank": rank, "kind": kind}
            for rank in (5, 64) for kind in KINDS]


def refusal(api, operation, status, label):
    try:
        operation()
    except api.NativeError as error:
        need(error.status == status, label + ": exact native refusal status")
        return {"status": error.status, "type": type(error).__name__, "message": str(error)}
    raise AssertionError(label + ": operation unexpectedly succeeded")


def saved_version_refusal(api, session, operation):
    """Verify the preserved native error under the original public translation."""
    need(session._requires_partial_backward is False, "this control uses native backward opcode 57")
    try:
        operation()
    except RuntimeError as error:
        need(type(error) is RuntimeError, "unchanged public backward translates status 6 to RuntimeError")
        native_error = error.__context__
        need(isinstance(native_error, api.NativeError) and native_error.status == 6,
             "the preserved actual NativeError has exact Saved Version status 6")
        need(error.__cause__ is None and error.__suppress_context__,
             "original backward translates the native exception with from None")
        return {"public_type": type(error).__name__, "public_message": str(error),
                "native_type": type(native_error).__name__, "native_status": native_error.status,
                "native_opcode": 57, "native_evidence": "preserved original __context__",
                "basis": "unchanged original Tensor.backward method; see SELF_MUL_CONTROLLER_CORRECTION.json"}
    raise AssertionError("saved Version mismatch unexpectedly succeeded")


def unchanged(objects, records, label):
    need([snapshot(tensor) for tensor in objects] == records, label)


def observe_case(api, session, case):
    rank, kind = case["rank"], case["kind"]
    prefix, events = (1,) * (rank - 2), []
    shape = prefix + (2, 3)
    values = [1.0 + 2.0 ** -40, -2.0, 0.5, -0.0, 2.0 ** -500, -1.0]
    if kind == "bound_257":
        base = session.from_bytes(pack([2.0]), (1,) * rank, dtype=api.float64, requires_grad=True)
        view = base.as_strided((1,) * (rank - 1) + (257,), (0,) * rank, 0)
        view.retain_grad()
        objects = [base, view]
        before = [snapshot(tensor) for tensor in objects]
        events.append({"refusal": refusal(api, lambda: view * view, 7, "257-element self-multiply")})
        need(base.grad is None and view.grad is None, "boundary refusal publishes no gradients")
        unchanged(objects, before, "boundary refusal preserves forward objects")
        need(session.audit(), "audit after element-bound refusal")
        return {"events": events, "negative_admission": True}
    base = session.from_bytes(pack(values), shape, dtype=api.float64, requires_grad=True)
    view = base.as_strided(shape, BASE.strides(shape), 0)
    view.retain_grad()
    need(base.metadata().storage_id == view.metadata().storage_id, "input view shares leaf Storage")
    need(base.metadata().version_id == view.metadata().version_id, "input view shares leaf Version")
    need(view.to_bytes() == pack(values), "input view logical binary64 values")
    if kind == "distinct_operands":
        other = base.as_strided(shape, BASE.strides(shape), 0)
        objects = [base, view, other]
        before = [snapshot(tensor) for tensor in objects]
        events.append({"refusal": refusal(api, lambda: view * other, 7, "distinct input nodes")})
        need(all(tensor.grad is None for tensor in objects), "distinct-operand refusal publishes no gradients")
        unchanged(objects, before, "distinct-operand refusal preserves forward objects")
        need(session.audit(), "audit after distinct-operand refusal")
        return {"events": events, "negative_admission": True}

    if kind == "normal_backward":
        protocol_objects = [base, view]
        protocol_before = [snapshot(tensor) for tensor in protocol_objects]
        for reserved_index in range(4):
            reserved = [0, 0, 0, 0]
            reserved[reserved_index] = 1
            events.append({"reserved_field_refusal": refusal(
                api, lambda reserved=reserved: session.native.command(
                    2, 3, view._handle, view._handle, *reserved),
                7, "nonzero binary reserved field " + str(reserved_index))})
            unchanged(protocol_objects, protocol_before, "reserved-field refusal has no tensor effects")
            need(session.audit(), "audit after malformed dedicated protocol input")
        events.append({"unknown_handle_refusal": refusal(
            api, lambda: session.native.command(2, 3, 0, 0), 1, "invalid self-multiply handle")})
        unchanged(protocol_objects, protocol_before, "unknown-handle refusal has no tensor effects")
        need(session.audit(), "audit after unknown self-multiply handle")
        with api.no_grad():
            untracked = view * view
        need(untracked.shape == shape and untracked.dtype is api.float64, "complete no-grad geometry")
        need(untracked.to_bytes() == pack([product(value, value) for value in values]), "independent no-grad squares")
        need(not untracked.requires_grad and untracked.is_leaf and untracked.grad is None, "native no-grad result")
        need(untracked.metadata().storage_id != view.metadata().storage_id, "independent no-grad Storage")
        need(untracked.metadata().version_id != view.metadata().version_id, "independent no-grad Version")
        events.append({"disabled_gradmode_positive": snapshot(untracked)})
        untracked.release()
        unchanged(protocol_objects, protocol_before, "GradMode refusal has no tensor effects")
        need(session.audit(), "audit after refused allocation path resets command floor")

    output = view * view
    output.retain_grad()
    meta = output.metadata()
    need(meta.dtype is api.float64 and meta.dtype.itemsize == 8, "forward remains binary64")
    need(meta.shape == shape and meta.numel == len(values), "complete rank-N forward shape")
    need(meta.requires_grad and not meta.is_leaf, "forward records a differentiable node")
    need(output.to_bytes() == pack([product(value, value) for value in values]),
         "independent correctly rounded forward square bytes")
    need(meta.storage_id != base.metadata().storage_id and meta.version_id != base.metadata().version_id,
         "forward owns independent Storage and Version")
    need(session.audit(), "audit after tracked self-multiply forward")
    events.append({"forward": snapshot(output)})
    if kind == "released_input":
        handle = view._handle
        view.release()
        events.append({"released_input": refusal(
            api, lambda: session.native.command(96, handle, 4), 1, "input public handle revocation")})
        need(session.audit(), "saved edges preserve a released public input")
    objects = [base, output] if kind == "released_input" else [base, view, output]
    forward_before = [snapshot(tensor) for tensor in objects]
    if kind in ("invalid_seed_dtype", "strided_seed_refused", "nonfinite_contribution"):
        if kind == "invalid_seed_dtype":
            bad_seed = session.from_bytes(struct.pack("<6f", *([1.0] * 6)), shape, dtype=api.float32)
            expected_status = 2
        elif kind == "strided_seed_refused":
            bad_base = session.from_bytes(pack([1.0] * 12), prefix + (2, 6), dtype=api.float64)
            bad_seed = bad_base.as_strided(shape, (12,) * (rank - 2) + (6, 2), 0)
            bad_base.release()
            expected_status = 2
        else:
            bad_seed = session.from_bytes(
                pack([float.fromhex("0x1.fffffffffffffp+1023")] * 6), shape, dtype=api.float64)
            expected_status = 7
        bad_before = snapshot(bad_seed)
        events.append({"initial_refusal": refusal(
            api, lambda: output.backward(bad_seed, retain_graph=True), expected_status, kind)})
        need(all(tensor.grad is None for tensor in objects), "refused backward publishes no gradients")
        unchanged(objects, forward_before, "refused backward preserves forward objects")
        need(snapshot(bad_seed) == bad_before, "refused backward preserves seed")
        need(session.audit(), "audit after refusal, before valid retry")

    leaf_values, view_values, output_values = None, None, None
    held, leaf_alias, retained_previous = [], None, {}
    scales = (1.0, 2.0, -0.5) if kind == "normal_backward" else (1.0,)
    seed_values, last_seed = BASE.precision_seed(len(values)), None
    for index, scale in enumerate(scales):
        incoming = [product(value, scale) for value in seed_values]
        seed = session.from_bytes(pack(incoming), shape, dtype=api.float64)
        seed_before = snapshot(seed)
        keep = kind == "version_after_success" or index + 1 < len(scales)
        output.backward(seed, retain_graph=keep)
        # Both MulBackward0 edges multiply separately. InputBuffer adds the
        # rounded contributions before the view receives its VJP.
        half = [product(gradient, value) for gradient, value in zip(incoming, values)]
        contribution = [addition(value, value) for value in half]
        leaf_values = cumulative(leaf_values, contribution)
        view_values = cumulative(view_values, contribution)
        output_values = cumulative(output_values, incoming)
        leaf = base.grad
        rows = {"leaf": check_gradient(leaf, shape, leaf_values, "leaf", api)}
        need(base.grad is leaf, "repeat leaf getter preserves public object identity")
        if leaf_alias is not None:
            need(leaf is leaf_alias, "leaf accumulation preserves its public object")
        leaf_alias = leaf
        retained = [("output", output, output_values)]
        if kind != "released_input":
            retained.append(("view", view, view_values))
        for old, record in held:
            need(snapshot(old) == record, "previously held retained aliases remain unchanged")
        for label, tensor, expected_values in retained:
            gradient = tensor.grad
            rows[label] = check_gradient(gradient, shape, expected_values, label, api)
            need(tensor.grad is gradient, "repeat retained getter preserves public object identity")
            if label in retained_previous:
                previous_gradient, previous_record = retained_previous[label]
                need(gradient is not previous_gradient, "retained accumulation creates a new public object")
                need(rows[label]["storage_id"] != previous_record["storage_id"]
                     and rows[label]["version_id"] != previous_record["version_id"],
                     "retained accumulation creates independent Storage and Version")
            retained_previous[label] = (gradient, rows[label])
            held.append((gradient, rows[label]))
        need(snapshot(seed) == seed_before, "successful backward preserves explicit seed")
        unchanged(objects, forward_before, "successful backward preserves forward objects")
        need(session.audit(), "audit after successful self-multiply backward")
        events.append({"step": index + 1, "retain_graph": keep, "seed_hex": pack(incoming).hex(),
                       "contribution_hex": pack(contribution).hex(), "gradients": rows})
        last_seed = seed
    need(last_seed is not None, "positive control executes a successful backward")
    gradients = [base.grad, output.grad]
    if kind != "released_input":
        gradients.append(view.grad)
    gradients_before = [snapshot(tensor) for tensor in gradients]
    if kind == "version_after_success":
        before_version = base._version
        with api.no_grad():
            base.fill_(9.0)
        need(base._version == before_version + 1 and view._version == base._version,
             "mutation increments the shared Version exactly once")
        forward_after_mutation = [snapshot(tensor) for tensor in objects]
        events.append({"saved_version_refusal": saved_version_refusal(
            api, session, lambda: output.backward(last_seed, retain_graph=True))})
        unchanged(objects, forward_after_mutation, "saved-Version refusal preserves mutated forward objects")
    else:
        events.append({"freed_graph_refusal": refusal(
            api, lambda: output.backward(last_seed), 5, "released saved graph")})
        unchanged(objects, forward_before, "freed-graph refusal preserves forward objects")
    unchanged(gradients, gradients_before, "terminal refusal preserves published gradients")
    for old, record in held:
        need(snapshot(old) == record, "terminal refusal preserves every held retained alias")
    need(session.audit(), "audit after terminal saved-graph refusal")
    return {"events": events, "negative_admission": False}


def error_record(error, include_trace=False):
    record = {"type": type(error).__name__, "message": str(error),
              "native_status": getattr(error, "status", None)}
    if include_trace:
        record["traceback"] = traceback.format_exc()
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True, help="Directory containing heptatorch/")
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-image-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--case", action="append", help="Explicit diagnostic subset; default is all 16")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "run with unoptimized python3 -I -S -B")
    binary, client, out = args.binary.resolve(strict=True), args.client.resolve(strict=True), args.output.absolute()
    binary_pin = pin(binary.read_bytes())
    need(binary_pin["sha256"] == args.expected_image_sha256, "explicit exact native image")
    client_pins = {path.name: pin(path.read_bytes()) for path in sorted((client / "heptatorch").glob("*.py"))}
    need(len(client_pins) == 13, "exact complete 13-module current client")
    helper_pin = pin(HELPER_RAW)
    out.mkdir(parents=True, exist_ok=False)
    cases = plan()
    if args.case:
        requested = set(args.case)
        need(requested <= {case["id"] for case in cases}, "known diagnostic case names")
        cases = [case for case in cases if case["id"] in requested]
    save(out / "plan.json", cases)
    sys.path.insert(0, str(client))
    api = importlib.import_module("heptatorch")
    NativeSession, NativeError = api.NativeSession, api.NativeError
    results, attempted_sessions = [], 0
    for case in cases:
        directory = out / "cases" / case["id"]
        row = {"case": case, "status": "FAIL", "lifetime": {"status": "FAIL"}}
        session, original_wrap = None, None
        owned, cleanup_errors, revoked = [], [], set()
        try:
            attempted_sessions += 1
            session = api.TensorSession(binary, expected_sha256=args.expected_image_sha256,
                                        trace_directory=directory / "native", timeout=15)
            original_wrap = session._wrap

            def wrap(response, *, rankn=False):
                previous = session._tensors.get(response.value)
                result = original_wrap(response, rankn=rankn)
                if previous is None:
                    owned.append(result)
                return result

            session._wrap = wrap
            row["observation"] = observe_case(api, session, case)
            row["status"] = "PASS"
        except BaseException as error:
            row["error"] = error_record(error, True)
        finally:
            def cleanup_step(label, operation):
                try:
                    operation()
                except BaseException as error:
                    cleanup_errors.append({"step": label, **error_record(error)})

            if session is not None:
                cleanup_step("audit_before_release",
                             lambda: need(session.audit(), "audit before explicit cleanup"))
                for tensor in reversed(owned):
                    if not tensor._released:
                        cleanup_step("release_" + str(tensor._handle), tensor.release)
                cleanup_step("audit_after_release",
                             lambda: need(session.audit(), "audit after explicit cleanup"))
                for handle in sorted({tensor._handle for tensor in owned}):
                    def verify_revocation(handle=handle):
                        refusal(api, lambda: session.native.command(96, handle, 4), 1, "owned handle revocation")
                        revoked.add(handle)
                    cleanup_step("revoke_" + str(handle), verify_revocation)
                if original_wrap is not None:
                    session._wrap = original_wrap
                cleanup_step("close", session.close)
            else:
                cleanup_errors.append({"step": "session_creation", "type": "MissingSession",
                                       "message": "No usable native session"})
            row["lifetime"] = {"status": "PASS" if not cleanup_errors else "FAIL",
                               "owned_wrappers": len(owned),
                               "all_public_handles_revoked": revoked == {tensor._handle for tensor in owned},
                               "errors": cleanup_errors}
            if cleanup_errors:
                row["status"] = "FAIL"
        try:
            row["transport"] = json.loads((directory / "native/transport.json").read_text())
            need(row["transport"]["clean_eof"] and row["transport"]["exit_code"] == 0,
                 "normal native process completion")
        except BaseException as error:
            row["transport_error"] = error_record(error)
            row["status"] = "FAIL"
        try:
            attempted_sessions += 1
            row["replayed_frames"] = BASE.replay(binary, args.expected_image_sha256, directory / "replay",
                                                 directory / "native", NativeSession, NativeError)
            row["wire_replay"] = True
        except BaseException as error:
            row["wire_replay"], row["status"] = False, "FAIL"
            row["replay_error"] = error_record(error)
        save(directory / "result.json", row)
        results.append(row)
        print(json.dumps({"case": case["id"], "status": row["status"],
                          "lifetime": row["lifetime"]["status"], "wire_replay": row["wire_replay"]}), flush=True)
    need(pin(binary.read_bytes()) == binary_pin, "native image remains unchanged")
    need({path.name: pin(path.read_bytes()) for path in sorted((client / "heptatorch").glob("*.py"))}
         == client_pins, "complete client remains unchanged")
    need(pin(HELPER_PATH.read_bytes()) == helper_pin, "original 16-case helper remains byte-identical")
    passed = sum(row["status"] == "PASS" for row in results)
    report = {
        "schema": "heptatorch.rankn-f64-self-mul-controls.r41.v1",
        "status": "PASS" if passed == len(results) else "FAILURES_PRESERVED",
        "cases": len(results), "passed": passed, "failed": len(results) - passed,
        "complete_population": len(results) == 16, "native_sessions_attempted": attempted_sessions,
        "image": binary_pin, "client": client_pins, "runner": pin(Path(__file__).read_bytes()),
        "unchanged_regression_helper": helper_pin,
        "oracle": "Fixed upstream two MulBackward contributions: independent exact rational product rounding, then exact rational addition rounding with signed zero",
        "scope_document": "SELF_MUL_SCOPE.json", "current_torch_execution": False,
        "strong_wrappers_held_until_explicit_release": True, "cleanup_attempts_continue_after_each_failure": True,
        "deterministic_replay_is_not_an_independent_numerical_oracle": True,
        "full_pytorch_rewrite_complete": False,
        "results": [{"id": row["case"]["id"], "status": row["status"], "lifetime": row["lifetime"],
                     "wire_replay": row["wire_replay"], "error": row.get("error")} for row in results]}
    save(out / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "cases", "passed", "failed")}), flush=True)
    if passed != len(results):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
