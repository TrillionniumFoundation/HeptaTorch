#!/usr/bin/env python3
"""Project native nearest-even round onto the exact combined 848 source."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "7c694aa22f70e7d9ed4f044fce73ad0e56d730b37fd8a38b3c5a3cd4a8165157"
KERNEL = "2040eb6bbf7ef1f72aab1bed9e4d1fb5eb1a5f9cfb57e6215596f5496ff9a524"
OPERATION = 27


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def project(parent):
    if sha(parent) != PARENT:
        raise ValueError("the exact 848 preserving-profile parent is required")
    kernel = (HERE / "round.hepta").read_bytes()
    if sha(kernel) != KERNEL:
        raise ValueError("native round kernel changed")
    old = b"  branch failed failure() f64u_select(s,operation,input)\n"
    new = b'''  branch failed failure() round_rne_select(s,operation,input)
block round_rne_select(rnes:mutbuf,rneo:u64,rnex:u64)
  rne_code:u64 = const() {"value":27}
  rne_selected:bool = compare.eq(rneo,rne_code)
  branch rne_selected round_rne_execute(rnes,rnex) f64u_select(rnes,rneo,rnex)
block round_rne_execute(rnee_s:mutbuf,rnee_x:u64)
  rne_result:u64 = call(rnee_s,rnee_x) {"function":"opt_in_round_rne"}
  ret(rne_result)
'''
    if parent.count(old) != 1 or b"fn opt_in_round_rne" in parent:
        raise ValueError("the original unary entry route is ambiguous")
    candidate = parent.replace(old, new, 1) + kernel
    inverse = candidate[:-len(kernel)].replace(new, old, 1)
    if inverse != parent:
        raise ValueError("round projection changed an undeclared byte")
    return candidate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    args = parser.parse_args()
    assert not sys.flags.optimize
    candidate = project(args.parent_source.read_bytes())
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(candidate)
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", "native-round-rne-avx2",
               "--prefix", "roundrne", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    report = {"status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "parent_source_sha256": PARENT,
              "source_sha256": sha(candidate), "kernel_sha256": KERNEL,
              "projector_sha256": sha(Path(__file__).read_bytes()), "unary_operation": OPERATION,
              "dtypes": [0, 2, 4, 5, 6], "decimal_places": 0,
              "geometry": "canonical row-major strides, any valid storage offset, rank zero through four",
              "requires_grad": False, "bf16_nan_encoding_avx2": "0xffff",
              "canonical_credit": False, "native_executed": False,
              "full_round_schema_or_derivative_contract_complete": False}
    (args.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
