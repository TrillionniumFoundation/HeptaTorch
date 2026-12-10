#!/usr/bin/env python3
"""Additional strict two-backward direct-leaf observations of sealed Tanhshrink.

This driver supplements, and does not replace or mutate, the frozen 2376-row
producer. It uses its complete two-cold/source admission, comparison rules,
native capture and original strict installed-wheel custody without overrides.
"""
import argparse
import fcntl
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent.parent
QUALIFIER = "0a3674e3b7856d20fd5b37fefeb6d3c1e5c8b40a98734ad92a523f049305cf5e"


def load_qualifier():
    path = HERE / "qualify_main.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != QUALIFIER:
        raise ValueError("unchanged complete Tanhshrink qualifier source")
    spec = importlib.util.spec_from_file_location("tanhshrink_frozen_direct_leaf_qualifier", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def bind_driver(state, output, expected):
    path = Path(__file__).resolve(strict=True)
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    state["project"].need(digest == expected, "explicit complete supplemental driver pin")
    target = output / "source-inputs" / (digest + ".bin")
    if target.exists():
        state["project"].need(target.read_bytes() == raw, "identical complete driver snapshot")
    else:
        with target.open("xb") as stream:
            stream.write(raw)
        target.chmod(0o400)
    state["sources"][str(path)] = dict(bytes=len(raw), sha256=digest,
        snapshot="source-inputs/" + digest + ".bin", mode=path.stat().st_mode & 0o777)
    state["strict"].dump(output / "source-input-manifest.json", state["sources"])


def exercise(torch, state, native, counters):
    strict, ctx, need = state["strict"], state["ctx"], state["project"].need
    wire, prod, life, memory = (ctx[key] for key in ("wire", "prod", "life", "Memory"))
    rows = []
    for shape in ((4,), (2, 1, 3), (2, 0)):
        label = "direct-leaf-" + "x".join(str(v) for v in shape)
        native.phase = label + "-create"
        first = native.frames + 1
        baseline = life.counts(native.owner(), memory)
        count = math.prod(shape)
        values = (0.5, -1.0, 0.0, -0.0, 0.125, -4.0)
        raw = b"".join(struct.pack("<f", values[i % len(values)]) for i in range(count))
        seed_raw = b"".join(struct.pack("<f", 2.0 if i % 2 else -0.5) for i in range(count))
        tr = strict.tensor(torch, raw).reshape(shape).clone().requires_grad_()
        ts = strict.tensor(torch, seed_raw).reshape(shape).clone()
        need(tr.is_leaf, "the real reference input is a direct leaf")
        ty = torch.nn.functional.tanhshrink(tr)
        root = prod.create(wire, native, 0, shape, raw, 1)
        need(native.run([(93, root)])[0]["value"] == 1, "actual native leaf retain_grad")
        target = native.run([(3, 65552, root)])[0]["value"]
        seed = prod.create(wire, native, 0, shape, seed_raw, 0)
        input_expected, seed_expected = strict.snapshot(tr), strict.snapshot(ts)
        state["check_result"](state, native, target, strict.snapshot(ty), label + "-forward", counters)
        root_before, seed_before = prod.meta(wire, native, root), prod.meta(wire, native, seed)
        first_handle, first_meta, rounds = None, None, []
        for number in range(2):
            native.phase = label + "-backward-" + str(number + 1)
            ty.backward(ts, retain_graph=True)
            need(native.run([(29, target, seed)])[0]["value"] == 1, "actual direct-leaf repeated backward")
            expected = strict.snapshot(tr.grad)
            need(expected["version"] == number, "actual Torch direct-leaf gradient Version 0 then 1")
            handle = native.run([(91, root)])[0]["value"]
            actual = state["check_result"](state, native, handle, expected,
                                           label + "-retained-" + str(number + 1), counters)
            meta = actual["metadata"]
            if number == 0:
                first_handle, first_meta = handle, meta
            else:
                need(handle == first_handle, "public gradient lookup is idempotent while the handle is live")
                need(meta["storage_id"] == first_meta["storage_id"]
                     and meta["version_id"] == first_meta["version_id"],
                     "second accumulation updates the original retained Storage and Version")
                state["check_result"](state, native, first_handle, expected,
                                       label + "-first-public-alias-after-second-backward", counters)
            root_result = native.run([(11, root)])[0]
            need(root_result["value"] == count, "complete direct-leaf accumulated gradient")
            state["compare"](root_result["payload"], bytes.fromhex(expected["logical_hex"]),
                             label + "-gradient-" + str(number + 1), counters)
            strict.check_tensor(ctx, native, root, input_expected)
            strict.check_tensor(ctx, native, seed, seed_expected)
            need(prod.meta(wire, native, root) == root_before
                 and prod.meta(wire, native, seed) == seed_before,
                 "input and seed Storage, Version and all metadata stay unchanged")
            rounds.append(dict(round=number + 1, expected=expected, actual=actual))
        native.phase = label + "-release"
        strict.release(native, first_handle)
        native.error([(13, first_handle)], 1)
        strict.release(native, target, seed, root)
        terminal = life.counts(native.owner(), memory)
        life.assert_results(baseline, terminal, 0)
        rows.append(dict(shape=list(shape), first_frame=first, last_frame=native.frames,
                         rounds=rounds, terminal_counts=terminal))
    need(len(rows) == 3, "all three direct-leaf geometries and six backwards")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "second-build", "output", "oracle-lock"):
        parser.add_argument("--" + name, type=lambda v: Path(v).resolve(), required=True)
    for name in ("expected-first-build-sha256", "expected-second-build-sha256",
                 "expected-driver-sha256"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    args.expected_qualifier_sha256 = QUALIFIER
    state, native = None, None
    try:
        qualifier = load_qualifier()
        state = qualifier.admit(args)
        bind_driver(state, args.output, args.expected_driver_sha256)
        strict, q, ctx = state["strict"], state["q"], state["ctx"]
        with args.oracle_lock.open("a+b") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            torch = strict.start_oracle(state, args.output)
            owners = q.Owners(args.output)
            Capture = q.capture_session_class(ctx["wire"])
            native = Capture(args.build / "heptatorch", args.output / "native", owners)
            ctx["count"].initialize(ctx["prod"], ctx["wire"], native, ctx["Memory"], ctx["life"])
            counters = dict(words=0, finite=0, NaN_classification=0, infinity=0, zero_sign=0,
                            max_absolute_error=0.0, max_relative_error=0.0)
            rows = exercise(torch, state, native, counters)
            processes = []
            strict.finish_session(native, ctx, args.output, processes, "tanhshrink-direct-leaf-twice", 0, 3)
            native = None
            custody = strict.finish_oracle(state, args.output)
            report = dict(schema="heptatorch.tanhshrink-f32.strict-direct-leaf-twice.v1",
                status="PASS_STRICT_DIRECT_LEAF_TWICE", cases=3, backwards=6, rows=rows,
                source_sha256=qualifier.SOURCE, native_sha256=qualifier.IMAGE,
                driver_sha256=args.expected_driver_sha256, numerical_checks=counters,
                reference_custody=custody, processes=processes, owner_files=owners.records,
                source_input_manifest_sha256=hashlib.sha256(
                    (args.output / "source-input-manifest.json").read_bytes()).hexdigest(),
                native_executed=True, Torch_executed=True,
                original2376_matrix_replaced=False, independent_readback_completed=False,
                full_pytorch_rewrite_complete=False)
            strict.dump(args.output / "report.json", report)
            print(json.dumps({key:report[key] for key in ("status", "cases", "backwards",
                "source_sha256", "native_sha256")}), flush=True)
    except BaseException:
        original = traceback.format_exc()
        cleanup = {}
        if native is not None:
            try:
                native.finish()
                cleanup["native_finish"] = "COMPLETE_NORMAL_EXIT_AND_EOF"
            except BaseException:
                cleanup["native_finish_error"] = traceback.format_exc()
        if state is not None and "wheel" in state:
            try:
                cleanup["strict_reference_finalization"] = state["strict"].finish_oracle(state, args.output)
            except BaseException:
                cleanup["strict_reference_finalization_error"] = traceback.format_exc()
        if args.output.is_dir():
            (args.output / "failure.json").write_text(json.dumps(dict(status="FAIL", traceback=original,
                cleanup=cleanup, partial_run_qualified=False), sort_keys=True, indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
