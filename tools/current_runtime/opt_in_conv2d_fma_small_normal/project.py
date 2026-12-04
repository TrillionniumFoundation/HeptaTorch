"""Admit a wider normal-input interval in the exact opt-in FMA Conv2d."""
import argparse
import hashlib
from pathlib import Path
import re

PARENT = "139eff54155623e29b8ad31f8d13167d66e1b607acf60cd6db39290c9fdd71b3"
OLD = b'  lower:u64 = const() {"value":864026624}\n'  # 2**-24
NEW = b'  lower:u64 = const() {"value":796917760}\n'  # 2**-32


def project(parent):
    if hashlib.sha256(parent).hexdigest() != PARENT:
        raise ValueError("expected exact #115 source")
    pattern = rb'^fn conv_fma_gate_words\([^\n]+\n.*?^end\n'
    blocks = list(re.finditer(pattern, parent, re.M | re.S))
    if len(blocks) != 1 or blocks[0][0].count(OLD) != 1:
        raise ValueError("ambiguous magnitude guard")
    start, end = blocks[0].span()
    return parent[:start] + parent[start:end].replace(OLD, NEW, 1) + parent[end:]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    raw = project(args.parent.read_bytes())
    with args.output.open("xb") as output:
        output.write(raw)
    print(hashlib.sha256(raw).hexdigest())
