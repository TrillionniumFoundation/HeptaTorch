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
    return [{"id": "leaf-self-mul-rank" + str(rank) + "-" + kind, "rank": rank, "kind": kind}
            for rank in (5, 64) for kind in KINDS]


def refusal(api, operation, status, label):
    try:
        operation()
    except api.NativeError as error:
        need(error.status == status, label + ": exact native refusal status")
        return {"status": error.status, "type": type(error).__name__, "message": str(error)}
    raise AssertionError(label + ": operation unexpectedly succeeded")


def semantic_terminal_refusal(api, session, operation, status):
    """Observe the actual partial58 payload without changing operation behavior."""
    need(status in (5,6), "only the two qualified terminal errors use semantic observations")
    raw=(HERE / "ACTUAL_TORCH_REFERENCE.json").read_bytes()
    reference_pin=pin(raw)
    need(reference_pin=={"bytes":84858,"sha256":"9b92029984b7b12a64cec53bc34282f426f0f30703f58ef6c3cd415d8d0887d6"},
         "complete unchanged independent actual Torch16/40 reference")
    reference=json.loads(raw)
    need(len(reference)==16 and sum(len(row["steps"])for row in reference)==40
         and all(row["status"]=="PASS" and all(step["exception_type"]=="RuntimeError"for step in row["steps"])for row in reference),
         "all actual Torch terminal exception observations retained")
    need(session._requires_partial_backward is False, "no global protocol override")
    original=session.native.command
    calls=[]
    def observe(opcode,*fields):
        response=original(opcode,*fields)
        if opcode in (57,58):
            calls.append({"opcode":opcode,"fields":list(fields),"value":response.value,"payload_hex":response.payload.hex()})
        return response
    session.native.command=observe
    try:
        try:operation()
        except RuntimeError as error:
            need(type(error) is RuntimeError, "actual Torch terminal error is public RuntimeError")
            need(len(calls)==1 and calls[0]["opcode"]==58, "one bounded semantic backward with no retry")
            response=calls[0]
            need(response["value"]==status and bytes.fromhex(response["payload_hex"])==struct.pack("<4Q",status,0,0,3),
                 "complete qualified terminal semantic status and no propagated nodes or leaves")
            return {"public_type":type(error).__name__,"public_message":str(error),
                    "native_opcode":58,"semantic_status":status,"response":response,
                    "actual_torch_reference":reference_pin,
                    "native_context_type":None if error.__context__ is None else type(error.__context__).__name__,
                    "basis":"complete actual Torch16/40; no assertion of atomic retained-gradient binding"}
        raise AssertionError("terminal saved graph error unexpectedly succeeded")
    finally:session.native.command=original


def saved_version_refusal(api, session, operation):
    return semantic_terminal_refusal(api, session, operation, 6)


def unchanged(objects, records, label):
    need([snapshot(tensor) for tensor in objects] == records, label)


def observe_case(api, session, case):
    rank, kind = case["rank"], case["kind"]
    prefix, events = (1,) * (rank - 2), []
    shape = prefix + (2, 3)
    values = [1.0 + 2.0 ** -40, -2.0, 0.5, -0.0, 2.0 ** -500, -1.0]
    if kind == "bound_257":
        leaf = session.from_bytes(pack([2.0] * 257), (1,) * (rank - 1) + (257,),
                                  dtype=api.float64, requires_grad=True)
        before = snapshot(leaf)
        events.append({"refusal": refusal(api, lambda: leaf * leaf, 7, "257-element leaf square")})
        need(leaf.grad is None and snapshot(leaf) == before, "boundary refusal preserves leaf")
        need(session.audit(), "audit after leaf element-bound refusal")
        return {"events": events, "negative_admission": True}
    leaf = session.from_bytes(pack(values), shape, dtype=api.float64, requires_grad=True)
    need(leaf.metadata().is_leaf and leaf.metadata().requires_grad, "genuine tracked leaf input")
    if kind == "distinct_operands":
        other = session.from_bytes(pack(values), shape, dtype=api.float64, requires_grad=True)
        objects = [leaf, other]
        before = [snapshot(tensor) for tensor in objects]
        events.append({"refusal": refusal(api, lambda: leaf * other, 7, "distinct tracked leaves")})
        need(all(tensor.grad is None for tensor in objects), "distinct refusal publishes no gradients")
        unchanged(objects, before, "distinct refusal preserves both leaves")
        need(session.audit(), "audit after distinct leaf refusal")
        return {"events": events, "negative_admission": True}
    if kind == "normal_backward":
        protocol_before = snapshot(leaf)
        for reserved_index in range(4):
            reserved = [0, 0, 0, 0]
            reserved[reserved_index] = 1
            events.append({"reserved_field_refusal": refusal(
                api, lambda reserved=reserved: session.native.command(
                    2, 3, leaf._handle, leaf._handle, *reserved),
                7, "nonzero binary reserved field " + str(reserved_index))})
            need(snapshot(leaf) == protocol_before and leaf.grad is None, "reserved refusal preserves leaf")
            need(session.audit(), "audit after malformed binary request")
        events.append({"unknown_handle_refusal": refusal(
            api, lambda: session.native.command(2, 3, 0, 0), 1, "unknown leaf input")})
        with api.no_grad():
            untracked = leaf * leaf
        need(untracked.shape == shape and untracked.dtype is api.float64, "complete no-grad geometry")
        need(untracked.to_bytes() == pack([product(value, value) for value in values]), "independent no-grad squares")
        need(not untracked.requires_grad and untracked.is_leaf and untracked.grad is None, "native no-grad result")
        need(untracked.metadata().storage_id != leaf.metadata().storage_id, "independent no-grad Storage")
        need(untracked.metadata().version_id != leaf.metadata().version_id, "independent no-grad Version")
        events.append({"disabled_gradmode_positive": snapshot(untracked)})
        untracked.release()
        need(snapshot(leaf) == protocol_before and leaf.grad is None, "protocol refusals preserve leaf")
        need(session.audit(), "audit after refused allocation paths")
    output = leaf * leaf
    output.retain_grad()
    meta = output.metadata()
    need(meta.dtype is api.float64 and meta.dtype.itemsize == 8, "forward remains binary64")
    need(meta.shape == shape and meta.numel == len(values), "complete rank-N forward shape")
    need(meta.requires_grad and not meta.is_leaf, "forward owns a differentiable square node")
    need(output.to_bytes() == pack([product(value, value) for value in values]),
         "independent exact-product forward bytes")
    need(meta.storage_id != leaf.metadata().storage_id and meta.version_id != leaf.metadata().version_id,
         "forward owns independent Storage and Version")
    need(session.audit(), "audit after tracked leaf square")
    objects = [leaf, output]
    forward_before = [snapshot(tensor) for tensor in objects]
    events.append({"forward": snapshot(output)})
    if kind in ("invalid_seed_dtype", "strided_seed_refused", "nonfinite_contribution"):
        if kind == "invalid_seed_dtype":
            bad_seed = session.from_bytes(struct.pack("<6f", *([1.] * 6)), shape, dtype=api.float32)
            expected_status = 2
        elif kind == "strided_seed_refused":
            bad_base = session.from_bytes(pack([1.] * 12), prefix + (2, 6), dtype=api.float64)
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
        need(session.audit(), "audit after refusal and before valid retry")
    leaf_values, output_values, leaf_alias = None, None, None
    held, previous_output_grad = [], None
    scales = (1.0, 2.0, -0.5) if kind == "normal_backward" else (
        (1.0, 2.0) if kind == "released_input" else (1.0,))
    seed_values, last_seed = BASE.precision_seed(len(values)), None
    for index, scale in enumerate(scales):
        incoming = [product(value, scale) for value in seed_values]
        seed = session.from_bytes(pack(incoming), shape, dtype=api.float64)
        seed_before = snapshot(seed)
        keep = kind == "version_after_success" or index + 1 < len(scales)
        output.backward(seed, retain_graph=keep)
        half = [product(gradient, value) for gradient, value in zip(incoming, values)]
        contribution = [addition(value, value) for value in half]
        leaf_values = cumulative(leaf_values, contribution)
        output_values = cumulative(output_values, incoming)
        gradient = leaf_alias if leaf._released else leaf.grad
        rows = {"leaf": check_gradient(gradient, shape, leaf_values, "leaf", api)}
        if not leaf._released:
            need(leaf.grad is gradient, "repeated leaf getter preserves public identity")
        if leaf_alias is not None:
            need(gradient is leaf_alias, "leaf gradient accumulation preserves public identity")
        leaf_alias = gradient
        for old_gradient, record in held:
            need(snapshot(old_gradient) == record, "held retained output aliases remain unchanged")
        output_grad = output.grad
        rows["output"] = check_gradient(output_grad, shape, output_values, "output", api)
        need(output.grad is output_grad, "repeated retained getter preserves public identity")
        if previous_output_grad is not None:
            prior_gradient, prior_record = previous_output_grad
            need(output_grad is not prior_gradient, "retained accumulation creates a new public object")
            need(rows["output"]["storage_id"] != prior_record["storage_id"]
                 and rows["output"]["version_id"] != prior_record["version_id"],
                 "retained accumulation creates independent Storage and Version")
        previous_output_grad = (output_grad, rows["output"])
        held.append(previous_output_grad)
        need(snapshot(seed) == seed_before, "successful backward preserves explicit seed")
        unchanged(objects, forward_before, "successful backward preserves forward objects")
        need(session.audit(), "audit after successful leaf square backward")
        events.append({"step": index + 1, "retain_graph": keep, "seed_hex": pack(incoming).hex(),
                       "contribution_hex": pack(contribution).hex(), "gradients": rows})
        last_seed = seed
        if kind == "released_input" and index == 0:
            handle = leaf._handle
            leaf.release()
            events.append({"released_input": refusal(
                api, lambda: session.native.command(96, handle, 4), 1, "leaf public handle revocation")})
            objects = [output]
            forward_before = [snapshot(output)]
            need(session.audit(), "saved edges preserve leaf after public release")
    need(last_seed is not None, "positive control executes successful backward")
    gradients = [leaf_alias, output.grad]
    gradients_before = [snapshot(tensor) for tensor in gradients]
    if kind == "version_after_success":
        before_version = leaf._version
        with api.no_grad():
            leaf.fill_(9.0)
        need(leaf._version == before_version + 1, "leaf mutation increments Version exactly once")
        forward_after_mutation = [snapshot(tensor) for tensor in objects]
        events.append({"saved_version_refusal": saved_version_refusal(
            api, session, lambda: output.backward(last_seed, retain_graph=True))})
        unchanged(objects, forward_after_mutation, "Saved Version refusal preserves mutated forward objects")
    else:
        events.append({"freed_graph_refusal": semantic_terminal_refusal(
            api, session, lambda: output.backward(last_seed), 5)})
        unchanged(objects, forward_before, "freed graph refusal preserves forward objects")
    unchanged(gradients, gradients_before, "terminal refusal preserves every published gradient")
    for gradient, record in held:
        need(snapshot(gradient) == record, "terminal refusal preserves held retained aliases")
    current=output.grad
    need(current is not gradients[1], "terminal semantic error publishes a fresh retained-gradient object")
    incoming=list(struct.unpack("<"+str(len(values))+"d",last_seed.to_bytes()))
    current_row=check_gradient(current,shape,cumulative(output_values,incoming),"terminal retained output",api)
    need(current_row["storage_id"]!=gradients_before[1]["storage_id"]
         and current_row["version_id"]!=gradients_before[1]["version_id"],
         "terminal retained output owns new independent Storage and Version")
    events.append({"terminal_retained_gradient":current_row,
                   "oracle":"unchanged exact binary64 addition applied to old retained value and explicit seed; actual Torch16/40 establishes terminal capture ordering"})
    need(session.audit(), "audit after terminal saved graph refusal")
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
        "schema": "heptatorch.rankn-f64-leaf-self-mul-controls.r40.v1",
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
