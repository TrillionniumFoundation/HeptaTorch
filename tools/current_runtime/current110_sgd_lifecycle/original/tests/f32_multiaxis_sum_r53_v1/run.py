#!/usr/bin/env python3
"""Native F32 multi-axis sum, independent coordinate sums, gradients and traces."""

import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import struct
import sys
import traceback


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def coordinates(shape):
    return itertools.product(*(range(size) for size in shape))


def nested(values, shape):
    iterator = iter(values)
    def build(rest):
        if not rest:
            return next(iterator)
        return [build(rest[1:]) for _ in range(rest[0])]
    result = build(shape)
    require(next(iterator, None) is None, "independent reshape consumed all values")
    return result


def expected(values, shape, dimensions, keep):
    rank = len(shape)
    axes = set((axis + rank if axis < 0 else axis) for axis in dimensions)
    if not dimensions:
        axes = set(range(rank))
    outshape = tuple(1 if axis in axes else size for axis, size in enumerate(shape)
                     if keep or axis not in axes)
    indices = list(coordinates(outshape))
    positions = {coord: index for index, coord in enumerate(indices)}
    sums = [0.0] * len(indices)
    projection = []
    for coord, value in zip(coordinates(shape), values):
        projected = tuple(0 if axis in axes else cell for axis, cell in enumerate(coord)
                          if keep or axis not in axes)
        position = positions[projected]
        sums[position] += value
        projection.append(position)
    return outshape, sums, projection


def tensor(ht, session, shape, values, requires=False):
    if math.prod(shape) == 0:
        return session.full(shape, 0.0, dtype=ht.float32, requires_grad=requires)
    return session.tensor(nested(values, shape), dtype=ht.float32, requires_grad=requires)


def assert_tensor(value, shape, data, message):
    require(tuple(value.shape) == tuple(shape), message + ": shape")
    require(value.to_bytes() == b"".join(struct.pack("<f", x) for x in data),
            message + ": complete F32 bytes")


def plan():
    cases = []
    shapes = [(), (3,), (2, 3), (2, 3, 2), (2, 2, 3, 2)]
    axes = [ [(), (0,), (-1,)], [(), (0,), (-1,)],
             [(), (0,), (1,), (1, 0), (-2, -1)],
             [(), (0, 2), (2, 0), (-3, -1), (1,)],
             [(), (0, 2), (1, 3), (-4, -2), (3, 0)] ]
    for shape, options in zip(shapes, axes):
        for dims in options:
            for keep in (False, True):
                cases.append({"kind": "ordinary", "shape": shape, "dims": dims,
                              "keep": keep, "tracked": True})
    for shape, dims in [((2, 0, 3), (0, 2)), ((2, 0, 3), (1,)),
                         ((0, 2, 3), (0, 2)), ((0,), ()), ((2, 3), (0, 1))]:
        for keep in (False, True):
            cases.append({"kind": "ordinary", "shape": shape, "dims": dims,
                          "keep": keep, "tracked": True})
    for kind in ("untracked", "list_dims", "functional", "strided", "shared_graph", "retained_graph"):
        for keep in (False, True):
            cases.append({"kind": kind, "shape": (2, 3, 4), "dims": (-3, -1),
                          "keep": keep, "tracked": kind != "untracked"})
    for bad in ("duplicate", "negative_duplicate", "too_large", "too_negative",
                "non_integer", "native_reserved", "native_mask", "native_keep"):
        cases.append({"kind": "reject", "bad": bad, "shape": (2, 3, 4),
                      "dims": (0, 2), "keep": False, "tracked": True})
    # Existing mean and ordinary sum routes are regression controls on the same image.
    for kind in ("legacy_sum", "legacy_mean"):
        cases.append({"kind": kind, "shape": (2, 2), "dims": (),
                      "keep": False, "tracked": True})
    for keep in (False, True):
        cases.append({"kind": "mean_control", "shape": (2, 2, 4), "dims": (0, 2),
                      "keep": keep, "tracked": True})
    for number, case in enumerate(cases):
        case["name"] = f"{number:03d}_{case['kind']}"
    return cases


def exercise(ht, session, case, row):
    shape = tuple(case["shape"])
    values = [(i % 13 - 6) * 0.25 for i in range(math.prod(shape))]
    x = tensor(ht, session, shape, values, case["tracked"])
    handles = [x]
    source, source_shape, source_values = x, shape, values
    try:
        if case["kind"] == "reject":
            before = x.to_bytes(), x._version
            invalid = {"duplicate": (0, 0), "negative_duplicate": (0, -3),
                       "too_large": (0, 3), "too_negative": (-4,),
                       "non_integer": (0, 1.5)}
            try:
                if case["bad"].startswith("native_"):
                    packed = (1 << 63) | 5 | (2 << 4) | (2 << 16)
                    keep = 0
                    if case["bad"] == "native_reserved":
                        packed |= 1 << 45
                    elif case["bad"] == "native_mask":
                        packed = (packed & ~15) | 3
                    else:
                        keep = 2
                    unexpected = session._wrap(session.native.command(20, 5461325, x._handle, packed, keep))
                else:
                    unexpected = x.sum(invalid[case["bad"]])
                handles.append(unexpected)
            except (TypeError, IndexError, RuntimeError, ht.NativeError) as error:
                row["refusal"] = {"type": type(error).__name__, "message": str(error)}
            else:
                raise AssertionError("invalid dimensions or native packet were accepted")
            require((x.to_bytes(), x._version) == before, "rejection changed input data or version")
            y = x.sum((0, 2))
            handles.append(y)
            outshape, sums, _ = expected(values, shape, (0, 2), False)
            assert_tensor(y, outshape, sums, "recovery after refusal")
            row["same_session_recovered"] = True
            return

        if case["kind"] == "strided":
            source = x.transpose(0, 2)
            handles.append(source)
            source_shape = tuple(reversed(shape))
            by_coord = dict(zip(coordinates(shape), values))
            source_values = [by_coord[tuple(reversed(coord))] for coord in coordinates(source_shape)]
        dims = list(case["dims"]) if case["kind"] == "list_dims" else tuple(case["dims"])
        outshape, sums, projection = expected(source_values, source_shape, dims, case["keep"])
        if case["kind"] == "legacy_sum":
            y = source.sum()
        elif case["kind"] == "legacy_mean":
            y = source.mean()
            sums = [value / math.prod(source_shape) for value in sums]
        elif case["kind"] == "mean_control":
            packed = (1 << 63) | 5 | (2 << 4) | (2 << 16)
            y = session._wrap(session.native.command(20, 1296384334, source._handle, packed, int(case["keep"])))
            sums = [value / 8.0 for value in sums]
        elif case["kind"] == "functional":
            y = ht.sum(source, dim=dims, keepdim=case["keep"])
        else:
            y = source.sum(dims, keepdim=case["keep"])
        handles.append(y)
        expected_forward = sums
        if case["kind"] == "shared_graph":
            square = source * source
            square_sum = square.sum(dims, keepdim=case["keep"])
            combined = y + square_sum
            handles.extend([square, square_sum, combined])
            _, square_values, _ = expected([v * v for v in source_values], source_shape, dims, case["keep"])
            expected_forward = [a + b for a, b in zip(sums, square_values)]
            y = combined
        assert_tensor(y, outshape, expected_forward, "coordinate sum")
        row.update(shape=list(outshape), values=expected_forward,
                   source_strides=list(source.stride()), requires_grad=y.requires_grad)
        require(y.requires_grad == case["tracked"], "native gradient tracking")
        if case["tracked"]:
            seed_values = [(i % 7 + 1) * 0.25 for i in range(math.prod(outshape))]
            seed = tensor(ht, session, outshape, seed_values)
            handles.append(seed)
            retained = case["kind"] == "retained_graph"
            y.backward(seed, retain_graph=retained)
            grad = x.grad
            require(grad is not None, "native input gradient missing")
            handles.append(grad)
            gradients = [seed_values[index] for index in projection]
            if case["kind"] == "legacy_mean":
                gradients = [v / math.prod(source_shape) for v in gradients]
            if case["kind"] == "mean_control":
                gradients = [v / 8.0 for v in gradients]
            if case["kind"] == "shared_graph":
                gradients = [(1.0 + 2.0 * v) * g for v, g in zip(source_values, gradients)]
            if case["kind"] == "strided":
                transposed = dict(zip(coordinates(source_shape), gradients))
                gradients = [transposed[tuple(reversed(coord))] for coord in coordinates(shape)]
            assert_tensor(grad, shape, gradients, "independent sum adjoint")
            row["gradient"] = gradients
            if retained:
                y.backward(seed)
                again = x.grad
                handles.append(again)
                assert_tensor(again, shape, [2.0 * g for g in gradients], "retained second backward")
                row["retained_backward_count"] = 2
        require(session.audit(), "complete live native Owner audit")
    finally:
        seen = set()
        for handle in reversed(handles):
            if id(handle) not in seen:
                seen.add(id(handle))
                handle.release()
        require(session.audit(), "complete native cleanup audit")


def check_trace(directory, native):
    terminal = json.loads((directory / "transport.json").read_bytes())
    require(terminal["clean_eof"] and terminal["process_stopped"]
            and terminal["exit_code"] == 0 and not terminal["cleanup_errors"], "native clean EOF")
    require(terminal["binary_before"] == terminal["binary_after"] == native, "native image changed")
    events = [json.loads(line) for line in (directory / "frames.jsonl").read_text().splitlines()]
    require(len(events) == terminal["completed_frames"], "complete frame index")
    for filename, magic, key in (("requests.frames.bin", b"HTOWNR01", "request"),
                                 ("responses.frames.bin", b"HTOWNS01", "response")):
        raw = (directory / filename).read_bytes()
        offset = 0
        for number, event in enumerate(events, 1):
            require(offset + 16 <= len(raw) and raw[offset:offset + 8] == magic, "native frame header")
            size, = struct.unpack_from("<Q", raw, offset + 8)
            end = offset + 16 + size
            require(end <= len(raw) and event["frame"] == number and pin(raw[offset:end]) == event[key],
                    "complete native frame readback")
            offset = end
        require(offset == len(raw), "unindexed native frame bytes")
    return len(events)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--label", required=True)
    args = parser.parse_args()
    require(not sys.flags.optimize, "assertions must be enabled")
    client = args.client.resolve()
    files = sorted((client / "heptatorch").glob("*.py"))
    require(len(files) == 14, "exactly fourteen client source files required")
    sources = {path.name: pin(path.read_bytes()) for path in files}
    native = pin(args.binary.read_bytes())
    sys.path.insert(0, str(client))
    import heptatorch as ht
    require(Path(ht.__file__).resolve() == client / "heptatorch/__init__.py", "wrong client imported")
    args.output.mkdir(parents=True, exist_ok=False)
    cases = plan()
    write_json(args.output / "plan.json", cases)
    rows = []
    for case in cases:
        row = {"case": case, "status": "FAIL", "observation": {}}
        trace = args.output / case["name"]
        try:
            with ht.TensorSession(args.binary, expected_sha256=native["sha256"],
                                  trace_directory=trace, timeout=120) as session:
                try:
                    exercise(ht, session, case, row["observation"])
                except BaseException:
                    row["error"] = traceback.format_exc()
                else:
                    row["status"] = "PASS"
            row["frames"] = check_trace(trace, native)
        except BaseException:
            row["status"] = "FAIL"
            row["process_or_trace_error"] = traceback.format_exc()
        rows.append(row)
        write_json(args.output / (case["name"] + ".json"), row)
        print(json.dumps({"case": case["name"], "status": row["status"]}), flush=True)
    unchanged = sources == {path.name: pin(path.read_bytes()) for path in files} and native == pin(args.binary.read_bytes())
    passed = sum(row["status"] == "PASS" for row in rows)
    report = {"schema": "heptatorch.f32-multiaxis-sum.native.r53.v1", "label": args.label,
              "status": "PASS" if unchanged and passed == len(cases) else "FAIL", "passed": passed,
              "total": len(cases), "cases": rows, "native": native, "sources": sources,
              "client": str(client), "all_inputs_unchanged": unchanged,
              "runner": pin(Path(__file__).read_bytes()), "frames": sum(row.get("frames", 0) for row in rows),
              "oracle": "independent coordinate projection and exact dyadic sums/adjoints",
              "tensor_arithmetic": "HIA native commands", "full_pytorch_rewrite_complete": False}
    write_json(args.output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "passed", "total", "frames")}))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
