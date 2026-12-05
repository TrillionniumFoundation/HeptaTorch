#!/usr/bin/env python3
"""Project the exact #143 aggregate to the bounded dense transposed AVX2 half-abs variant."""
from hashlib import sha256
from pathlib import Path
import argparse
import subprocess
import sys
ROOT = Path(__file__).resolve().parent
BASE = "8dcca68a532050c353f1a3a17ad7d8f4b372bd39f95bca7fb3f4b7ca1134e00c"
EDGE = b"  branch hmd_dense half_abs_allocate(hmd_s,hmd_x,hmd_dtype,hmd_p,hmd_rank,hmd_n) abs_common_refuse(hmd_s)\n"

def project(base):
    if sha256(base).hexdigest() != BASE or base.count(EDGE) != 1:
        raise ValueError("exact #143 aggregate required")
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
                    "--runtime", str(runtime), "--name", "native-half-abs-transpose",
                    "--prefix", "halfabst", "--output", str(a.output / "source")], check=True)
    print(sha256(data).hexdigest())
