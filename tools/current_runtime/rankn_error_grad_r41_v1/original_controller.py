#!/usr/bin/env python3
"""Six F64 tracked-view seed cases compared against frozen actual Torch observations."""
import argparse
import importlib
import json
import math
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
HELPER_PATH = HERE / "run.py"
HELPER_RAW = HELPER_PATH.read_bytes()
BASE = types.ModuleType("heptatorch_r41_seed_original_helper")
BASE.__file__ = str(HELPER_PATH)
exec(compile(HELPER_RAW, str(HELPER_PATH), "exec"), BASE.__dict__)
need, pack, save, pin = BASE.require, BASE.pack, BASE.save, BASE.pin
snapshot, check_gradient = BASE.snapshot, BASE.check_gradient
REFERENCE_PATH = HERE / "torch-reference.json"
REFERENCE_RAW = REFERENCE_PATH.read_bytes()
REFERENCE_ROWS = json.loads(REFERENCE_RAW)
need(len(REFERENCE_ROWS) == 6 and all(row["status"] == "PASS" for row in REFERENCE_ROWS),
     "all six fixed actual Torch observations passed")
REFERENCE = {row["id"]: row["observation"] for row in REFERENCE_ROWS}


def plan():
    cases = json.loads((HERE / "frozen-plan.json").read_text())
    need(len(cases) == 6 and {case["id"] for case in cases} == set(REFERENCE),
         "exact six frozen Torch cases")
    return cases


def refusal(api, operation, status, label):
    try:
        operation()
    except api.NativeError as error:
        need(error.status == status, label + ": exact native refusal status")
        return {"status": error.status, "type": type(error).__name__, "message": str(error)}
    raise AssertionError(label + ": operation unexpectedly succeeded")


def observe_case(api, session, case):
    rank = case["rank"]
    shape = (1,) * (rank - 2) + (2, 3)
    base_shape = (1,) * (rank - 2) + (1, 3)
    steps = (3,) * (rank - 2) + (0, 1)
    base = session.from_bytes(pack([1., 2., 3.]), base_shape, dtype=api.float64,
                              requires_grad=True)
    view = base.as_strided(shape, steps, 0)
    view.retain_grad()
    seed_shape = (1,) * (rank - 2) + (2, 6)
    seed_steps = (12,) * (rank - 2) + (6, 2)
    seed_values = [-11.] * 12
    for i, value in zip((1, 3, 5, 7, 9, 11), case["values"]):
        seed_values[i] = value
    seed_base = session.from_bytes(pack(seed_values), seed_shape, dtype=api.float64,
                                   requires_grad=True)
    seed = seed_base.as_strided(shape, seed_steps, 1)
    seed.retain_grad()
    ones = session.from_bytes(pack([1.] * 6), shape, dtype=api.float64)
    initial_seed_grad = None
    initial_parent_grad = None
    if case["existing_grad"]:
        seed.backward(ones, retain_graph=True)
        initial_seed_grad, initial_parent_grad = seed.grad, seed_base.grad
        need(initial_seed_grad is not None and initial_parent_grad is not None,
             "seed graph own initial gradients")
    def seed_state():
        meta = seed.metadata()
        grad = seed.grad
        return {"hex": seed.to_bytes().hex(), "version": meta.version,
                "requires_grad": meta.requires_grad, "is_leaf": meta.is_leaf,
                "grad_hex": None if grad is None else grad.to_bytes().hex()}
    seed_before = seed_state()
    parent_before = None if initial_parent_grad is None else initial_parent_grad.to_bytes().hex()
    if case["release_parent"]:
        old_handle = seed_base._handle
        seed_base.release()
        refusal(api, lambda: session.native.command(96, old_handle, 4), 1,
                "seed parent public handle revoked")
    exact_seed_before = snapshot(seed)
    own_grad_before = None if initial_seed_grad is None else snapshot(initial_seed_grad)
    own_parent_before = None if initial_parent_grad is None else snapshot(initial_parent_grad)
    forward_before = [snapshot(base), snapshot(view)]
    events = []
    previous_leaf = None
    previous_retained = None
    old_retained = []
    expected = REFERENCE[case["id"]]
    need(seed_before == expected["seed"], "fixed Torch tracked view seed state")
    for step in (1, 2):
        view.backward(seed, retain_graph=step == 1)
        leaf, retained = base.grad, view.grad
        need(leaf is not None and retained is not None, "both target gradients exist")
        lm, rm = leaf.metadata(), retained.metadata()
        need(lm.dtype is api.float64 and rm.dtype is api.float64
             and not lm.requires_grad and not rm.requires_grad and lm.is_leaf and rm.is_leaf,
             "detached binary64 target gradients")
        need(previous_leaf is None or leaf is previous_leaf, "leaf gradient identity")
        need(previous_retained is None or retained is not previous_retained,
             "retained gradient replacement")
        for old, old_snapshot in old_retained:
            need(snapshot(old) == old_snapshot, "held old target retained gradient unchanged")
        event = {"step": step, "leaf_hex": leaf.to_bytes().hex(),
                 "retained_hex": retained.to_bytes().hex(), "leaf_shape": list(lm.shape),
                 "retained_shape": list(rm.shape), "gradients_detached": True,
                 "leaf_identity_stable": True, "retained_fresh_object": True}
        need(event == expected["events"][step - 1], "exact fixed actual Torch target event")
        events.append(event)
        previous_leaf, previous_retained = leaf, retained
        old_retained.append((retained, snapshot(retained)))
        need(session.audit(), "audit after each external view-seed backward")
    need(seed_state() == seed_before and snapshot(seed) == exact_seed_before,
         "complete external seed state unchanged")
    need(seed.grad is initial_seed_grad, "external seed retained gradient identity unchanged")
    if initial_seed_grad is not None:
        need(snapshot(initial_seed_grad) == own_grad_before, "seed own retained object unchanged")
    if initial_parent_grad is not None:
        need(snapshot(initial_parent_grad) == own_parent_before, "seed parent gradient unchanged")
    if not case["release_parent"]:
        need(seed_base.grad is initial_parent_grad, "seed parent gradient identity unchanged")
    need([snapshot(base), snapshot(view)] == forward_before, "target forward objects unchanged")
    observation = {"seed": seed_before, "events": events, "seed_unchanged": True,
                   "seed_gradient_identity_preserved": True, "parent_grad_hex": parent_before,
                   "parent_gradient_unchanged": True, "parent_released": case["release_parent"],
                   "base_hex": base.to_bytes().hex(), "view_hex": view.to_bytes().hex(),
                   "forward_version": base._version}
    seed.backward(ones, retain_graph=False)
    current_seed_grad = seed.grad
    current_parent_grad = initial_parent_grad if case["release_parent"] else seed_base.grad
    need(current_seed_grad is not None and current_parent_grad is not None,
         "seed graph still usable after external gradient use")
    need(initial_seed_grad is None or current_seed_grad is not initial_seed_grad,
         "seed retained replacement on its own backward")
    need(initial_seed_grad is None or snapshot(initial_seed_grad) == own_grad_before,
         "old own retained gradient unchanged")
    need(initial_parent_grad is None or current_parent_grad is initial_parent_grad,
         "seed parent accumulation identity")
    observation["seed_graph_backward_after_external"] = {
        "seed_grad_hex": current_seed_grad.to_bytes().hex(),
        "parent_grad_hex": current_parent_grad.to_bytes().hex(),
        "seed_gradients_detached": not current_seed_grad.metadata().requires_grad
                                   and not current_parent_grad.metadata().requires_grad,
        "old_seed_retained_unchanged": True, "parent_identity_preserved": True}
    need(observation == expected, "complete semantic equality with frozen actual Torch observation")
    need(session.audit(), "audit after the seed graph own backward")
    return observation


def error_record(error, trace=False):
    value = {"type": type(error).__name__, "message": str(error),
             "native_status": getattr(error, "status", None)}
    if trace:
        value["traceback"] = traceback.format_exc()
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True, help="Directory containing heptatorch/")
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-image-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--case", action="append", help="Explicit diagnostic subset; default is all 6")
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
        "schema": "heptatorch.rankn-f64-tracked-view-seed6.native.r40.v1",
        "status": "PASS" if passed == len(results) else "FAILURES_PRESERVED",
        "cases": len(results), "passed": passed, "failed": len(results) - passed,
        "complete_population": len(results) == 6, "native_sessions_attempted": attempted_sessions,
        "image": binary_pin, "client": client_pins, "runner": pin(Path(__file__).read_bytes()),
        "unchanged_regression_helper": helper_pin,
        "oracle": "Complete frozen actual Torch observations for the same six cases",
        "reference": pin(REFERENCE_RAW),
        "scope": "External F64 rank 5/64 nonleaf tracked views, retained gradients, released parents and preserved seed graphs", "current_torch_execution": False,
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
