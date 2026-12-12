#!/usr/bin/env python3
"""Independently decode retained native frames; execute no native code."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import struct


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
    if not 80 <= len(body) <= 4096 or len(body) % 8:
        return 1, 0
    fields = struct.unpack_from("<8s9Q", body)
    magic, version, output_rank, input_rank, index, available, out_at, in_at, stride_at, length = fields
    if magic != b"HNBRDC01" or version != 1 or length != len(body):
        return 1, 0
    if output_rank > 64 or input_rank > output_rank or available == 0:
        return 0, 0
    arrays = ((out_at, output_rank), (in_at, input_rank), (stride_at, input_rank))
    if any(offset < 80 or offset > len(body) or offset % 8 or count * 8 > len(body) - offset
           for offset, count in arrays):
        return 2, 0
    output_shape = struct.unpack_from("<" + "Q" * output_rank, body, out_at)
    input_shape = struct.unpack_from("<" + "Q" * input_rank, body, in_at)
    strides = struct.unpack_from("<" + "Q" * input_rank, body, stride_at)
    if index >= math.prod(output_shape):
        return 0, 0
    shift = output_rank - input_rank
    if any(size != 1 and size != output_shape[shift + axis]
           for axis, size in enumerate(input_shape)):
        return 0, 0
    # Compute unbounded suffix products and each coordinate directly. The HIA
    # instead traverses dimensions backward with checked quotient bounds.
    offset = sum(0 if size == 1 else
                 ((index // math.prod(output_shape[shift + axis + 1:])) % output_shape[shift + axis]) * strides[axis]
                 for axis, size in enumerate(input_shape))
    return 0, offset + 1 if offset < available else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    directory = args.directory.resolve(strict=True)
    report_raw = (directory / "report.json").read_bytes()
    report = json.loads(report_raw)
    need(report["status"] == "PASS_EXACT_HIA_RANKN_CHECKED_BROADCAST_ITERATOR_NATIVE", "complete native gate required")
    need(sha((directory / "build.json").read_bytes()) == report["build_report_sha256"], "build receipt changed")
    need(sha((directory / "module.hepta").read_bytes()) == report["source_sha256"], "compiled HIA changed")
    result_rows = (directory / "results.jsonl").read_bytes()
    need(len(result_rows) == report["results_bytes"] and sha(result_rows) == report["results_sha256"],
         "original individual result records changed")
    count = accepted = refused = bytes_read = 0
    for batch in report["batches"]:
        label = "batch-" + str(batch["id"]).zfill(3)
        requests = gzip.decompress((directory / (label + ".requests.bin.gz")).read_bytes())
        responses = gzip.decompress((directory / (label + ".responses.bin.gz")).read_bytes())
        need((len(requests), sha(requests)) == (batch["request_bytes"], batch["request_sha256"]), "request bytes changed")
        need((len(responses), sha(responses)) == (batch["response_bytes"], batch["response_sha256"]), "response bytes changed")
        stderr = (directory / (label + ".stderr")).read_bytes()
        need(not stderr and batch["stderr_bytes"] == 0 and sha(stderr) == batch["stderr_sha256"]
             and batch["exit_code"] == 0 and batch["stdout_EOF"] and batch["stderr_EOF"],
             "incomplete or failed native batch")
        before, after = split(requests, b"HTOWNR01"), split(responses, b"HTOWNS01")
        need(len(before) == len(after) == batch["cases"], "missing request/reply")
        for request, response in zip(before, after):
            need(len(response) >= 32, "missing result header")
            magic, status, actual, length = struct.unpack_from("<8s3Q", response)
            wanted_status, wanted = expected(request)
            need((magic, status, actual, length) == (b"HNBRES01", wanted_status, wanted, len(request)),
                 "independent arithmetic or packet result differs at " + str(count))
            need(response[32:] == request if status == 0 else len(response) == 32,
                 "complete readonly geometry differs")
            count += 1
            accepted += status == 0
            refused += status != 0
        bytes_read += len(requests) + len(responses) + len(stderr)
    need(count == report["cases"] + report["controls"] == 109119, "all109076 cases and43 controls required")
    result = dict(status="PASS_INDEPENDENT_RANKN_BROADCAST_NATIVE_FRAME_REPLAY", frames=count,
                  bytes_read=bytes_read, accepted_packets=accepted, rejected_packets=refused,
                  native_report_sha256=sha(report_raw), native_executed=False,
                  Tensor_ABI_qualification=False, full_pytorch_rewrite_complete=False)
    raw = (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()
    if args.output:
        with args.output.open("xb") as stream:
            stream.write(raw)
    print(raw.decode(), end="")


if __name__ == "__main__":
    main()
