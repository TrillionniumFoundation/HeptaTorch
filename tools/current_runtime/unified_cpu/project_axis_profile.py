#!/usr/bin/env python3
"""Select an explicit F64 trunc NaN profile and compose the common axis route."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
COMMON_SOURCE = "6a32b698510d3af04859dc30f796eeea9953151fa3806f8da8b1dad1ed9e9953"
TARGET = b"\nfn opt_in_round_f64_word("
QUIET = b"  q:u64 = bit.or(wq,quiet_mask)\n  ret(q)\n"
PRESERVE = b"""  q:u64 = bit.or(wq,quiet_mask)
  trunc_op:u64 = const() {"value":19}
  preserve:bool = compare.eq(oq,trunc_op)
  nan_result:u64 = select(preserve,wq,q)
  ret(nan_result)
"""


def profile(parent, name):
    if hashlib.sha256(parent).hexdigest() != COMMON_SOURCE:
        raise ValueError("wrong exact #121 790-function source")
    if name == "quiet":
        return parent
    if name != "preserve":
        raise ValueError("no implicit F64 trunc NaN profile")
    if parent.count(TARGET) != 1:
        raise ValueError("ambiguous F64 rounding function")
    start = parent.index(TARGET)
    end = parent.index(b"\nend\n", start)
    body = parent[start:end]
    if body.count(QUIET) != 1:
        raise ValueError("ambiguous F64 quieting site")
    return parent[:start] + body.replace(QUIET, PRESERVE) + parent[end:]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--common-source", type=Path, required=True)
    p.add_argument("--f64-trunc-snan", choices=("quiet", "preserve"), required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    candidate_parent = profile(a.common_source.read_bytes(), a.f64_trunc_snan)
    axis = HERE.parent / "opt_in_integral_prod_axis" / "project.py"
    with tempfile.TemporaryDirectory(prefix="heptatorch-axis-profile-") as folder:
        source = Path(folder) / "runtime.hepta"
        source.write_bytes(candidate_parent)
        subprocess.run([sys.executable, "-I", "-B", str(axis), "--parent-source", str(source),
                        "--parent-sha256", hashlib.sha256(candidate_parent).hexdigest(),
                        "--output", str(a.output)], check=True)


if __name__ == "__main__":
    main()
