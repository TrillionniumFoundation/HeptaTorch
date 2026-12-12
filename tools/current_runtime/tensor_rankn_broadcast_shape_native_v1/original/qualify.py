#!/usr/bin/env python3
"""Execute all original checked-iterator rows using real HIA machine code."""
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
MODEL_SHA = "b082aa924c08deb8da03ce00b835f30eb627850f16a95198400c4e49e9fc0934"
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
    oshape, ishape, strides, index, available, orank, irank = row
    geometry = struct.pack("<" + "Q" * (len(oshape) + len(ishape) + len(strides)),
                           *oshape, *ishape, *strides)
    return (struct.pack("<8s11Q", b"HNBRCST1", 1, 1, orank, irank, index, available,
                        96, 96 + len(oshape) * 8,
                        96 + (len(oshape) + len(ishape)) * 8,
                        96 + len(geometry), 0) + geometry)


def controls():
    base = packet(((2, 3), (1, 3), (100, 1), 4, 3, 2, 2))

    def change(word, value, payload=base):
        raw = bytearray(payload)
        struct.pack_into("<Q", raw, word * 8, value)
        return bytes(raw)

    rows = [("short-header-" + str(size), base[:size], 1, 0)
            for size in (*range(32, 96, 8), 95)]
    rows += [("bad-magic", change(0, 0), 1, 0),
             ("bad-version", change(1, 2), 1, 0),
             ("bad-opcode", change(2, 2), 1, 0),
             ("reserved-not-zero", change(11, 1), 1, 0),
             ("false-short-length", change(10, len(base) - 8), 1, 0),
             ("false-long-length", change(10, len(base) + 8), 1, 0),
             ("unaligned-size", base + b"x", 1, 0)]
    for word, kind in ((7, "output-shape"), (8, "input-shape"), (9, "input-strides")):
        for value in (0, 88, 97, len(base) - 8, len(base), len(base) + 8, 1 << 63, MASK):
            rows.append((kind + "-invalid-" + str(value), change(word, value), 2, 0))
    oversized = bytearray(base + bytes(4104 - len(base)))
    struct.pack_into("<Q", oversized, 80, len(oversized))
    rows.append(("excess-packet-capacity", bytes(oversized), 1, 0))
    rows.append(("output-input-shape-alias", change(8, 96, change(6, 102)), 0, 102))
    rows.append(("input-shape-stride-alias", change(9, 112, change(6, 4)), 0, 4))
    rows.append(("all-three-arrays-alias", change(9, 96, change(8, 96,
                 change(5, 5, change(6, 9)))), 0, 9))
    for word, value, label in ((3, 65, "output-rank65"), (3, MASK, "output-rank-max"),
                              (4, 3, "input-rank-excess"), (4, MASK, "input-rank-max"),
                              (6, 0, "zero-capacity")):
        raw = change(word, value, change(7, MASK, change(8, MASK, change(9, MASK))))
        rows.append((label + "-refused-before-array-read", raw, 0, 0))
    need(len(rows) == 49 and len({row[0] for row in rows}) == 49,
         "retain all49 distinct packet controls")
    return rows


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
    need(1 <= args.batch_size <= 2048, "batch size must be within 1..2048")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    build_dir = args.build.resolve(strict=True)
    started = time.monotonic()
    qualifier_raw = Path(__file__).read_bytes()
    report = dict(schema="heptatorch.rankn-broadcast-offset-native-qualification.v1", status="STARTED",
                  batches=[], cases_passed=0, controls_passed=0, native_executed=False,
                  Torch_executed=False, full_descriptor_ownership_qualified=False,
                  Tensor_ABI_integrated=False, full_pytorch_rewrite_complete=False)

    def save():
        (out / "report.json").write_bytes(js(report))

    try:
        builder, builder_raw = module(NATIVE / "build.py", "native_broadcast_offset_builder")
        model, model_raw = module(MODEL, "original_broadcast_offset_arithmetic_cases", MODEL_SHA)
        build_raw = (build_dir / "build.json").read_bytes()
        build = json.loads(build_raw)
        need(build["status"] == "PASS_NATIVE_BUILD_ONLY", "successful native build required")
        parent = builder.read(builder.PARENT, builder.PARENT_SHA)
        iterator = builder.read(NATIVE / "iterator.hepta", builder.ITERATOR_SHA)
        harness = builder.read(NATIVE / "harness.hepta", builder.HARNESS_SHA)
        source, bodies = builder.compose(parent, iterator, harness)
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
        need(len(cases) == 109076, "retain every original arithmetic case")
        jobs = [("case-" + str(index), packet(row), 0, model.reference(*row), row)
                for index, row in enumerate(cases)]
        edge_controls = controls()
        jobs += [(name, body, status, value, None) for name, body, status, value in edge_controls]
        report.update(cases=len(cases), controls=len(edge_controls), native_sha256=sha(image),
                      source_sha256=sha(source), iterator_sha256=builder.ITERATOR_SHA,
                      model_sha256=sha(model_raw), builder_sha256=sha(builder_raw),
                      harness_sha256=sha(harness), qualifier_sha256=sha(qualifier_raw),
                      build_report_sha256=sha(build_raw),
                      original_cases_unchanged=True, exact_original_support_bodies=builder.SUPPORT)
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
                    label, body, wanted_status, expected, original = job
                    magic, status, actual, request_bytes = struct.unpack_from("<8s3Q", frame)
                    need((magic, status, actual, request_bytes) == (b"HNBRRS01", wanted_status, expected, len(body)),
                         "native result differs: " + label + " " + repr((status, actual, expected)))
                    need(frame[32:] == body if status == 0 else len(frame) == 32,
                         "geometry changed or refusal exposed unvalidated bytes: " + label)
                    record = dict(name=label, status=status, actual=actual, expected=expected,
                                  request_sha256=sha(body), response_sha256=sha(frame),
                                  complete_geometry_unchanged=(status == 0))
                    if original is not None:
                        oshape, ishape, strides, index, available, orank, irank = original
                        record.update(output_shape=oshape, input_shape=ishape, strides=strides,
                                      output_rank=orank, input_rank=irank,
                                      logical_index=index, available_elements=available)
                        report["cases_passed"] += 1
                        successful += actual != 0
                        refused += actual == 0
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
             and builder.read(NATIVE / "iterator.hepta") == iterator
             and builder.read(NATIVE / "harness.hepta") == harness and MODEL.read_bytes() == model_raw
             and builder.read(NATIVE / "build.py") == builder_raw
             and Path(__file__).read_bytes() == qualifier_raw,
             "source or executable input changed during qualification")
        need(report["cases_passed"] == 109076 and report["controls_passed"] == len(edge_controls),
             "every original case and protocol control required")
        report.update(status="PASS_EXACT_HIA_RANKN_CHECKED_BROADCAST_ITERATOR_NATIVE", successful_offsets=successful,
                      iterator_refusals=refused, results_sha256=result_hash.hexdigest(),
                      results_bytes=(out / "results.jsonl").stat().st_size,
                      all_source_and_image_inputs_unchanged=True, seconds=time.monotonic() - started)
        save()
        print(json.dumps({key: report[key] for key in ("status", "cases_passed", "controls_passed",
                                                     "successful_offsets", "iterator_refusals",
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
