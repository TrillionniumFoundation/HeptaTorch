#!/usr/bin/env python3
"""Observe arbitrary Hardtanh bound semantics in the locked CPU Torch wheel.

This is a design probe, not a native implementation or native qualification.
All input, bound and seed words and every resulting byte/error are retained.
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

PRODUCT = "63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def f64(word):
    return struct.unpack("<d", struct.pack("<Q", word))[0]

def w64(value):
    return struct.unpack("<Q", struct.pack("<d", value))[0]

def bound_cases():
    max32 = struct.unpack("<f", struct.pack("<I", 0x7f7fffff))[0]
    tie = 1.0 + 2.0 ** -24
    tiny_tie = 2.0 ** -150
    nan = f64(0x7ff8000000000042)
    cases = [
        ("default", -1.0, 1.0), ("relu6", 0.0, 6.0),
        ("reverse", 2.0, -1.0), ("equal", 1.0, 1.0),
        ("zeros-negative-positive", -0.0, 0.0), ("zeros-positive-negative", 0.0, -0.0),
        ("unbounded", -math.inf, math.inf), ("positive-inf-equal", math.inf, math.inf),
        ("negative-inf-equal", -math.inf, -math.inf), ("reverse-infinities", math.inf, -math.inf),
        ("negative-inf-finite", -math.inf, 1.0), ("finite-positive-inf", -1.0, math.inf),
        ("min-qnan", nan, 1.0), ("max-qnan", -1.0, nan),
        ("both-qnan", nan, f64(0xfff800000000abcd)),
        ("min-snan", f64(0x7ff0000000000042), 1.0),
        ("max-negative-snan", -1.0, f64(0xfff00000000000ef)),
        ("min-qnan-max-overflow", nan, 1e300),
        ("min-overflow-max-qnan", -1e300, nan),
        ("exact-f32-limits", -max32, max32),
        ("lower-barely-overflow", math.nextafter(-max32, -math.inf), max32),
        ("upper-barely-overflow", -max32, math.nextafter(max32, math.inf)),
        ("lower-large-overflow", -1e300, 1.0), ("upper-large-overflow", -1.0, 1e300),
        ("reverse-overflow", 1e300, -1e300),
        ("lower-tie", tie, 2.0), ("lower-before-tie", math.nextafter(tie, -math.inf), 2.0),
        ("lower-after-tie", math.nextafter(tie, math.inf), 2.0),
        ("upper-tie", 0.0, tie), ("upper-before-tie", 0.0, math.nextafter(tie, -math.inf)),
        ("upper-after-tie", 0.0, math.nextafter(tie, math.inf)),
        ("negative-tie", -2.0, -tie), ("negative-before-tie", -2.0, math.nextafter(-tie, -math.inf)),
        ("negative-after-tie", -2.0, math.nextafter(-tie, math.inf)),
        ("positive-subnormal-tie", tiny_tie, 1.0),
        ("positive-subnormal-before-tie", math.nextafter(tiny_tie, 0.0), 1.0),
        ("positive-subnormal-after-tie", math.nextafter(tiny_tie, math.inf), 1.0),
        ("negative-subnormal-tie", -1.0, -tiny_tie),
        ("tiny-signed-bounds", -1e-300, 1e-300),
        ("reversed-rounded-equal", math.nextafter(tie, -math.inf), 1.0),
    ]
    return [(name, w64(lo), w64(hi)) for name, lo, hi in cases]

def observe(args):
    args.output.mkdir(parents=True, exist_ok=False)
    helper = args.repository / "tools/current_runtime/opt_in_integral_prod/qualify.py"
    assert sha(helper.read_bytes()) == PRODUCT
    spec = importlib.util.spec_from_file_location("parameterized_hardtanh_original_oracle", helper)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    oracle = args.output / "oracle"
    oracle.mkdir()
    _, checks = module.observe(args.repository, oracle, args.install_report, [])
    assert len(checks) == 11 and all(value is True for value in checks.values())
    import torch
    import torch.nn.functional as F
    assert torch.__version__ == "2.15.0+cpu"
    assert torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
    assert torch.get_num_threads() == 1
    assert torch.backends.cpu.get_cpu_capability() == "AVX2"
    mixed = [
        0xff800000, 0xff7fffff, 0xc0000000, 0xbf800001,
        0xbf800000, 0xbf7fffff, 0x80000001, 0x80000000,
        0x00000000, 0x00000001, 0x3f7fffff, 0x3f800000,
        0x3f800001, 0x40000000, 0x40c00000, 0x7f7fffff,
        0x7f800000, 0x7fc00042, 0xffc000ef, 0x7f800001,
        0xff8000ab, 0x00000002, 0x80000002, 0x3f000000,
        0xbf000000, 0x00800000, 0x80800000, 0x007fffff,
        0x807fffff, 0x40400000, 0xc0400000, 0x3f800002,
    ]
    incoming = [0x3f800000, 0x80000000, 0x7f800042, 0x00000000,
                0xff8000ef, 0xbf800000, 0x7fc00042, 0xffc000ef]
    rows = []
    for label, lower, upper in bound_cases():
        for length in (0, 1, 8, 15, 16, 17, 31, 32, 33):
            for family in ("mixed", "all-snan"):
                words = [mixed[i % len(mixed)] if family == "mixed" else (0x7f800001 if i % 2 == 0 else 0xff800042)
                         for i in range(length)]
                seed_words = [incoming[i % len(incoming)] for i in range(length)]
                raw = struct.pack("<" + "I" * length, *words)
                seed_raw = struct.pack("<" + "I" * length, *seed_words)
                if length:
                    x = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_(True)
                    seed = torch.frombuffer(bytearray(seed_raw), dtype=torch.float32)
                else:
                    x = torch.empty((0,), dtype=torch.float32, requires_grad=True)
                    seed = torch.empty((0,), dtype=torch.float32)
                row = {"name": f"{label}-{length}-{family}", "bounds": label,
                       "lower_f64": f"{lower:016x}", "upper_f64": f"{upper:016x}",
                       "length": length, "family": family,
                       "input_hex": raw.hex(), "seed_hex": seed_raw.hex()}
                try:
                    y = F.hardtanh(x, min_val=f64(lower), max_val=f64(upper))
                    row.update(forward_status="SUCCESS", output_hex=bytes(y.untyped_storage()).hex(),
                               shape=list(y.shape), strides=list(y.stride()), version=y._version)
                    try:
                        y.backward(seed)
                        row.update(backward_status="SUCCESS", gradient_hex=bytes(x.grad.untyped_storage()).hex())
                    except Exception as exc:
                        row.update(backward_status="ERROR", backward_error_type=type(exc).__name__, backward_error=str(exc))
                except Exception as exc:
                    row.update(forward_status="ERROR", forward_error_type=type(exc).__name__, forward_error=str(exc))
                assert bytes(x.untyped_storage()) == raw and x._version == 0
                assert bytes(seed.untyped_storage()) == seed_raw
                rows.append(row)
    report = {"schema": "heptatorch.parameterized-hardtanh-bound-probe.v1",
              "status": "OBSERVED_NOT_NATIVE_QUALIFICATION",
              "native_executed": False, "pytorch_executed": True,
              "bounds": len(bound_cases()), "cases": len(rows), "oracle_checks": checks,
              "source_sha256": sha(Path(__file__).read_bytes()),
              "torch": torch.__version__, "torch_git": torch.version.git_version,
              "torch_cpu": torch.backends.cpu.get_cpu_capability(), "torch_threads": torch.get_num_threads(),
              "rows": rows, "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    summary = []
    for label, _, _ in bound_cases():
        selected = [row for row in rows if row["bounds"] == label]
        summary.append({"bounds": label, "cases": len(selected),
                        "forward_errors": sum(row["forward_status"] == "ERROR" for row in selected),
                        "backward_errors": sum(row.get("backward_status") == "ERROR" for row in selected)})
    print(json.dumps({"status": report["status"], "cases": len(rows), "summary": summary}, sort_keys=True))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "install-report", "output", "oracle-lock"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    arguments = parser.parse_args()
    assert not sys.flags.optimize
    with arguments.oracle_lock.open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        observe(arguments)
