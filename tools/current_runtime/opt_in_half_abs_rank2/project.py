#!/usr/bin/env python3
"""Project the exact #142 aggregate to the bounded row-major AVX2 half-abs rank-2 variant."""
from hashlib import sha256
from pathlib import Path
import argparse
import subprocess
import sys
ROOT = Path(__file__).resolve().parent
BASE = "29cc2fbe1c21c8f3f2811b62ba3baedd039e7740c6455c34a18b0efb90500c92"
EDGE = b"  branch had_ok half_abs_allocate(had_s,had_x,had_dtype,had_p,had_rank,had_n) abs_common_refuse(had_s)\n"

def project(base):
    if sha256(base).hexdigest() != BASE or base.count(EDGE) != 1:
        raise ValueError("exact #142 aggregate required")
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
                    "--runtime", str(runtime), "--name", "native-half-abs-rank2",
                    "--prefix", "halfabsrank2", "--output", str(a.output / "source")], check=True)
    print(sha256(data).hexdigest())
