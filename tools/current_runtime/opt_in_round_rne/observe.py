#!/usr/bin/env python3
"""Record the unchanged locked Torch round oracle, including every F16/BF16 word."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import struct
import sys

PRODUCT = "63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5"
FORMATS = {0: ("I", 23, 8, 127), 4: ("Q", 52, 11, 1023),
           5: ("H", 10, 5, 15), 6: ("H", 7, 8, 127), 2: ("Q", 0, 0, 0)}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def words(dtype):
    if dtype in (5, 6):
        return list(range(65536))
    rng = random.Random(271848 + dtype)
    if dtype == 2:
        return [0, 1, (1 << 63) - 1, 1 << 63, (1 << 64) - 1] + [rng.getrandbits(64) for _ in range(4091)]
    _, fraction, exponent, bias = FORMATS[dtype]
    width = fraction + exponent + 1
    mask = (1 << fraction) - 1
    values = set()
    # Every exponent, both signs, and significant boundary/payload patterns.
    fractions = (0, 1, 2, (1 << (fraction - 1)) - 1, 1 << (fraction - 1),
                 (1 << (fraction - 1)) + 1, mask - 1, mask)
    for sign in (0, 1):
        for exp in range(1 << exponent):
            for frac in fractions:
                values.add((sign << (width - 1)) | (exp << fraction) | frac)
    pack = "f" if dtype == 0 else "d"
    word_fmt = FORMATS[dtype][0]
    for integer in range(-128, 129):
        for value in (float(integer), integer + 0.5):
            bits = struct.unpack("<" + word_fmt, struct.pack("<" + pack, value))[0]
            for delta in (-1, 0, 1):
                values.add((bits + delta) & ((1 << width) - 1))
    values.update(rng.getrandbits(width) for _ in range(8192))
    return sorted(values)


def observe(repo, output, install_report):
    helper = repo / "tools/current_runtime/opt_in_integral_prod/qualify.py"
    if sha(helper.read_bytes()) != PRODUCT:
        raise ValueError("original oracle helper changed")
    spec = importlib.util.spec_from_file_location("round_original_oracle", helper)
    prod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prod)
    output.mkdir(parents=True, exist_ok=False)
    _, checks = prod.observe(repo, output, install_report, [])
    import torch
    types = {0: torch.float32, 4: torch.float64, 5: torch.float16, 6: torch.bfloat16, 2: torch.int64}
    rows = []
    for dtype in FORMATS:
        values = words(dtype)
        fmt, fraction, exponent, bias = FORMATS[dtype]
        raw = struct.pack("<" + fmt * len(values), *values)
        x = torch.frombuffer(bytearray(raw), dtype=types[dtype])
        assert bytes(x.untyped_storage()) == raw
        y = torch.round(x)
        result = bytes(y.untyped_storage())
        assert x.shape == y.shape and x.stride() == y.stride() and x.dtype == y.dtype
        assert y.storage_offset() == y._version == 0 and not y.requires_grad
        assert x.untyped_storage()._cdata != y.untyped_storage()._cdata
        assert bytes(x.untyped_storage()) == raw
        outputs = struct.unpack("<" + fmt * len(values), result)
        nan_rows = []
        if fraction:
            infinity = ((1 << exponent) - 1) << fraction
            magnitude = (1 << (fraction + exponent)) - 1
            quiet = 1 << (fraction - 1)
            nan_rows = [(a, b) for a, b in zip(values, outputs) if (a & magnitude) > infinity]
        (output / f"dtype{dtype}.input.bin").write_bytes(raw)
        (output / f"dtype{dtype}.expected.bin").write_bytes(result)
        rows.append({"dtype": dtype, "words": len(values), "input_sha256": sha(raw),
                     "expected_sha256": sha(result), "all_65536_encodings": dtype in (5, 6),
                     "nan_words": len(nan_rows),
                     "nan_quiet_payload_preserved": sum(b == (a | quiet) for a, b in nan_rows),
                     "nan_result_encodings": sorted({b for _, b in nan_rows}),
                     "input_unchanged": True, "fresh_output_storage": True})
    report = {"schema": "heptatorch.round-rne-oracle.v1", "status": "OBSERVED_NOT_NATIVE_QUALIFICATION",
              "oracle_checks": checks, "oracle_helper_sha256": PRODUCT,
              "observer_sha256": sha(Path(__file__).read_bytes()),
              "install_report_sha256": sha(install_report.read_bytes()),
              "torch": torch.__version__, "torch_git": torch.version.git_version,
              "torch_cpu_capability": torch.backends.cpu.get_cpu_capability(),
              "torch_threads": torch.get_num_threads(), "torch_config": torch.__config__.show(),
              "python": sys.version, "canonical_credit": False, "native_executed": False, "rows": rows}
    (output / "oracle.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "output", "install-report"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    args = parser.parse_args()
    assert not sys.flags.optimize
    report = observe(args.repository, args.output, args.install_report)
    print(json.dumps({"status": report["status"], "rows": [
        {k: v for k, v in row.items() if k != "nan_result_encodings"} for row in report["rows"]]}, sort_keys=True))
