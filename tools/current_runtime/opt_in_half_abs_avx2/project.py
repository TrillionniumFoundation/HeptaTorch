#!/usr/bin/env python3
"""Project the exact #141 aggregate to the explicit AVX2 CPU half-abs variant."""
from hashlib import sha256
from pathlib import Path
import argparse
import subprocess
import sys
ROOT = Path(__file__).resolve().parent
BASE = "860f17836f8b54522a7f0c5a1677f77998c5bc102b48994241acfaccdc0b68a6"
EDGE = b"  branch ias_i64 i64_abs_allocate(ias_s,ias_x) abs_common_refuse(ias_s)\n"

def project(base):
    if sha256(base).hexdigest() != BASE or base.count(EDGE) != 1:
        raise ValueError("exact #141 aggregate required")
    route = (ROOT / "route.hepta").read_bytes()
    out = base.replace(EDGE, route)
    if out.count(route) != 1 or out.replace(route, EDGE) != base:
        raise ValueError("non-invertible AVX2 half-abs source projection")
    return out

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--predecessor", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    data = project(a.predecessor.read_bytes())
    a.output.mkdir(parents=True, exist_ok=False)
    runtime = a.output / "aggregate.hepta"
    runtime.write_bytes(data)
    subprocess.run([sys.executable, "-I", "-S", "-B", str(ROOT.parent / "partition.py"),
                    "--runtime", str(runtime), "--name", "native-half-abs-avx2",
                    "--prefix", "halfabsavx2", "--output", str(a.output / "source")], check=True)
    print(sha256(data).hexdigest())
