#!/usr/bin/env python3
"""Independent finite F64 rank-N view-gradient and lifetime regressions."""

import argparse
from fractions import Fraction
import hashlib
import importlib
import itertools
import json
import math
from pathlib import Path
import struct
import sys
import traceback


KINDS = ("dense_precision", "transpose_precision", "gapped_precision",
         "overlap_precision", "released_parent", "strided_seed",
         "reset_grad_none", "saved_version")


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def pack(values):
    return struct.pack("<" + str(len(values)) + "d", *values)


def strides(shape):
    result, step = [], 1
    for size in reversed(shape):
        result.append(step)
        step *= max(1, size)
    return tuple(reversed(result))


def addresses(shape, steps, offset):
    return [offset + sum(i * step for i, step in zip(index, steps))
            for index in itertools.product(*(range(n) for n in shape))]


def scatter(seed, locations, count):
    # Fixed upstream as_strided_backward copies nonoverlapping gradients.
    # A rational sum would erase negative zero even when no addition occurs.
    # See ORACLE_CORRECTION.json for the independent source and prior driver.
    if len(set(locations)) == len(locations):
        result = [0.0] * count
        for value, address in zip(seed, locations):
            result[address] = value
        return result
    # Exact rational addition is independent of the native scatter implementation.
    # These finite dyadic cases require each partial sum to be exactly binary64.
    result = [Fraction(0) for _ in range(count)]
    for value, address in zip(seed, locations):
        result[address] += Fraction.from_float(value)
        require(Fraction.from_float(float(result[address])) == result[address],
                "test design requires exact binary64 partial scatter sums")
    return [float(value) for value in result]


def add_exact(left, right):
    result = []
    for a, b in zip(left, right):
        exact = Fraction.from_float(a) + Fraction.from_float(b)
        value = a + b
        require(Fraction.from_float(value) == exact,
                "test design requires exact binary64 accumulation")
        result.append(value)
    return result


def plan():
    rows = []
    for rank in (5, 64):
        prefix = (1,) * (rank - 2)
        for kind in KINDS:
            shape, view, step, offset = prefix + (2, 3), prefix + (2, 3), None, 0
            if kind == "transpose_precision":
                view, step = prefix + (3, 2), (6,) * (rank - 2) + (1, 3)
            elif kind in ("gapped_precision", "released_parent"):
                shape, view = prefix + (2, 4), prefix + (2, 2)
                step = (8,) * (rank - 2) + ((2, 4) if kind == "released_parent" else (4, 2))
                offset = 1
            elif kind == "overlap_precision":
                shape = prefix + (1, 3)
                step = (3,) * (rank - 2) + (0, 1)
            rows.append({"id": "f64-rank" + str(rank) + "-" + kind,
                         "rank": rank, "kind": kind, "base_shape": list(shape),
                         "view_shape": list(view), "view_strides": list(step or strides(view)),
                         "offset": offset})
    return rows


def snapshot(tensor):
    meta = tensor.metadata()
    return {"handle": tensor._handle, "shape": list(meta.shape),
            "strides": list(meta.strides), "dtype": meta.dtype.name,
            "requires_grad": meta.requires_grad, "is_leaf": meta.is_leaf,
            "storage_id": meta.storage_id, "version_id": meta.version_id,
            "version": meta.version, "offset_bytes": meta.storage_offset_bytes,
            "storage_bytes": meta.storage_bytes, "raw_hex": tensor.to_bytes().hex()}


def check_gradient(tensor, shape, values, label, api):
    require(tensor is not None, label + ": gradient exists")
    meta = tensor.metadata()
    raw = tensor.to_bytes()
    require(meta.dtype is api.float64 and meta.dtype.itemsize == 8,
            label + ": gradient dtype remains binary64")
    require(meta.shape == tuple(shape) and meta.numel == len(values), label + ": complete shape")
    require(not meta.requires_grad and meta.is_leaf, label + ": detached public gradient")
    require(len(raw) == 8 * len(values) and raw == pack(values), label + ": exact binary64 bytes")
    return snapshot(tensor)


def precision_seed(count, overlap=False):
    epsilon, tiny, subnormal = 2.0 ** -40, 2.0 ** -500, float.fromhex("0x0.0000000000001p-1022")
    values = ([1.0 + epsilon, tiny, subnormal, epsilon, tiny, subnormal]
              if overlap else [1.0 + epsilon, -(2.0 + 2.0 * epsilon), tiny, -tiny, subnormal, -0.0])
    return values[:count]


def observe_case(api, session, case):
    rank, kind = case["rank"], case["kind"]
    base_shape, view_shape = tuple(case["base_shape"]), tuple(case["view_shape"])
    view_steps, offset = tuple(case["view_strides"]), case["offset"]
    count = math.prod(base_shape)
    original = [float(i + 1) for i in range(count)]
    base = session.from_bytes(pack(original), base_shape, dtype=api.float64, requires_grad=True)
    if kind == "released_parent":
        parent_steps = (8,) * (rank - 2) + (4, 2)
        parent = base.as_strided(view_shape, parent_steps, offset)
        view = parent.as_strided(view_shape, view_steps, offset)
        parent_handle = parent._handle
        parent.release()
        try:
            session.native.command(96, parent_handle, 4)
        except api.NativeError as error:
            require(error.status == 1, "released intermediate public handle is revoked")
        else:
            raise AssertionError("released intermediate public handle remained valid")
    else:
        view = base.as_strided(view_shape, view_steps, offset)
    require(base.metadata().storage_id == view.metadata().storage_id, "view shares original storage")
    require(base.metadata().version_id == view.metadata().version_id, "view shares original Version")
    view.retain_grad()
    locations = addresses(view_shape, view_steps, offset)
    require(view.to_bytes() == pack([original[i] for i in locations]), "forward view geometry")
    seed_values = precision_seed(math.prod(view_shape), kind == "overlap_precision")
    events = []

    if kind == "saved_version":
        # A pure as_strided VJP does not use saved tensor values. Multiplication
        # supplies a real value-dependent saved edge before mutation.
        output = view * view
        require(output.to_bytes() == pack([original[i] * original[i] for i in locations]),
                "value-dependent forward executes before saved-version test")
        seed = session.from_bytes(pack(seed_values), view_shape, dtype=api.float64)
        before_version = base._version
        with api.no_grad():
            base.fill_(9.0)
        require(base._version == before_version + 1 and view._version == base._version,
                "mutation increments the shared Version exactly once")
        forward_after_mutation = (snapshot(base), snapshot(view))
        try:
            output.backward(seed)
        except RuntimeError as error:
            status = getattr(error, "status", None)
            require(status == 6 or (status is None and any(token in str(error).lower()
                    for token in ("version", "modified"))), "saved-version mismatch is the actual refusal")
            events.append({"saved_version_refusal": {"type": type(error).__name__,
                          "status": status, "message": str(error)}})
        else:
            raise AssertionError("value-dependent backward accepted a changed saved Version")
        require(base.grad is None and view.grad is None, "failed saved edge publishes no parent gradients")
        require((snapshot(base), snapshot(view)) == forward_after_mutation,
                "saved-version refusal preserves forward objects")
        require(session.audit(), "audit after saved-version refusal")
        return {"events": events, "saved_version": True}

    leaf_values = None
    retained_values = None
    leaf_alias = None
    old_retained = []
    reset_aliases = []
    for step_number, scale in enumerate((1.0, 2.0, -0.5), 1):
        incoming = [value * scale for value in seed_values]
        if kind == "strided_seed":
            seed_base_shape = (1,) * (rank - 2) + (2, 6)
            seed_base_values = [-11.0] * 12
            seed_steps = (12,) * (rank - 2) + (6, 2)
            for address, value in zip(addresses(view_shape, seed_steps, 1), incoming):
                seed_base_values[address] = value
            seed_base = session.from_bytes(pack(seed_base_values), seed_base_shape, dtype=api.float64)
            seed = seed_base.as_strided(view_shape, seed_steps, 1)
            seed_base.release()
        else:
            seed = session.from_bytes(pack(incoming), view_shape, dtype=api.float64)
        seed_before = snapshot(seed)
        if kind == "reset_grad_none" and step_number == 3:
            old_leaf, old_view = base.grad, view.grad
            reset_aliases = [(old_leaf, snapshot(old_leaf)), (old_view, snapshot(old_view))]
            base.grad = None
            view.grad = None
            require(base.grad is None and view.grad is None, "explicit gradient reset is visible")
            leaf_values, retained_values, leaf_alias = None, None, None
        view.backward(seed, retain_graph=step_number < 3)
        contribution = scatter(incoming, locations, count)
        leaf_values = contribution[:] if leaf_values is None else add_exact(leaf_values, contribution)
        retained_values = incoming[:] if retained_values is None else add_exact(retained_values, incoming)
        leaf, retained = base.grad, view.grad
        leaf_record = check_gradient(leaf, base_shape, leaf_values, "leaf", api)
        retained_record = check_gradient(retained, view_shape, retained_values, "retained", api)
        require(base.grad is leaf and view.grad is retained, "repeat grad getters preserve object identity")
        if leaf_alias is not None:
            require(leaf is leaf_alias, "leaf gradient accumulation preserves its public object")
        leaf_alias = leaf
        for old, old_record in old_retained + reset_aliases:
            require(snapshot(old) == old_record, "previously held gradient aliases remain unchanged")
        if old_retained:
            previous = old_retained[-1][0]
            require(retained is not previous, "retained nonleaf gradient uses a new public object")
            require(retained_record["storage_id"] != old_retained[-1][1]["storage_id"]
                    and retained_record["version_id"] != old_retained[-1][1]["version_id"],
                    "retained accumulation keeps earlier Storage and Version independent")
        old_retained.append((retained, retained_record))
        require(snapshot(seed) == seed_before, "backward does not consume or mutate its seed")
        require(base.to_bytes() == pack(original), "backward preserves forward values")
        require(session.audit(), "audit after completed backward")
        events.append({"step": step_number, "seed_hex": pack(incoming).hex(),
                       "leaf": leaf_record, "retained": retained_record})
    return {"events": events, "saved_version": False}


def replay(binary, expected, directory, native, NativeSession, NativeError):
    request = (native / "requests.frames.bin").read_bytes()
    response = (native / "responses.frames.bin").read_bytes()
    session = NativeSession(binary, expected_sha256=expected, trace_directory=directory, timeout=15)
    offset, frames = 0, 0
    try:
        while offset < len(request):
            require(request[offset:offset + 8] == b"HTOWNR01", "complete recorded request framing")
            size = struct.unpack_from("<Q", request, offset + 8)[0]
            body = request[offset + 16:offset + 16 + size]
            require(len(body) == size, "complete recorded request body")
            try:
                session.exchange(body)
            except NativeError:
                pass
            offset += 16 + size
            frames += 1
    finally:
        session.close()
    require((directory / "requests.frames.bin").read_bytes() == request
            and (directory / "responses.frames.bin").read_bytes() == response,
            "complete deterministic native wire replay")
    return frames


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True, help="Directory containing heptatorch/")
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-image-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--case", action="append", help="Explicit diagnostic subset; default is all 16")
    args = parser.parse_args()
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "run with unoptimized python3 -I -S -B")
    binary, client, out = args.binary.resolve(strict=True), args.client.resolve(strict=True), args.output.absolute()
    binary_pin = pin(binary.read_bytes())
    require(binary_pin["sha256"] == args.expected_image_sha256, "explicit exact native image")
    client_pins = {path.name: pin(path.read_bytes()) for path in sorted((client / "heptatorch").glob("*.py"))}
    require(len(client_pins) >= 13, "complete current client modules")
    out.mkdir(parents=True, exist_ok=False)
    cases = plan()
    if args.case:
        requested = set(args.case)
        require(requested <= {case["id"] for case in cases}, "known diagnostic case names")
        cases = [case for case in cases if case["id"] in requested]
    save(out / "plan.json", cases)
    sys.path.insert(0, str(client))
    api = importlib.import_module("heptatorch")
    NativeSession, NativeError = api.NativeSession, api.NativeError
    results = []
    for case in cases:
        directory = out / "cases" / case["id"]
        row = {"case": case, "status": "FAIL", "lifetime": {"status": "FAIL"}}
        session = api.TensorSession(binary, expected_sha256=args.expected_image_sha256,
                                    trace_directory=directory / "native", timeout=15)
        owned = []
        original_wrap = session._wrap

        def wrap(response, *, rankn=False):
            previous = session._tensors.get(response.value)
            result = original_wrap(response, rankn=rankn)
            if previous is None:
                owned.append(result)
            return result

        session._wrap = wrap
        try:
            row["observation"] = observe_case(api, session, case)
            row["status"] = "PASS"
        except BaseException as error:
            row["error"] = {"type": type(error).__name__, "message": str(error),
                            "native_status": getattr(error, "status", None), "traceback": traceback.format_exc()}
        finally:
            try:
                require(session.audit(), "audit before explicit cleanup")
                for tensor in reversed(owned):
                    if not tensor._released:
                        tensor.release()
                require(session.audit(), "audit after explicit cleanup")
                for handle in sorted({tensor._handle for tensor in owned}):
                    try:
                        session.native.command(96, handle, 4)
                    except NativeError as error:
                        require(error.status == 1, "every owned public handle is revoked")
                    else:
                        raise AssertionError("owned public handle survived cleanup")
                row["lifetime"] = {"status": "PASS", "owned_wrappers": len(owned),
                                   "all_public_handles_revoked": True}
            except BaseException as error:
                row["lifetime"]["error"] = {"type": type(error).__name__, "message": str(error)}
                row["status"] = "FAIL"
            session._wrap = original_wrap
            session.close()
        row["transport"] = json.loads((directory / "native/transport.json").read_text())
        require(row["transport"]["clean_eof"] and row["transport"]["exit_code"] == 0,
                "normal native process completion")
        try:
            row["replayed_frames"] = replay(binary, args.expected_image_sha256, directory / "replay",
                                             directory / "native", NativeSession, NativeError)
            row["wire_replay"] = True
        except BaseException as error:
            row["wire_replay"] = False
            row["replay_error"] = {"type": type(error).__name__, "message": str(error)}
            row["status"] = "FAIL"
        save(directory / "result.json", row)
        results.append(row)
        print(json.dumps({"case": case["id"], "status": row["status"],
                          "lifetime": row["lifetime"]["status"], "wire_replay": row["wire_replay"]}), flush=True)
    require(pin(binary.read_bytes()) == binary_pin, "native image remains unchanged")
    require({path.name: pin(path.read_bytes()) for path in sorted((client / "heptatorch").glob("*.py"))}
            == client_pins, "complete client remains unchanged")
    passed = sum(row["status"] == "PASS" for row in results)
    report = {"schema": "heptatorch.rankn-f64-independent-regression.r41.v1",
              "status": "PASS" if passed == len(results) else "FAILURES_PRESERVED",
              "cases": len(results), "passed": passed, "failed": len(results) - passed,
              "complete_population": len(results) == 16, "native_sessions": 2 * len(results),
              "image": binary_pin, "client": client_pins, "runner": pin(Path(__file__).read_bytes()),
              "oracle": "fixed upstream first-copy signed zero plus exact finite dyadic scatter and accumulation; no Torch execution",
              "oracle_correction_document": "ORACLE_CORRECTION.json",
              "retained_identity_basis": "original frozen32 observed leaf identity stable and nonleaf identity replaced",
              "strong_wrappers_held_until_explicit_release": True,
              "deterministic_replay_is_not_an_independent_numerical_oracle": True,
              "full_pytorch_rewrite_complete": False,
              "results": [{"id": row["case"]["id"], "status": row["status"],
                           "lifetime": row["lifetime"], "wire_replay": row["wire_replay"],
                           "error": row.get("error")} for row in results]}
    save(out / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "cases", "passed", "failed")}), flush=True)
    if passed != len(results):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
