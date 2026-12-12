#!/usr/bin/env python3
"""Independently decode retained native frames; execute no native code."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import struct
import io, stat, sys, types


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def split(raw, magic):
    result = []
    at = 0
    while at < len(raw):
        need(len(raw) - at >= 16, "truncated frame header")
        found, size = struct.unpack_from("<8sQ", raw, at)
        at += 16
        need(found == magic and size <= 1048576 and size <= len(raw) - at, "bad frame envelope")
        result.append(raw[at:at + size])
        at += size
    return result


def expected(body):
    if not 96 <= len(body) <= 4096 or len(body) % 8:
        return 1, 0
    (magic, version, opcode, orank, irank, index, available,
     oshape_at, ishape_at, stride_at, length, reserved) = struct.unpack_from("<8s11Q", body)
    if (magic != b"HNBRCST1" or version != 1 or opcode != 1
            or length != len(body) or reserved != 0):
        return 1, 0
    if orank > 64 or irank > orank or available == 0:
        return 0, 0
    if any(offset < 96 or offset > len(body) or offset % 8 or rank * 8 > len(body) - offset
           for offset, rank in ((oshape_at, orank), (ishape_at, irank), (stride_at, irank))):
        return 2, 0
    output_shape = struct.unpack_from("<" + "Q" * orank, body, oshape_at)
    input_shape = struct.unpack_from("<" + "Q" * irank, body, ishape_at)
    strides = struct.unpack_from("<" + "Q" * irank, body, stride_at)
    if index >= math.prod(output_shape):
        return 0, 0
    shift = orank - irank
    if any(size != 1 and size != output_shape[shift + axis]
           for axis, size in enumerate(input_shape)):
        return 0, 0
    # Arbitrary precision suffix products; no HIA quotient/bound-loop implementation.
    offset = sum((0 if size == 1 else
                  (index // math.prod(output_shape[shift + axis + 1:])) % size)
                 * strides[axis] for axis, size in enumerate(input_shape))
    return 0, offset + 1 if offset < available else 0


PINNED = {
    "native_report": "23c7ecaaebbba286264007bfbaeb201abd6631074f6ec4ef316fb85b12dfdd13",
    "build_report": "a0890fbddb7eb0b22b9a6b8156b9a9d9909b0b49f5e35351a2ae1ac4c0103a78",
    "source_sha256": "4a145f5765ff99cb444829511072bffd11f3fedcf1142d6cf7aa361cf3365dab",
    "native_sha256": "5c8fe69023fb745e6ee63701a4058d654257253146dad6293770e2f8e78e4d19",
    "iterator_sha256": "04047061b832daac0ba0f048d0204bc2e14b5da23ed850de8acef011926b2aaa",
    "model_sha256": "b082aa924c08deb8da03ce00b835f30eb627850f16a95198400c4e49e9fc0934",
    "builder_sha256": "58989c36de02268921d1a598ceaee1ca21854241ac3c9883e48ffcaa2ee6b399",
    "harness_sha256": "aa32d7fac8f555d1521e217aa85d4550653f4a33866bb17b28d4b9e147bcc20b",
    "qualifier_sha256": "14e1deb1e6d0af95fdf1c68f27cd8446aa631b926520b3425624ae049802aa76",
}
NATIVE = Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_broadcast_offset_native_v2")
CASE_SHA = "f118d0386d42b88d655d312c9226851a0e8d936d0c1642be93959570b08f32aa"
EXPECTED_BODY_SHA = "5fe1e2bd8d8d0353b00fbba2fd4e2292f2e5d338d0546d3843431224e4623a28"
WATCH = {}


def js(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def read_stable(path, pin=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular single-link input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and len(raw) == before.st_size, "stable complete input")
    need(pin is None or sha(raw) == pin, "fixed input digest: " + str(path))
    value = (raw, stat.S_IMODE(before.st_mode))
    need(str(path) not in WATCH or WATCH[str(path)] == value, "input changed: " + str(path))
    WATCH[str(path)] = value
    return raw


def module(path, name, pin):
    raw = read_stable(path, pin)
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def canonical_packet(row):
    output_shape, input_shape, strides, index, available, output_rank, input_rank = row
    words = tuple(output_shape) + tuple(input_shape) + tuple(strides)
    positions = (96, 96 + 8 * len(output_shape), 96 + 8 * (len(output_shape) + len(input_shape)))
    header = (1, 1, output_rank, input_rank, index, available, *positions, 96 + 8 * len(words), 0)
    return struct.pack("<8s11Q", b"HNBRCST1", *header) + struct.pack("<" + "Q" * len(words), *words)


def check_row(job, request, response, result_line):
    label, frozen_request, original, frozen_status, frozen_result = job
    need(request == frozen_request, "request differs from original sequence: " + label)
    need(len(response) >= 32, "missing response header")
    magic, status, actual, length = struct.unpack_from("<8s3Q", response)
    wanted_status, wanted = expected(request)
    need((magic, status, actual, length) == (b"HNBRRS01", wanted_status, wanted, len(request)),
         "independent response value or packet result: " + label)
    need(status == frozen_status and (frozen_result is None or actual == frozen_result),
         "fixed protocol control result: " + label)
    need(response[32:] == request if status == 0 else len(response) == 32,
         "entire readonly echo or error response: " + label)
    record = dict(name=label, status=status, actual=actual, expected=wanted,
                  request_sha256=sha(request), response_sha256=sha(response),
                  complete_geometry_unchanged=(status == 0))
    if original is not None:
        output_shape, input_shape, strides, index, available, output_rank, input_rank = original
        record.update(output_shape=output_shape, input_shape=input_shape, strides=strides,
                      output_rank=output_rank, input_rank=input_rank,
                      logical_index=index, available_elements=available)
    wanted_line = (json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n").encode()
    need(result_line == wanted_line, "entire original result row: " + label)
    return status, actual


def decompress(path, length, digest, maximum):
    need(type(length) is int and 0 <= length <= maximum, "bounded complete raw stream")
    raw = read_stable(path)
    with gzip.GzipFile(fileobj=io.BytesIO(raw)) as stream:
        body = stream.read(length + 1)
        need(len(body) == length and sha(body) == digest and stream.read(1) == b"",
             "complete retained compressed stream")
    return body


def negative_controls(first, second):
    job, request, response, line = first
    def changed_row(key, value):
        row = json.loads(line)
        row[key] = value
        return (json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode()
    echoed = bytearray(response)
    echoed[-1] ^= 1
    length = bytearray(response)
    struct.pack_into("<Q", length, 24, len(request) + 8)
    status = bytearray(response)
    struct.pack_into("<Q", status, 8, 1)
    cases = [
        ("duplicate-first-at-second-position", second[0], request, response, line),
        ("swap-second-into-first-position", job, second[1], second[2], second[3]),
        ("changed-result-name", job, request, response, changed_row("name", "case-replaced")),
        ("changed-result-expected", job, request, response, changed_row("expected", 99)),
        ("changed-result-actual", job, request, response, changed_row("actual", 99)),
        ("changed-request-digest", job, request, response, changed_row("request_sha256", "0" * 64)),
        ("changed-response-digest", job, request, response, changed_row("response_sha256", "0" * 64)),
        ("missing-result-row", job, request, response, b""),
        ("changed-readonly-echo", job, request, bytes(echoed), line),
        ("changed-response-request-length", job, request, bytes(length), line),
        ("extra-response-word", job, request, response + bytes(8), line),
        ("changed-packet-status", job, request, bytes(status), line),
    ]
    evidence = []
    for label, wanted, req, res, row in cases:
        try:
            check_row(wanted, req, res, row)
        except ValueError as error:
            evidence.append(dict(name=label, expected_label=wanted[0], error=str(error),
                                 request_hex=req.hex(), response_hex=res.hex(),
                                 result_line=row.decode()))
        else:
            raise ValueError("pure reader accepted altered retained evidence: " + label)
    need(len(evidence) == 12, "all12 replay integrity refusals")
    return evidence


def main():
    parser = argparse.ArgumentParser(description="Replay every fixed broadcast case, record and frame in its original order.")
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "original isolated standard-library Python")
    directory = args.directory.resolve(strict=True)
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    def write(name, raw):
        with (out / name).open("xb") as stream:
            stream.write(raw)
        (out / name).chmod(0o600)
    try:
        self_raw = read_stable(__file__)
        self_text = self_raw.decode()
        original_expected = self_text[self_text.index("def expected(body):"):self_text.index("PINNED =")]
        need(sha(original_expected.encode()) == EXPECTED_BODY_SHA, "independent arithmetic function unchanged")
        model = module(NATIVE / "model.py", "fixed_broadcast_original_cases", PINNED["model_sha256"])
        producer = module(NATIVE / "qualify.py", "fixed_broadcast_original_controls", PINNED["qualifier_sha256"])
        for filename, key in (("build.py", "builder_sha256"), ("harness.hepta", "harness_sha256"),
                              ("iterator.hepta", "iterator_sha256")):
            read_stable(NATIVE / filename, PINNED[key])
        report_raw = read_stable(directory / "report.json", PINNED["native_report"])
        report = json.loads(report_raw)
        need(report["status"] == "PASS_EXACT_HIA_RANKN_CHECKED_BROADCAST_ITERATOR_NATIVE"
             and report["native_executed"] is True and report["original_cases_unchanged"] is True
             and report["all_source_and_image_inputs_unchanged"] is True,
             "complete successful native qualification required")
        for key in ("source_sha256", "native_sha256", "iterator_sha256", "model_sha256",
                    "builder_sha256", "harness_sha256", "qualifier_sha256"):
            need(report[key] == PINNED[key], "complete native input identity: " + key)
        need(report["build_report_sha256"] == PINNED["build_report"], "actual cold build identity")
        build = json.loads(read_stable(directory / "build.json", PINNED["build_report"]))
        read_stable(directory / "module.hepta", PINNED["source_sha256"])
        read_stable(directory / "original-model.py", PINNED["model_sha256"])
        read_stable(directory.parent / "native-build-v2" / build["native_basename"], PINNED["native_sha256"])
        need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["all_inputs_unchanged"] is True
             and len(build["processes"]) == 2 and all(
                 row["exit_code"] == 0 and row["stdout_EOF"] and row["stderr_EOF"]
                 and row["stderr_bytes"] == 0 for row in build["processes"]),
             "complete compile and link records")
        cases = model.build_cases()
        need(len(cases) == 109076 and sha(js(cases)) == CASE_SHA, "all original tuples in their original order")
        jobs = [("case-" + str(index), canonical_packet(row), row, 0, None)
                for index, row in enumerate(cases)]
        controls = producer.controls()
        need(len(controls) == 49 and len({row[0] for row in controls}) == 49, "all49 unique frozen controls")
        jobs.extend((name, body, None, status, value) for name, body, status, value in controls)
        need(len(jobs) == 109125 and report["cases"] == report["cases_passed"] == 109076
             and report["controls"] == report["controls_passed"] == 49
             and len(report["batches"]) == 214, "complete fixed denominator")
        result_rows = read_stable(directory / "results.jsonl", report["results_sha256"])
        need(len(result_rows) == report["results_bytes"], "complete original result file")
        result_stream = io.BytesIO(result_rows)
        count = accepted = refused = case_success = case_refused = controls_seen = bytes_read = 0
        first_two = []
        for index, batch in enumerate(report["batches"]):
            target = jobs[index * 512:(index + 1) * 512]
            need(batch["id"] == index and batch["cases"] == len(target) and 0 < len(target) <= 512,
                 "every original batch in its original position")
            label = "batch-" + str(index).zfill(3)
            requests = decompress(directory / (label + ".requests.bin.gz"), batch["request_bytes"],
                                  batch["request_sha256"], len(target) * (4096 + 16))
            responses = decompress(directory / (label + ".responses.bin.gz"), batch["response_bytes"],
                                   batch["response_sha256"], len(target) * (4096 + 48))
            stderr = read_stable(directory / (label + ".stderr"), batch["stderr_sha256"])
            need(not stderr and batch["stderr_bytes"] == 0 and batch["exit_code"] == 0
                 and batch["stdout_EOF"] is True and batch["stderr_EOF"] is True,
                 "complete successful native child streams")
            before, after = split(requests, b"HTOWNR01"), split(responses, b"HTOWNS01")
            need(len(before) == len(after) == len(target), "complete batch request/reply cardinality")
            for job, request, response in zip(target, before, after):
                line = result_stream.readline()
                status, actual = check_row(job, request, response, line)
                if len(first_two) < 2:
                    first_two.append((job, request, response, line))
                count += 1
                accepted += status == 0
                refused += status != 0
                if job[2] is None:
                    controls_seen += 1
                else:
                    case_success += actual != 0
                    case_refused += actual == 0
            bytes_read += len(requests) + len(responses) + len(stderr)
        need(count == len(jobs) == 109125 and controls_seen == 49 and not result_stream.read(),
             "every original frame and result row consumed exactly once")
        need(case_success == report["successful_offsets"] == 16839
             and case_refused == report["iterator_refusals"] == 92237,
             "original success/refusal denominator retained")
        evidence = negative_controls(*first_two)
        write("negative-controls.json", js(evidence))
        for path, (raw, mode) in list(WATCH.items()):
            need(read_stable(path) == raw and WATCH[path][1] == mode, "all inputs unchanged through pure replay")
        inventory = {path: dict(bytes=len(raw), sha256=sha(raw), mode=mode)
                     for path, (raw, mode) in WATCH.items()}
        write("input-inventory.json", js(inventory))
        write("complete-reader.py", self_raw)
        result = dict(status="PASS_BROADCAST_OFFSET_COMPLETE_FIXED_CASE_REPLAY_V3", frames=count,
                      original_cases=109076, original_protocol_controls=49, original_batches=214,
                      successful_offsets=case_success, iterator_refusals=case_refused,
                      accepted_packets=accepted, rejected_packets=refused, raw_stream_bytes_read=bytes_read,
                      every_fixed_request_byte_bound=True, every_result_line_byte_bound=True,
                      original_order_and_complete_denominator_bound=True,
                      independent_arithmetic_unchanged_sha256=EXPECTED_BODY_SHA,
                      original_case_sequence_sha256=CASE_SHA, replay_integrity_negative_controls=len(evidence),
                      native_report_sha256=PINNED["native_report"], native_source_sha256=PINNED["source_sha256"],
                      native_image_sha256=PINNED["native_sha256"], native_job_id="1a2687159c8-10ced-c102",
                      results_sha256=sha(result_rows), reader_sha256=sha(self_raw),
                      all_input_bytes_and_modes_unchanged=True, native_executed=False, Torch_executed=False,
                      Tensor_ABI_qualification=False, full_pytorch_rewrite_complete=False)
        raw = js(result)
        write("report.json", raw)
        print(raw.decode(), end="", flush=True)
    except Exception as error:
        write("failure.json", js(dict(error=str(error),type=type(error).__name__)))
        raise


if __name__ == "__main__":
    main()
