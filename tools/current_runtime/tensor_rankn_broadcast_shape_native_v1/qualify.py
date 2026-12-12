#!/usr/bin/env python3
"""Execute all original checked-shape rows using real HIA machine code."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import time
import types

NATIVE = Path(__file__).resolve().parent
ROOT = NATIVE.parents[2]
MODEL = NATIVE / "model.py"
MODEL_SHA = "1d7060e19e6a76e36866a0d8bb6fe0f15c50a85bcb77928b1e3fee50c2f18cd9"
MASK = (1 << 64) - 1


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def js(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def module(path, name, expected=None):
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected, "changed fixed source: " + str(path))
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result, raw


def packet(row):
    left, right, left_rank, right_rank = row
    capacity = min(max(left_rank, right_rank), 64)
    words = (0xA011A011A011A011, *left, 0xA022A022A022A022,
             0xB011B011B011B011, *right, 0xB022B022B022B022,
             0xC011C011C011C011,
             *(0xF00D000000000000 + i for i in range(capacity)),
             0xC022C022C022C022)
    geometry = struct.pack("<" + "Q" * len(words), *words)
    return (struct.pack("<8s11Q", b"HNBRSHP1", 1, 1, left_rank, right_rank, capacity, 0,
                        104, 120 + len(left) * 8, 136 + (len(left) + len(right)) * 8,
                        96 + len(geometry), 0) + geometry)


def controls():
    base = packet(((2, 3), (1, 3), 2, 2))

    def change(word, value, payload=base):
        raw = bytearray(payload)
        struct.pack_into("<Q", raw, word * 8, value)
        return bytes(raw)

    rows = [("short-header-" + str(size), base[:size], 1, None)
            for size in (*range(32, 96, 8), 95)]
    rows += [("bad-magic", change(0, 0), 1, None),
             ("bad-version", change(1, 2), 1, None),
             ("bad-opcode", change(2, 2), 1, None),
             ("reserved-word6", change(6, 1), 1, None),
             ("reserved-word11", change(11, 1), 1, None),
             ("false-short-length", change(10, len(base) - 8), 1, None),
             ("false-long-length", change(10, len(base) + 8), 1, None),
             ("unaligned-size", base + b"x", 1, None)]
    for word, kind in ((7, "left-shape"), (8, "right-shape"), (9, "output-shape")):
        for value in (0, 88, 97, len(base) - 8, len(base), len(base) + 8, 1 << 63, MASK):
            rows.append((kind + "-invalid-" + str(value), change(word, value), 2, None))
    oversized = bytearray(base + bytes(4104 - len(base)))
    struct.pack_into("<Q", oversized, 80, len(oversized))
    rows.append(("excess-packet-capacity", bytes(oversized), 1, None))
    for capacity in (0, 1, 4, MASK):
        rows.append(("bad-output-word-capacity-" + str(capacity), change(5, capacity), 2, None))
    for offset in (104, 112, 136, 144):
        rows.append(("output-overlaps-input-" + str(offset), change(9, offset), 3, None))
    rows.append(("read-only-shapes-alias", change(8, 104), 0, (2, 3)))
    rows.append(("read-only-right-aliases-left-tail", change(4, 1, change(8, 112)), 0, (2, 3)))
    for word, value, label in ((3, 65, "left-rank65"), (4, 65, "right-rank65"),
                              (3, MASK, "left-rank-max"), (4, MASK, "right-rank-max")):
        raw = change(word, value, change(5, MASK, change(7, MASK, change(8, MASK, change(9, MASK)))))
        rows.append((label + "-refused-before-array-read-or-write", raw, 0, None))
    scalar = packet(((), (), 0, 0))
    scalar = change(7, 96, change(8, 96, change(9, 96, scalar)))
    rows.append(("all-empty-array-ranges-may-alias", scalar, 0, ()))
    rows.append(("empty-left-range-does-not-overlap", change(9, 104, packet(((), (2, 3), 0, 2))), 0, (2, 3)))
    rows.append(("empty-right-range-does-not-overlap", change(9, 136, packet(((2, 3), (), 2, 0))), 0, (2, 3)))
    rows.append(("output-only-touches-input-boundaries", change(9, 120), 0, (2, 3)))
    rows.append(("extra-output-capacity-remains-unchanged", change(5, 3), 0, (2, 3)))
    need(len(rows) == 61 and len({row[0] for row in rows}) == 61,
         "all61 distinct shape protocol controls")
    return rows


def expected_frame(body, status, shape):
    encoded = 0 if shape is None else len(shape) + 1
    response = struct.pack("<8s3Q", b"HNSHRS01", status, encoded, len(body))
    if status:
        need(shape is None, "protocol refusal has no output shape")
        return response
    echo = bytearray(body)
    if shape:
        output_at = struct.unpack_from("<Q", body, 72)[0]
        struct.pack_into("<" + "Q" * len(shape), echo, output_at, *shape)
    return response + bytes(echo)


def result_record(label, body, frame, status, shape, original):
    magic, actual_status, encoded, declared = struct.unpack_from("<8s3Q", frame)
    expected = 0 if shape is None else len(shape) + 1
    need((magic, actual_status, encoded, declared) == (b"HNSHRS01", status, expected, len(body)),
         "exact shape response header")
    need(frame == expected_frame(body, status, shape),
         "entire output image including every unchanged input and non-output byte")
    actual_shape = None
    if status == 0 and encoded:
        output_at = struct.unpack_from("<Q", body, 72)[0]
        actual_shape = struct.unpack_from("<" + "Q" * (encoded - 1), frame, 32 + output_at)
    record = dict(name=label, status=status, actual=encoded, expected=expected,
                  expected_shape=shape, actual_shape=actual_shape,
                  request_sha256=sha(body), response_sha256=sha(frame),
                  complete_memory_image_checked=(status == 0),
                  refusal_complete_image_unchanged=(status == 0 and shape is None))
    if original is not None:
        left, right, left_rank, right_rank = original
        record.update(left_shape=left, right_shape=right, left_rank=left_rank, right_rank=right_rank)
    return record


def frames(raw):
    at = 0
    result = []
    while at < len(raw):
        need(at + 16 <= len(raw), "truncated native response header")
        magic, size = struct.unpack_from("<8sQ", raw, at)
        at += 16
        need(magic == b"HTOWNS01" and 32 <= size <= 1048576,
             "invalid native response envelope")
        need(at + size <= len(raw), "truncated native response payload")
        result.append(raw[at:at + size])
        at += size
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--batch-size", type=int, default=512)
    args = parser.parse_args(argv)
    need(not sys.flags.optimize, "Python assertions must remain enabled")
    need(args.batch_size == 512, "fixed original batch size512")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    build_dir = args.build.resolve(strict=True)
    started = time.monotonic()
    qualifier_raw = Path(__file__).read_bytes()
    report = dict(schema="heptatorch.rankn-broadcast-shape-native-qualification.v1", status="STARTED",
                  batches=[], cases_passed=0, controls_passed=0, native_executed=False,
                  Torch_executed=False, full_descriptor_ownership_qualified=False,
                  Tensor_ABI_integrated=False, full_pytorch_rewrite_complete=False)

    def save():
        (out / "report.json").write_bytes(js(report))

    try:
        builder, builder_raw = module(NATIVE / "build.py", "native_broadcast_shape_builder")
        model, model_raw = module(MODEL, "original_broadcast_shape_arithmetic_cases", MODEL_SHA)
        build_raw = (build_dir / "build.json").read_bytes()
        build = json.loads(build_raw)
        need(build["status"] == "PASS_NATIVE_BUILD_ONLY", "successful native build required")
        parent = builder.read(builder.PARENT, builder.PARENT_SHA)
        shape = builder.read(NATIVE / "shape.hepta", builder.SHAPE_SHA)
        harness = builder.read(NATIVE / "harness.hepta", builder.HARNESS_SHA)
        source, bodies = builder.compose(parent, shape, harness)
        need(build["source_sha256"] == sha(source)
             and (build_dir / "module.hepta").read_bytes() == source
             and build["bodies"] == bodies, "current exact HIA source/build binding")
        executable = build_dir / build["native_basename"]
        image = builder.read(executable, build["native_sha256"])
        need(len(build["processes"]) == 2 and all(
            row["exit_code"] == 0 and row["stdout_EOF"] and row["stderr_EOF"]
            and row["stderr_bytes"] == 0 for row in build["processes"]),
            "completed native compiler and linker required")
        cases = model.build_cases()
        sequence_sha = sha(json.dumps(cases, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())
        need(sequence_sha == "807122cb9dce75ee409b1b75e9d83c5178866f02461d0541b1348ae7a37e5af5", "exact original119182 case sequence")
        need(len(cases) == 119182, "retain every original arithmetic case")
        jobs = [("case-" + str(index), packet(row), 0, model.reference(*row), row)
                for index, row in enumerate(cases)]
        edge_controls = controls()
        jobs += [(name, body, status, value, None) for name, body, status, value in edge_controls]
        report.update(cases=len(cases), controls=len(edge_controls), native_sha256=sha(image),
                      source_sha256=sha(source), shape_sha256=builder.SHAPE_SHA,
                      model_sha256=sha(model_raw), builder_sha256=sha(builder_raw),
                      harness_sha256=sha(harness), qualifier_sha256=sha(qualifier_raw),
                      build_report_sha256=sha(build_raw),
                      original_case_sequence_sha256=sequence_sha, original_cases_unchanged=True, exact_original_support_bodies=builder.SUPPORT)
        (out / "build.json").write_bytes(build_raw)
        (out / "module.hepta").write_bytes(source)
        (out / "original-model.py").write_bytes(model_raw)
        successful = refused = 0
        result_hash = hashlib.sha256()
        with (out / "results.jsonl").open("wb") as results:
            for batch_id, start in enumerate(range(0, len(jobs), args.batch_size)):
                batch = jobs[start:start + args.batch_size]
                request = b"".join(b"HTOWNR01" + struct.pack("<Q", len(job[1])) + job[1]
                                   for job in batch)
                name = "batch-" + str(batch_id).zfill(3)
                (out / (name + ".requests.bin.gz")).write_bytes(gzip.compress(request, mtime=0))
                tick = time.monotonic()
                try:
                    process = subprocess.run([str(executable)], input=request, capture_output=True,
                                             cwd=out, env={"PATH": ""}, timeout=120)
                except subprocess.TimeoutExpired as error:
                    (out / (name + ".responses.bin.gz")).write_bytes(gzip.compress(error.stdout or b"", mtime=0))
                    (out / (name + ".stderr")).write_bytes(error.stderr or b"")
                    report["batches"].append(dict(id=batch_id, timed_out=True,
                                                  stdout_EOF=False, stderr_EOF=False))
                    raise
                (out / (name + ".responses.bin.gz")).write_bytes(gzip.compress(process.stdout, mtime=0))
                (out / (name + ".stderr")).write_bytes(process.stderr)
                report["batches"].append(dict(id=batch_id, cases=len(batch), exit_code=process.returncode,
                    stdout_EOF=True, stderr_EOF=True, request_bytes=len(request), request_sha256=sha(request),
                    response_bytes=len(process.stdout), response_sha256=sha(process.stdout),
                    stderr_bytes=len(process.stderr), stderr_sha256=sha(process.stderr),
                    seconds=time.monotonic() - tick))
                save()
                need(process.returncode == 0 and not process.stderr, "native process failed: " + name)
                actual_frames = frames(process.stdout)
                need(len(actual_frames) == len(batch), "one complete reply required per original request")
                for job, frame in zip(batch, actual_frames):
                    label, body, wanted_status, wanted_shape, original = job
                    record = result_record(label, body, frame, wanted_status, wanted_shape, original)
                    if original is not None:
                        report["cases_passed"] += 1
                        successful += wanted_shape is not None
                        refused += wanted_shape is None
                    else:
                        report["controls_passed"] += 1
                    raw = (json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n").encode()
                    results.write(raw)
                    result_hash.update(raw)
                results.flush()
                report["native_executed"] = True
                save()
                if (batch_id + 1) % 10 == 0:
                    print(json.dumps(dict(native_cases_passed=report["cases_passed"])), flush=True)
        need(builder.read(executable) == image and builder.read(builder.PARENT) == parent
             and builder.read(NATIVE / "shape.hepta") == shape
             and builder.read(NATIVE / "harness.hepta") == harness and MODEL.read_bytes() == model_raw
             and builder.read(NATIVE / "build.py") == builder_raw
             and Path(__file__).read_bytes() == qualifier_raw,
             "source or executable input changed during qualification")
        need(report["cases_passed"] == 119182 and report["controls_passed"] == len(edge_controls),
             "every original case and protocol control required")
        report.update(status="PASS_EXACT_HIA_RANKN_CHECKED_BROADCAST_SHAPE_NATIVE", successful_shapes=successful,
                      shape_refusals=refused, results_sha256=result_hash.hexdigest(),
                      results_bytes=(out / "results.jsonl").stat().st_size,
                      all_source_and_image_inputs_unchanged=True, seconds=time.monotonic() - started)
        save()
        print(json.dumps({key: report[key] for key in ("status", "cases_passed", "controls_passed",
                                                     "successful_shapes", "shape_refusals",
                                                     "native_sha256", "seconds")}))
        return 0
    except Exception as error:
        report.update(status="FAIL", error_type=type(error).__name__, error=str(error),
                      seconds=time.monotonic() - started)
        save()
        print(json.dumps(dict(status="FAIL", error=str(error))), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
