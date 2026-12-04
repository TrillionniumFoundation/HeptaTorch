#!/usr/bin/env python3
"""Apply the checked #120 normal interval to the exact spatial/axis/abs image."""
import argparse
import hashlib
from pathlib import Path
import re

PARENT = "31dbb53edbffa58c210f41262464e3866313fa0839d9576bdcc9da044deb977c"
OLD = b'  lower:u64 = const() {"value":864026624}\n'
NEW = b'  lower:u64 = const() {"value":796917760}\n'


def project(parent):
    if hashlib.sha256(parent).hexdigest() != PARENT:
        raise ValueError("wrong exact common spatial/abs source")
    matches = list(re.finditer(rb'^fn conv_fma_gate_words\([^\n]+\n.*?^end\n', parent, re.M | re.S))
    if len(matches) != 1 or matches[0][0].count(OLD) != 1:
        raise ValueError("ambiguous FMA lower guard")
    s, e = matches[0].span()
    return parent[:s] + parent[s:e].replace(OLD, NEW, 1) + parent[e:]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    with a.output.open("xb") as f:
        f.write(project(a.parent.read_bytes()))
