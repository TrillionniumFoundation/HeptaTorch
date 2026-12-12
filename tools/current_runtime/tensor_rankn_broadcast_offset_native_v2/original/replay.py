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
    if not 64 <= len(body) <= 4096 or len(body) % 8:
        return 1, 0
    magic, version, rank, index, available, shape_at, stride_at, length = struct.unpack_from("<8s7Q", body)
    if magic != b"HNRANK01" or version != 1 or length != len(body):
        return 1, 0
    if rank > 64:
        return 0, 0
    if any(offset < 64 or offset > len(body) or offset % 8 or rank * 8 > len(body) - offset
           for offset in (shape_at, stride_at)):
        return 2, 0
    shape = struct.unpack_from("<" + "Q" * rank, body, shape_at)
    strides = struct.unpack_from("<" + "Q" * rank, body, stride_at)
    if available == 0 or index >= math.prod(shape):
        return 0, 0
    # Unbounded suffix products differ from HIA's quotient/overflow-bound loop.
    offset = sum(((index // math.prod(shape[axis + 1:])) % shape[axis]) * strides[axis]
                 for axis in range(rank))
    return 0, offset + 1 if offset < available else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    directory = args.directory.resolve(strict=True)
    report_raw = (directory / "report.json").read_bytes()
    report = json.loads(report_raw)
    need(report["status"] == "PASS_EXACT_HIA_RANKN_CHECKED_ITERATOR_NATIVE", "complete native gate required")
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
            need((magic, status, actual, length) == (b"HNRRES01", wanted_status, wanted, len(request)),
                 "independent arithmetic or packet result differs at " + str(count))
            need(response[32:] == request if status == 0 else len(response) == 32,
                 "complete readonly geometry differs")
            count += 1
            accepted += status == 0
            refused += status != 0
        bytes_read += len(requests) + len(responses) + len(stderr)
    need(count == report["cases"] + report["controls"] == 42247, "all42218 cases and29 controls required")
    result = dict(status="PASS_INDEPENDENT_RANKN_NATIVE_FRAME_REPLAY", frames=count,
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
