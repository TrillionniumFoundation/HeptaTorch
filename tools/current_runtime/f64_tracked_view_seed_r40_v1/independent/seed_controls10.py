#!/usr/bin/env python3
"""Ten independently planned F64 seed controls with arbitrary active axes.

Derived from the frozen public six-case driver with an explicitly larger input
scope. Expected values are exact dyadic scatter and addition, computed before
candidate observations. The prior driver and full inverse edits are retained.
"""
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
KINDS = ("nonfinite_storage_gaps", "logical_nonfinite", "noncontiguous_three_axes",
         "noncontiguous_five_axes", "overlapping_seed")


def plan():
    return [{"id": "external-seed-rank" + str(rank) + "-" + kind,
             "rank": rank, "kind": kind}
            for rank in (5, 64) for kind in KINDS]


def refusal(api, operation, status, label):
    try:
        operation()
    except api.NativeError as error:
        need(error.status == status, label + ": exact native refusal status")
        return {"status": error.status, "type": type(error).__name__, "message": str(error)}
    raise AssertionError(label + ": operation unexpectedly succeeded")


def observe_case(api, session, case):
    rank, kind = case["rank"], case["kind"]
    seed_offset = 1
    if kind in ("noncontiguous_three_axes", "noncontiguous_five_axes"):
        axes = 3 if kind == "noncontiguous_three_axes" else 5
        prefix = (1,) * (rank - axes)
        base_shape = view_shape = prefix + (2,) * axes
        view_steps = BASE.strides(view_shape)
        seed_shape = prefix + (2,) * (axes - 1) + (4,)
        seed_steps = tuple(2 * value for value in BASE.strides(view_shape))
        incoming = [(-1.0 if i % 2 else 1.0) * (i + 1.0 + 2.0 ** -40)
                    for i in range(math.prod(view_shape))]
    elif kind == "overlapping_seed":
        prefix = (1,) * (rank - 2)
        base_shape = view_shape = prefix + (2, 3)
        view_steps = BASE.strides(view_shape)
        seed_shape = prefix + (1, 3)
        seed_steps = (3,) * (rank - 2) + (0, 1)
        seed_offset = 0
        incoming = [1.0 + 2.0 ** -40, -2.0, 0.25] * 2
    else:
        prefix = (1,) * (rank - 2)
        base_shape, view_shape = prefix + (1, 3), prefix + (2, 3)
        view_steps = (3,) * (rank - 2) + (0, 1)
        seed_shape = prefix + (2, 6)
        seed_steps = (12,) * (rank - 2) + (6, 2)
        incoming = [1.0 + 2.0 ** -40, 2.0, -3.0, 4.0, 2.0 ** -40, 0.25]
    count, logical = math.prod(base_shape), math.prod(view_shape)
    original = [float(i + 1) for i in range(count)]
    base = session.from_bytes(pack(original), base_shape, dtype=api.float64, requires_grad=True)
    view = base.as_strided(view_shape, view_steps, 0)
    view.retain_grad()
    ones = [1.0] * logical
    first = session.from_bytes(pack(ones), view_shape, dtype=api.float64)
    view.backward(first, retain_graph=True)
    locations = BASE.addresses(view_shape, view_steps, 0)
    initial_leaf = BASE.scatter(ones, locations, count)
    leaf, retained = base.grad, view.grad
    leaf_before = check_gradient(leaf, base_shape, initial_leaf, "initial leaf", api)
    retained_before = check_gradient(retained, view_shape, ones, "initial retained", api)
    forward = [snapshot(base), snapshot(view)]

    raw_seed = [float("nan")] * math.prod(seed_shape)
    if kind == "logical_nonfinite":
        incoming[2] = float("nan")
    for address, value in zip(BASE.addresses(view_shape, seed_steps, seed_offset), incoming):
        raw_seed[address] = value
    seed_base = session.from_bytes(pack(raw_seed), seed_shape, dtype=api.float64)
    seed = seed_base.as_strided(view_shape, seed_steps, seed_offset)
    root_handle = seed_base._handle
    seed_base.release()
    refusal(api, lambda: session.native.command(96, root_handle, 4), 1, "seed parent public handle")
    seed_before = snapshot(seed)
    need(seed.to_bytes() == pack(incoming), "seed logical values use actual noncontiguous strides")
    need(seed.metadata().strides != BASE.strides(view_shape), "explicit strided external seed")
    events = [{"initial_leaf": leaf_before, "initial_retained": retained_before,
               "seed_storage_hex": pack(raw_seed).hex(), "seed_logical_hex": pack(incoming).hex()}]
    if kind != "logical_nonfinite":
        view.backward(seed, retain_graph=False)
        contribution = BASE.scatter(incoming, locations, count)
        expected_leaf = BASE.add_exact(initial_leaf, contribution)
        expected_retained = BASE.add_exact(ones, incoming)
        current_leaf, current_retained = base.grad, view.grad
        need(current_leaf is leaf, "leaf public identity stays stable")
        need(current_retained is not retained, "retained accumulation creates a new public object")
        leaf_after = check_gradient(current_leaf, base_shape, expected_leaf, "strided leaf", api)
        retained_after = check_gradient(current_retained, view_shape, expected_retained, "strided retained", api)
        need(retained_after["storage_id"] != retained_before["storage_id"]
             and retained_after["version_id"] != retained_before["version_id"],
             "held retained Storage and Version remain independent")
        need(snapshot(retained) == retained_before, "held old retained alias remains unchanged")
        events.append({"leaf": leaf_after, "retained": retained_after})
    else:
        expected_status = 7
        events.append({"refusal": refusal(api, lambda: view.backward(seed, retain_graph=True),
                                         expected_status, "unsupported external seed")})
        need(base.grad is leaf and view.grad is retained, "refusal preserves public gradient identities")
        need(snapshot(leaf) == leaf_before and snapshot(retained) == retained_before,
             "refusal leaves previously accumulated gradients unchanged")
        need([snapshot(base), snapshot(view)] == forward and snapshot(seed) == seed_before,
             "refusal preserves every forward and seed object")
        need(session.audit(), "audit immediately after refusal")
        # A rejected seed must not consume the usable graph or poison later work.
        view.backward(first, retain_graph=False)
        need(base.grad is leaf, "leaf identity stable after a refused seed")
        check_gradient(base.grad, base_shape, BASE.add_exact(initial_leaf, initial_leaf),
                       "valid retry leaf", api)
        check_gradient(view.grad, view_shape, BASE.add_exact(ones, ones), "valid retry retained", api)
        need(view.grad is not retained and snapshot(retained) == retained_before,
             "valid retry preserves the old retained alias")
    need([snapshot(base), snapshot(view)] == forward, "seed backward preserves forward values and versions")
    need(snapshot(seed) == seed_before, "all seed bytes, metadata and versions remain unchanged")
    need(session.audit(), "complete live-object audit")
    return {"events": events, "seed_parent_released": True,
            "nan_storage_gaps_ignored": kind == "nonfinite_storage_gaps"}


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
    parser.add_argument("--case", action="append", help="Explicit diagnostic subset; default is all 10")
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
        "schema": "heptatorch.rankn-f64-arbitrary-axis-seed-controls.r40.v7",
        "status": "PASS" if passed == len(results) else "FAILURES_PRESERVED",
        "cases": len(results), "passed": passed, "failed": len(results) - passed,
        "complete_population": len(results) == 10, "native_sessions_attempted": attempted_sessions,
        "image": binary_pin, "client": client_pins, "runner": pin(Path(__file__).read_bytes()),
        "unchanged_regression_helper": helper_pin,
        "oracle": "Independent exact finite dyadic scatter and accumulation; NaN gaps and logical NaNs are distinct cases",
        "scope": "External F64 seeds at rank 5 and 64; two, three and five active axes; overlapping seed; NaN gaps and logical NaNs", "current_torch_execution": False,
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
