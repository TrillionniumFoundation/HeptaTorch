#!/usr/bin/env python3
"""Observe raw binary64 LeakyReLU slope semantics in the locked CPU Torch wheel.

This design probe performs no native HeptaTorch execution or qualification.
Every input, seed, slope word, resulting byte and exception is recorded.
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
SHAPES = ((), (0,), (1,), (7,), (8,), (15,), (16,), (17,),
          (31,), (32,), (33,), (37,), (2, 16), (2, 17))

def sha(data):
    return hashlib.sha256(data).hexdigest()

def f64(word):
    return struct.unpack("<d", struct.pack("<Q", word))[0]

def w64(value):
    return struct.unpack("<Q", struct.pack("<d", value))[0]

def slope_cases():
    max32 = struct.unpack("<f", struct.pack("<I", 0x7f7fffff))[0]
    tie = 1.0 + 2.0 ** -24
    tiny_tie = 2.0 ** -150
    values = [
        ("default", 0.01), ("positive-zero", 0.0), ("negative-zero", -0.0),
        ("positive-one", 1.0), ("negative-one", -1.0),
        ("positive-half", 0.5), ("negative-half", -0.5),
        ("positive-quarter", 0.25), ("negative-quarter", -0.25),
        ("positive-two", 2.0), ("negative-two", -2.0),
        ("positive-f32-max", max32), ("negative-f32-max", -max32),
        ("positive-f32-min-normal", 2.0 ** -126), ("negative-f32-min-normal", -2.0 ** -126),
        ("positive-f32-min-subnormal", 2.0 ** -149), ("negative-f32-min-subnormal", -2.0 ** -149),
        ("positive-tiny", 1e-300), ("negative-tiny", -1e-300),
        ("positive-tie", tie), ("positive-before-tie", math.nextafter(tie, -math.inf)),
        ("positive-after-tie", math.nextafter(tie, math.inf)),
        ("negative-tie", -tie), ("negative-before-tie", math.nextafter(-tie, -math.inf)),
        ("negative-after-tie", math.nextafter(-tie, math.inf)),
        ("positive-subnormal-tie", tiny_tie),
        ("positive-subnormal-before-tie", math.nextafter(tiny_tie, 0.0)),
        ("positive-subnormal-after-tie", math.nextafter(tiny_tie, math.inf)),
        ("negative-subnormal-tie", -tiny_tie),
        ("negative-subnormal-before-tie", math.nextafter(-tiny_tie, -math.inf)),
        ("negative-subnormal-after-tie", math.nextafter(-tiny_tie, 0.0)),
        ("positive-barely-overflow", math.nextafter(max32, math.inf)),
        ("negative-barely-overflow", math.nextafter(-max32, -math.inf)),
        ("positive-large-overflow", 1e300), ("negative-large-overflow", -1e300),
        ("positive-inf", math.inf), ("negative-inf", -math.inf),
        ("positive-qnan-small", f64(0x7ff8000000000001)),
        ("positive-qnan-payload", f64(0x7ff8deadbeef0042)),
        ("negative-qnan-payload", f64(0xfff8badc0ffe00ef)),
        ("positive-snan-small", f64(0x7ff0000000000001)),
        ("positive-snan-payload", f64(0x7ff123456789abcd)),
        ("negative-snan-payload", f64(0xfff123456789abcd)),
        ("reference-shaped-word", f64(0x00000000fe000001)),
        ("negative-default", -0.01),
        ("positive-f64-max-overflow", sys.float_info.max),
        ("negative-f64-max-overflow", -sys.float_info.max),
        ("negative-qnan-small", f64(0xfff8000000000001)),
    ]
    assert len(values) == 48 and len({name for name, _ in values}) == 48
    return [(name, w64(value)) for name, value in values]

def patterns():
    mixed = (
        0, 0x80000000, 1, 0x80000001, 0x007fffff, 0x807fffff,
        0x00800000, 0x80800000, 0x3e800000, 0xbe800000,
        0x3f7fffff, 0xbf7fffff, 0x3f800000, 0xbf800000,
        0x3f800001, 0xbf800001, 0x40000000, 0xc0000000,
        0x7f7fffff, 0xff7fffff, 0x7f800000, 0xff800000,
        0x7f800001, 0xff800042, 0x7fc00042, 0xffc000ef,
        0x7fbfffff, 0xffbfffff, 0x7fffffff, 0xffffffff,
        0x3f000000, 0xbf000000)
    positive = (1, 0x007fffff, 0x00800000, 0x3e800000, 0x3f800000, 0x7f7fffff, 0x7f800000)
    return {
        "mixed": mixed,
        "positive": positive,
        "negative": tuple(word | 0x80000000 for word in positive),
        "signed-zero": (0, 0x80000000),
        "signalling-nan": (0x7f800001, 0xff800042, 0x7fbfffff, 0xffbfffff),
        "quiet-nan": (0x7fc00042, 0xffc000ef, 0x7fffffff, 0xffffffff),
    }

def observe(args):
    args.output.mkdir(parents=True, exist_ok=False)
    helper = args.repository / "tools/current_runtime/opt_in_integral_prod/qualify.py"
    assert sha(helper.read_bytes()) == PRODUCT
    spec = importlib.util.spec_from_file_location("leaky_binary64_probe_oracle", helper)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    oracle_dir = args.output / "oracle"
    oracle_dir.mkdir()
    _, checks = module.observe(args.repository, oracle_dir, args.install_report, [])
    assert len(checks) == 11 and all(value is True for value in checks.values())
    import torch
    assert torch.__version__ == "2.15.0+cpu"
    assert torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
    assert torch.get_num_threads() == 1 and torch.backends.cpu.get_cpu_capability() == "AVX2"
    seeds = (0, 0x80000000, 0x3f800000, 0xbf800000, 0x7f800000, 0xff800000,
             0x7f800042, 0xff8000ef, 0x7fc00042, 0xffc000ef, 1, 0x80000001)
    rows = []
    for label, alpha in slope_cases():
        for shape in SHAPES:
            n = math.prod(shape)
            for family, pattern in patterns().items():
                if n == 0 and family != "mixed":
                    continue
                raw = struct.pack("<" + "I" * n, *(pattern[i % len(pattern)] for i in range(n)))
                seed = struct.pack("<" + "I" * n, *(seeds[i % len(seeds)] for i in range(n)))
                px = (torch.frombuffer(bytearray(raw), dtype=torch.float32).reshape(shape) if raw
                      else torch.empty(shape, dtype=torch.float32)).requires_grad_()
                pg = (torch.frombuffer(bytearray(seed), dtype=torch.float32).reshape(shape) if seed
                      else torch.empty(shape, dtype=torch.float32))
                row = {"name": f"{label}-{shape}-{family}", "slope": label,
                       "alpha_binary64": f"{alpha:016x}", "shape": list(shape), "family": family,
                       "input_hex": raw.hex(), "seed_hex": seed.hex()}
                try:
                    py = torch.nn.functional.leaky_relu(px, negative_slope=f64(alpha))
                    row.update(forward_status="SUCCESS", output_hex=bytes(py.untyped_storage()).hex(),
                               output_shape=list(py.shape), output_strides=list(py.stride()),
                               output_version=py._version)
                    try:
                        py.backward(pg)
                        row.update(backward_status="SUCCESS", gradient_hex=bytes(px.grad.untyped_storage()).hex())
                    except Exception as error:
                        row.update(backward_status="ERROR", backward_error_type=type(error).__name__,
                                   backward_error=str(error))
                except Exception as error:
                    row.update(forward_status="ERROR", forward_error_type=type(error).__name__,
                               forward_error=str(error))
                assert bytes(px.untyped_storage()) == raw and px._version == 0
                assert bytes(pg.untyped_storage()) == seed
                rows.append(row)
    assert len(rows) == 3792
    report = {"schema": "heptatorch.parameterized-leaky-relu-binary64-probe.v1",
              "status": "OBSERVED_NOT_NATIVE_QUALIFICATION", "cases": len(rows),
              "slopes": len(slope_cases()), "rows": rows, "oracle_checks": checks,
              "source_sha256": sha(Path(__file__).read_bytes()), "native_executed": False,
              "pytorch_executed": True, "torch": torch.__version__, "torch_git": torch.version.git_version,
              "torch_cpu": torch.backends.cpu.get_cpu_capability(), "torch_threads": torch.get_num_threads(),
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n")
    summary = []
    for label, _ in slope_cases():
        selected = [row for row in rows if row["slope"] == label]
        summary.append({"slope": label, "cases": len(selected),
                        "forward_errors": sum(row["forward_status"] == "ERROR" for row in selected),
                        "backward_errors": sum(row.get("backward_status") == "ERROR" for row in selected)})
    print(json.dumps({"status": report["status"], "cases": len(rows), "summary": summary}, sort_keys=True))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "install-report", "output", "oracle-lock"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    arguments = parser.parse_args()
    assert not sys.flags.optimize
    print(json.dumps({"status": "WAITING_FOR_ORACLE_LOCK", "native_executed": False}), flush=True)
    with arguments.oracle_lock.open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        print(json.dumps({"status": "OBSERVING_LOCKED_TORCH", "native_executed": False}), flush=True)
        observe(arguments)
