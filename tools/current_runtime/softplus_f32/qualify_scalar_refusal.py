#!/usr/bin/env python3
"""Strict Softplus scalar-overflow refusals and complete transactional rollback.

The original1017 main admission is pinned in full. This independent192-row gate
executes actual Torch refusals, native refusals, prior-gradient checks and valid
recovery. It does not inherit numerical qualification from any other report.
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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MAIN = "29b9ddf28d8e11049e95f4dfbce8c052b55a2b2cf25a2a8bc82c29dcfda1f4a5"
SOFTPLUS = 65549
VALID_BETA = 2.0
VALID_THRESHOLD = 20.0
BATCH = 16


def bits(value):
    return struct.unpack("<Q", struct.pack("<d", value))[0]


def number(value):
    return struct.unpack("<d", struct.pack("<Q", value))[0]


def contiguous(shape):
    strides = [0] * len(shape)
    step = 1
    for axis in range(len(shape) - 1, -1, -1):
        strides[axis] = step
        step *= max(1, shape[axis])
    return tuple(strides)


def cases():
    # Three distinct finite binary64 magnitudes, all strictly beyond F32 max.
    magnitudes = (float.fromhex("0x1p+128"), 1e100, sys.float_info.max)
    float32_max = float.fromhex("0x1.fffffep+127")
    rows = []
    groups = []
    for parameter in ("beta", "threshold"):
        for magnitude_index, magnitude in enumerate(magnitudes):
            for sign in (1.0, -1.0):
                overflow = sign * magnitude
                if not (math.isfinite(overflow) and abs(overflow) > float32_max):
                    raise AssertionError("declared finite binary64 scalar exceeds F32 range")
                beta = overflow if parameter == "beta" else VALID_BETA
                threshold = overflow if parameter == "threshold" else VALID_THRESHOLD
                group = dict(parameter=parameter, magnitude_index=magnitude_index,
                             sign=int(sign), beta_u64=bits(beta), threshold_u64=bits(threshold))
                groups.append(group)
                for shape in ((), (0,), (1,), (2, 3)):
                    for requires_grad in (0, 1):
                        for atomic in (False, True):
                            rows.append(dict(index=len(rows), group=len(groups)-1, **group,
                                shape=list(shape), input_strides=list(contiguous(shape)),
                                requires_grad=requires_grad, atomic=atomic))
    if not (len(groups) == 12 and len(rows) == 192
            and sum(row["atomic"] for row in rows) == 96
            and sum(row["requires_grad"] for row in rows) == 96):
        raise AssertionError("complete fixed12x4x2x2 scalar-refusal matrix")
    return rows


def command(handle, beta=VALID_BETA, threshold=VALID_THRESHOLD):
    return (3, SOFTPLUS, handle, bits(beta), bits(threshold))


def observe_refusal(torch, strict, spec):
    shape = tuple(spec["shape"])
    extent = max(1, math.prod(shape))
    raw = struct.pack("<f", 0.0) * extent
    root = strict.tensor(torch, raw).requires_grad_(bool(spec["requires_grad"]))
    view = torch.as_strided(root, shape, spec["input_strides"], 0)
    before_root = strict.snapshot(root)
    before_view = strict.snapshot(view)
    exception = None
    try:
        torch.nn.functional.softplus(view, beta=number(spec["beta_u64"]),
                                      threshold=number(spec["threshold_u64"]))
    except RuntimeError as exc:
        exception = dict(type=type(exc).__name__, message=str(exc))
    strict.need(exception is not None, "actual Torch RuntimeError for finite scalar overflow")
    strict.need(strict.snapshot(root) == before_root and strict.snapshot(view) == before_view,
                "actual refused Torch call preserves complete input and shared Version")
    outputs = [torch.nn.functional.softplus(view, beta=VALID_BETA, threshold=VALID_THRESHOLD)
               for _ in range(2 if spec["atomic"] else 1)]
    expected = dict(index=spec["index"], refusal=exception,
                    input=before_view, root=before_root,
                    outputs=[strict.snapshot(output) for output in outputs])
    if spec["requires_grad"]:
        view.retain_grad()
        seed_root = strict.tensor(torch, struct.pack("<f", 1.0) * extent)
        seed = torch.as_strided(seed_root, shape, spec["input_strides"], 0)
        outputs[-1].backward(seed)
        expected.update(seed=strict.snapshot(seed), root_gradient=strict.snapshot(root.grad),
                        retained_gradient=strict.snapshot(view.grad))
    strict.need(strict.snapshot(root) == before_root and strict.snapshot(view) == before_view,
                "valid Torch recovery preserves complete source bytes and metadata")
    return expected


def fixture(torch, state, native):
    strict, ctx = state["strict"], state["ctx"]
    wire, prod, memory, old = (ctx[key] for key in ("wire", "prod", "Memory", "old"))
    raw = struct.pack("<f", 0.0) * 2
    seed_raw = struct.pack("<f", 1.0) * 2
    tr = strict.tensor(torch, raw).requires_grad_()
    tv = torch.as_strided(tr, (2,), (1,), 0)
    tv.retain_grad()
    ty = torch.nn.functional.softplus(tv, beta=VALID_BETA, threshold=VALID_THRESHOLD)
    ts = strict.tensor(torch, seed_raw)
    ty.backward(ts)
    root = prod.create(wire, native, 0, (2,), raw, 1)
    view = native.run([old.view_packet(wire, root, (2,), (1,), 0)])[0]["value"]
    strict.need(native.run([(93, view)])[0]["value"] == 1, "retain preexisting fixture gradient")
    target = native.run([command(view)])[0]["value"]
    seed = prod.create(wire, native, 0, (2,), seed_raw, 0)
    strict.need(native.run([(29, target, seed)])[0]["value"] == 1,
                "actual first backward establishes preexisting root and retained gradients")
    root_payload = native.run([(11, root)])[0]
    strict.need(root_payload["value"] == 2 and root_payload["payload"] == strict.logical_raw(tr.grad),
                "preexisting full root gradient equals actual Torch")
    root_token = native.run([(91, root)])[0]["value"]
    retained_token = native.run([(91, view)])[0]["value"]
    strict.need(root_token != 0 and retained_token != 0,
                "both preexisting gradient bindings have actual public Tensor tokens")
    root_reference, retained_reference = strict.snapshot(tr.grad), strict.snapshot(tv.grad)
    root_gradient_meta = strict.check_tensor(ctx, native, root_token, root_reference)
    retained_meta = strict.check_tensor(ctx, native, retained_token, retained_reference)
    return dict(root=root, view=view, target=target, seed=seed,
                root_token=root_token, retained_token=retained_token,
                root_payload=root_payload, root_reference=root_reference,
                retained_reference=retained_reference,
                root_gradient_meta=root_gradient_meta, retained_meta=retained_meta)


def check_fixture(state, native, saved):
    strict, ctx = state["strict"], state["ctx"]
    strict.need(native.run([(11, saved["root"])])[0] == saved["root_payload"],
                "complete preexisting root gradient survives the refusal and recovery")
    root_alias = native.run([(91, saved["root"])])[0]["value"]
    retained_alias = native.run([(91, saved["view"])])[0]["value"]
    strict.need(root_alias == saved["root_token"] and retained_alias == saved["retained_token"],
                "both getters return unchanged previously public gradient tokens")
    strict.need(strict.check_tensor(ctx, native, root_alias, saved["root_reference"])
                == saved["root_gradient_meta"],
                "preexisting public root gradient metadata and Storage remain unchanged")
    strict.need(strict.check_tensor(ctx, native, retained_alias, saved["retained_reference"])
                == saved["retained_meta"],
                "preexisting public retained gradient metadata and Storage remain unchanged")
    # The repeated opcode91 results are aliases. They add no public ownership and
    # are deliberately not released here. Original unique tokens are released once.


def execute(torch, state, native, spec, expected, counters):
    strict, ctx, project = state["strict"], state["ctx"], state["project"]
    wire, prod, life, memory, old = (ctx[key] for key in ("wire", "prod", "life", "Memory", "old"))
    first = native.frames + 1
    baseline = life.counts(native.owner(), memory)
    native.phase = "scalar-refusal-%03d-fixture" % spec["index"]
    saved = fixture(torch, state, native)
    shape = tuple(spec["shape"])
    extent = max(1, math.prod(shape))
    raw = struct.pack("<f", 0.0) * extent
    root = prod.create(wire, native, 0, (extent,), raw, spec["requires_grad"])
    view = native.run([old.view_packet(wire, root, shape, spec["input_strides"], 0)])[0]["value"]
    root_meta = prod.meta(wire, native, root)
    view_meta = strict.check_tensor(ctx, native, view, expected["input"])
    if spec["requires_grad"]:
        strict.need(native.run([(93, view)])[0]["value"] == 1, "retain recovery input-view gradient")
    marker = prod.create(wire, native, 0, (1,), struct.pack("<f", 3.0), 0)
    marker_meta = prod.meta(wire, native, marker)
    invalid = (3, SOFTPLUS, view, spec["beta_u64"], spec["threshold_u64"])
    request_commands = ([(95, marker, 0x3f800000), command(view), invalid]
                        if spec["atomic"] else [invalid])
    request = wire.packet(request_commands)
    before_counts = life.counts(native.owner(), memory)
    owner_before = native.owner()
    native.phase = "scalar-refusal-%03d-refuse" % spec["index"]
    status, records = wire.parse(native.exchange(request))
    refused_frame = native.frames
    owner_after = native.owner()
    strict.need(status == 1 and records == [] and owner_after == owner_before,
                "scalar conversion error1 returns no partial records and restores every Owner byte")
    strict.need(life.counts(owner_after, memory) == before_counts,
                "all live resource counts exactly survive the rejected complete transaction")
    strict.need(prod.meta(wire, native, marker) == marker_meta
                and prod.physical(native, memory, marker, marker_meta)[0] == struct.pack("<f", 3.0),
                "earlier marker mutation bytes and shared Version are fully rolled back")
    strict.need(prod.meta(wire, native, root) == root_meta
                and prod.physical(native, memory, root, root_meta)[0] == raw,
                "rejected scalar conversion preserves complete source root bytes and metadata")
    strict.need(strict.check_tensor(ctx, native, view, expected["input"]) == view_meta,
                "rejected scalar conversion preserves complete source view metadata")
    check_fixture(state, native, saved)
    native.phase = "scalar-refusal-%03d-valid-recovery" % spec["index"]
    recovery_commands = ([(95, marker, 0x3f800000), command(view), command(view)]
                         if spec["atomic"] else [command(view)])
    records = native.run(recovery_commands)
    if spec["atomic"]:
        strict.need(len(records) == 3 and records[0]["opcode"] == 95 and records[0]["value"] == marker,
                    "replacement valid transaction commits every declared operation")
        output_rows = records[1:]
    else:
        strict.need(len(records) == 1, "valid single-call recovery completes")
        output_rows = records
    strict.need(all(row["opcode"] == 3 for row in output_rows),
                "every recovered Softplus result is an actual successful command3")
    targets = [row["value"] for row in output_rows]
    actual_outputs = []
    for target, reference in zip(targets, expected["outputs"], strict=True):
        actual = state["main_gate"].check_result(state, native, target, reference,
            "scalar-valid-recovery", counters, (root_meta, view_meta))
        strict.need(actual["graph_operation"] == (70 if spec["requires_grad"] else 0),
                    "valid scalar recovery preserves actual Softplus graph and no-grad boundary")
        actual_outputs.append(actual)
    gradient_tokens = []
    seeds = []
    actual_gradients = None
    if spec["requires_grad"]:
        seed_root = prod.create(wire, native, 0, (extent,), struct.pack("<f", 1.0) * extent, 0)
        seed = native.run([old.view_packet(wire, seed_root, shape, spec["input_strides"], 0)])[0]["value"]
        strict.check_tensor(ctx, native, seed, expected["seed"])
        strict.need(native.run([(29, targets[-1], seed)])[0]["value"] == 1,
                    "actual seeded first backward succeeds after scalar refusal recovery")
        row = native.run([(11, root)])[0]
        strict.need(row["value"] == extent and row["payload"].hex()
                    == expected["root_gradient"]["logical_hex"],
                    "full recovery root cotangent equals actual Torch including empty storage")
        root_token = native.run([(91, root)])[0]["value"]
        retained_token = native.run([(91, view)])[0]["value"]
        strict.check_tensor(ctx, native, root_token, expected["root_gradient"])
        strict.check_tensor(ctx, native, retained_token, expected["retained_gradient"])
        gradient_tokens = [root_token, retained_token]
        seeds = [seed, seed_root]
        actual_gradients = dict(root_gradient_hex=row["payload"].hex(),
                                root_token=root_token, retained_token=retained_token)
    changed_marker = prod.meta(wire, native, marker)
    strict.need(changed_marker["storage_id"] == marker_meta["storage_id"]
                and changed_marker["version_id"] == marker_meta["version_id"]
                and changed_marker["version"] == marker_meta["version"] + int(spec["atomic"])
                and prod.physical(native, memory, marker, changed_marker)[0]
                    == struct.pack("<f", 4.0 if spec["atomic"] else 3.0),
                "valid recovery changes the marker and its Version exactly once only in atomic mode")
    check_fixture(state, native, saved)
    strict.need(prod.meta(wire, native, root) == root_meta
                and prod.physical(native, memory, root, root_meta)[0] == raw,
                "complete recovery source root stays unchanged")
    strict.check_tensor(ctx, native, view, expected["input"])
    native.phase = "scalar-refusal-%03d-release" % spec["index"]
    handles = (gradient_tokens + seeds + targets + [marker, view, root,
        saved["root_token"], saved["retained_token"], saved["target"],
        saved["seed"], saved["view"], saved["root"]])
    # Public getters can expose the same already-public token. Release each
    # original unique token exactly once; never release a borrowed getter alias.
    strict.release(native, *dict.fromkeys(handles))
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    return dict(index=spec["index"], group=spec["group"], atomic=spec["atomic"],
        shape=spec["shape"], requires_grad=spec["requires_grad"], status_code=status,
        first_frame=first, refused_frame=refused_frame, last_frame=native.frames,
        request_sha256=strict.sha(request), whole_owner_before_sha256=strict.sha(owner_before["bytes"]),
        whole_owner_after_sha256=strict.sha(owner_after["bytes"]), whole_owner_rollback=True,
        before_refusal_counts=before_counts, terminal_counts=terminal,
        prior_root_token=saved["root_token"], prior_retained_token=saved["retained_token"],
        prior_root_reference=saved["root_reference"], prior_retained_reference=saved["retained_reference"],
        prior_gradients_and_tokens_preserved=True, borrowed_getter_aliases_released=False,
        outputs=actual_outputs, recovery_gradients=actual_gradients)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "second-build", "output", "oracle-lock"):
        parser.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    for name in ("expected-first-build-sha256", "expected-second-build-sha256",
                 "expected-qualifier-sha256", "expected-scalar-qualifier-sha256"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    this = Path(__file__).read_bytes()
    if hashlib.sha256(this).hexdigest() != args.expected_scalar_qualifier_sha256:
        raise ValueError("complete actual scalar-refusal qualifier source")
    source = (HERE / "qualify_main.py").read_bytes()
    if hashlib.sha256(source).hexdigest() != MAIN or args.expected_qualifier_sha256 != MAIN:
        raise ValueError("complete frozen original1017 main admission")
    spec = importlib.util.spec_from_file_location("softplus_scalar_original_main", HERE / "qualify_main.py")
    main_gate = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = main_gate
    exec(compile(source, str(HERE / "qualify_main.py"), "exec", dont_inherit=True, optimize=0),
         main_gate.__dict__)
    state = native = owners = lock = None
    completed = []
    processes = []
    finalized = False
    try:
        state = main_gate.admit(args)
        state["main_gate"] = main_gate
        strict, q, ctx = state["strict"], state["q"], state["ctx"]
        own = str(Path(__file__).resolve())
        strict.need(own in state["sources"] and state["sources"][own]["sha256"] == strict.sha(this),
                    "complete scalar qualifier is captured in the source closure before execution")
        rows = cases()
        strict.dump(args.output / "scalar-cases-input.json", rows)
        strict.progress(args.output, "waiting-scalar-oracle-lock", cases=len(rows))
        lock = args.oracle_lock.open("a+b")
        fcntl.flock(lock, fcntl.LOCK_EX)
        torch = strict.start_oracle(state, args.output)
        owners = q.Owners(args.output)
        Capture = q.capture_session_class(ctx["wire"])
        counters = dict(words=0, finite=0, NaN_classification=0, infinity=0, zero_sign=0,
                        max_absolute_error=0.0, max_relative_error=0.0)
        expected_dir = args.output / "expected-scalar"
        expected_dir.mkdir()
        with (args.output / "scalar-actual-cases.jsonl").open("x") as actual_file:
            for position, row in enumerate(rows):
                if position % BATCH == 0:
                    native = Capture(args.build / "heptatorch",
                        args.output / ("native-scalar-%03d" % (position // BATCH)), owners)
                    ctx["count"].initialize(ctx["prod"], ctx["wire"], native, ctx["Memory"], ctx["life"])
                strict.dump(args.output / "current-scalar-case.json", row)
                expected = observe_refusal(torch, strict, row)
                strict.dump(expected_dir / ("case-%03d.json" % position), expected)
                actual = execute(torch, state, native, row, expected, counters)
                actual_file.write(json.dumps(actual, sort_keys=True, allow_nan=False) + "\n")
                actual_file.flush()
                completed.append(position)
                if (position + 1) % BATCH == 0 or position + 1 == len(rows):
                    first = position - position % BATCH
                    strict.finish_session(native, ctx, args.output, processes,
                                          "softplus-scalar-refusal192", first, position-first+1)
                    native = None
                    strict.progress(args.output, "actual-scalar-progress", completed=len(completed), total=192)
        strict.need(completed == list(range(192)) and len(processes) == 12,
                    "every fixed refusal row and all bounded native sessions completed")
        strict.dump(args.output / "owners.json", owners.records)
        custody = strict.finish_oracle(state, args.output)
        finalized = True
        report = dict(schema="heptatorch.softplus-f32.scalar-refusal192.v1",
            status="PASS_ACTUAL_SCALAR_REFUSAL192", source_sha256=main_gate.SOURCE,
            native_sha256=main_gate.IMAGE, functions=1017, cases=192, scalar_groups=12,
            single_call_refusals=96, atomic_refusals=96, recovery_first_backwards=96,
            actual_Torch_RuntimeErrors=192, native_scalar_conversion_status=1,
            every_complete_owner_transaction_rollback=True,
            every_prior_root_and_retained_gradient_token_preserved=True,
            borrowed_getter_aliases_released=False, all_terminal_resource_counts_restored=True,
            native_processes=processes, frames=sum(row["frames"] for row in processes),
            owner_files=owners.records, numerical_checks=counters,
            reference_custody=custody, source_inputs=state["sources"],
            evidence_files=strict.evidence_manifest(args.output),
            original_eleven_provenance=state["provenance"],
            actual_process=state["receipt"]["actual_process"],
            all_inputs_unchanged=True, native_executed=True, Torch_executed=True,
            numerical_qualification_transferred=False,
            independent_physical_readback_completed=False,
            full_bounded_softplus_qualification_complete=False,
            full_pytorch_rewrite_complete=False)
        strict.dump(args.output / "report.json", report)
        print(json.dumps({key: report[key] for key in
            ("status", "source_sha256", "native_sha256", "cases", "frames")}, sort_keys=True), flush=True)
    except BaseException:
        original = traceback.format_exc()
        cleanup = {}
        if native is not None:
            try:
                native.finish()
                cleanup["native_finish"] = "COMPLETE_NORMAL_EXIT_AND_EOF"
            except BaseException:
                cleanup["native_finish_error"] = traceback.format_exc()
        if owners is not None:
            state["strict"].dump(args.output / "owners.json", owners.records)
        if state is not None and "wheel" in state and not finalized:
            try:
                cleanup["strict_reference_finalization"] = state["strict"].finish_oracle(state, args.output)
            except BaseException:
                cleanup["strict_reference_finalization_error"] = traceback.format_exc()
        if args.output.is_dir():
            (args.output / "failure.json").write_text(json.dumps(dict(status="FAIL", traceback=original,
                completed_cases=len(completed), cleanup=cleanup, partial_run_qualified=False),
                sort_keys=True, indent=2) + "\n")
        raise
    finally:
        if lock is not None:
            fcntl.flock(lock, fcntl.LOCK_UN)
            lock.close()


if __name__ == "__main__":
    main()
