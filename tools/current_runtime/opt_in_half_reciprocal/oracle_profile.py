#!/usr/bin/env python3
"""Record real locked-Torch reciprocal words before native qualification."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent


def run(output):
    if not sys.flags.isolated or sys.flags.optimize:
        raise ValueError("run with -I and without Python optimization")
    if os.environ.get("ATEN_CPU_CAPABILITY") != "avx2":
        raise ValueError("the reference process must select AVX2 before Torch import")
    spec = importlib.util.spec_from_file_location("half_reciprocal_reference", HERE / "reference.py")
    reference = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reference)
    import torch
    torch.set_num_threads(1)
    if torch.backends.cpu.get_cpu_capability() != "AVX2":
        raise ValueError("actual AVX2 dispatch is required")
    output.mkdir(parents=True, exist_ok=False)
    rows = []
    non_nan = nan_count = 0
    for dtype_code, dtype, inf in ((5, torch.float16, 0x7c00), (6, torch.bfloat16, 0x7f80)):
        for label, size in (("vector", 1024), ("scalar-tail", 31)):
            input_path = output / (str(dtype_code) + "-" + label + "-inputs.bin")
            result_path = output / (str(dtype_code) + "-" + label + "-outputs.bin")
            with input_path.open("xb") as inputs, result_path.open("xb") as results:
                for start in range(0, 65536, size):
                    words = list(range(start, min(start + size, 65536)))
                    raw = struct.pack("<" + "H" * len(words), *words)
                    tensor = torch.frombuffer(bytearray(raw), dtype=dtype)
                    answer = torch.reciprocal(tensor)
                    actual = bytes(answer.untyped_storage())
                    non_nan += reference.check_reciprocals(raw, actual, dtype_code)
                    for word, (result,) in zip(words, struct.iter_unpack("<H", actual)):
                        if (word & 0x7fff) > inf:
                            expected = word | 0x200 if dtype_code == 5 else (0xffff if label == "vector" else 0x7fc0)
                            if result != expected:
                                raise AssertionError((dtype_code, label, hex(word), hex(result), hex(expected)))
                            nan_count += 1
                    inputs.write(raw)
                    results.write(actual)
            rows.append({"dtype": dtype_code, "path": label, "elements": 65536,
                         "input_sha256": hashlib.sha256(input_path.read_bytes()).hexdigest(),
                         "output_sha256": hashlib.sha256(result_path.read_bytes()).hexdigest()})
    report = {"schema": "heptatorch.half-reciprocal-oracle-profile.v1",
              "status": "REFERENCE_ONLY_NATIVE_NOT_RUN", "torch_version": torch.__version__,
              "torch_git_version": torch.version.git_version, "cpu_capability": torch.backends.cpu.get_cpu_capability(),
              "threads": torch.get_num_threads(), "non_nan_words": non_nan,
              "nan_words": nan_count, "cases": rows, "native_execution_performed": False}
    (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args().output)
