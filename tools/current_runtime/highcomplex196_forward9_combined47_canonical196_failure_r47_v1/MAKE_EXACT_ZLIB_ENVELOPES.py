#!/usr/bin/env python3
"""Preserve complete original bytes in bounded, lossless zlib/base64 envelopes."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import stat
import sys
import time
import zlib


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def read_regular(row):
    fd = os.open(row["path"], os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single regular input")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read()
        after = os.fstat(fd)
        require((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns)
                == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
                "unchanged complete read")
        require(pin(raw) == {k: row[k] for k in ("bytes", "sha256")}, "complete input pin")
        return raw
    finally:
        os.close(fd)


def exact_inflate(data):
    d = zlib.decompressobj()
    raw = d.decompress(data) + d.flush()
    require(d.eof and not d.unused_data and not d.unconsumed_tail, "one complete zlib stream")
    return raw


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--request", type=Path, required=True)
    args = p.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (536870912, 536870912))
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    signal.alarm(60)
    start = time.monotonic()
    request_raw = args.request.read_bytes()
    q = json.loads(request_raw)
    require(read_regular(q["controller"]) == Path(__file__).read_bytes(), "pinned executing controller")
    require(1 <= len(q["inputs"]) <= 6 and sum(x["bytes"] for x in q["inputs"]) <= 33554432,
            "bounded exact file population")
    require(len({x["name"] for x in q["inputs"]}) == len(q["inputs"]), "unique output names")
    for x in q["inputs"]:
        require(Path(x["name"]).name == x["name"] and x["bytes"] <= 16777216, "bounded basename")
    def audit(event, arguments):
        if event in ("subprocess.Popen", "os.system", "os.fork", "os.forkpty") or event.startswith(("socket.connect", "os.exec", "os.spawn")):
            raise RuntimeError("no process or network")
    sys.addaudithook(audit)
    out = Path(q["output"])
    out.mkdir(parents=True, exist_ok=False)
    def put(name, raw):
        target = out / name
        with target.open("xb") as f:
            f.write(raw)
        require(target.read_bytes() == raw, "whole output readback")
        return {"path": str(target), **pin(raw)}
    put("REQUEST.json", request_raw)
    records = []
    for row in q["inputs"]:
        raw = read_regular(row)
        packed = zlib.compress(raw, 9)
        require(exact_inflate(packed) == raw, "whole original byte roundtrip")
        encoded = base64.b64encode(packed).decode("ascii")
        envelope = {
            "schema": "r47.exact-raw-zlib-base64-envelope.v1",
            "encoding": "zlib+base64",
            "source": row,
            "uncompressed": pin(raw),
            "compressed": pin(packed),
            "data_base64": encoded
        }
        envelope_raw = (json.dumps(envelope, ensure_ascii=True, sort_keys=True, indent=2) + "\n").encode("ascii")
        if row["name"] == "REPORT.json":
            require(len(envelope_raw) <= 950000, "complete report publication bound")
        envelope_pin = put(row["name"] + ".zlib_base64.json", envelope_raw)
        recovered = json.loads(Path(envelope_pin["path"]).read_bytes())
        decoded = base64.b64decode(recovered["data_base64"], validate=True)
        require(pin(decoded) == recovered["compressed"] and decoded == packed, "whole compressed payload")
        recovered_raw = exact_inflate(decoded)
        require(pin(recovered_raw) == recovered["uncompressed"] and recovered_raw == raw,
                "whole final envelope original bytes")
        require(read_regular(row) == raw, "source unchanged after transport")
        records.append({"source": row, "compressed": pin(packed), "envelope": envelope_pin,
                        "decompressed": pin(recovered_raw), "complete_roundtrip_equal": True,
                        "source_unchanged": True, "original_json_reserialized": False})
    report = {
        "schema": "r47.exact-raw-zlib-base64-transport-readback.v1",
        "status": "PASS_EXACT_ZLIB_BASE64_TRANSPORT",
        "controller": q["controller"],
        "request": {"path": str(args.request), **pin(request_raw)},
        "inputs": len(records), "files": records,
        "elapsed_seconds": time.monotonic() - start,
        "resource": {"wall_limit_seconds": 60, "cpu_limit_seconds": 30, "address_space_limit_bytes": 536870912},
        "complete_SOURCE_admission": None, "full3043_qualification": False
    }
    report_pin = put("REPORT.json", (json.dumps(report, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps({"status": report["status"], "report": report_pin, "files": records}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
