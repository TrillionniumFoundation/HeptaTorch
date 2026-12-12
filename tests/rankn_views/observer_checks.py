#!/usr/bin/env python3
"""Independent corruption checks over three exact archived native1466 Owners.

These retained parent records validate the structural reader. They are not
evidence of executing the new view159 opcode.
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

FIXTURES = {
    "empty": "000a1f8e3335bb6623405224a753a30939205342dbee43e9cafd2a61406d7718",
    "inline": "00122171d2cd1f2c9e605721a826f1c376f00e306f8025957fe77db0e82981a7",
    "rankn": "0013eacdb1d4eb515a876252c28b2b51ce2d0dfb7adbc049f442e8fe0c1bb34c",
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    here = Path(__file__).resolve().parent
    observer = here / "observer.py"
    spec = importlib.util.spec_from_file_location("checked_views_owner_reader", observer)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    samples, negatives = [], []
    for category, expected in FIXTURES.items():
        path = here / "evidence/observer-fixtures" / (expected + ".bin.gz")
        raw = gzip.decompress(path.read_bytes())
        module.need(hashlib.sha256(raw).hexdigest() == expected, "exact actual parent Owner fixture")
        memory = module.Memory(raw)
        tokens = memory.owned_tokens()
        memory.population(tokens, tokens)
        samples.append(dict(category=category, owner_sha256=expected, bytes=len(raw), tensors=len(tokens),
                            compressed_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        changes = []
        if tokens:
            token = tokens[0]
            node_index = memory.row(1, token)[6]
            page = memory.q(4096 + (node_index >> 8) * 8)
            node_at = memory.start + (page & (module.base.TAG - 1)) + (node_index & 255) * 672
            row_at = module.base.BASE + 128 + ((token & 0xffffff) - 1) * 64
            changes += [("tensor-row-span", [(row_at + 40, memory.row(1, token)[5] + 1)]),
                        ("tensor-row-retain-flag", [(row_at + 56, 1)]),
                        ("temporary-root-node39", [(node_at + 39 * 8, 1)])]
            version = memory.node(node_index)[28]
            version_at = module.base.BASE + 128 + (2 * memory.slots + (version & 0xffffff) - 1) * 64
            changes.append(("version-reserved-word", [(version_at + 4 * 8, 1)]))
        else:
            for kind, name in ((2, "orphan-Storage"), (3, "orphan-Version"), (6, "orphan-Buffer"), (4, "undeclared-weak-row")):
                for slot in range(memory.slots):
                    at = module.base.BASE + 128 + ((kind - 1) * memory.slots + slot) * 64
                    if memory.q(at + 8) == 0:
                        break
                else:
                    raise AssertionError("no unused fixture row")
                fields = [max(memory.q(at), 1), 1, 0, 0, 0, 0, 0, 0]
                if kind == 2:
                    fields[3:] = [0, 0, 1, 1, 0]
                elif kind in (3, 6):
                    fields[3] = 1
                changes.append((name, [(at + i * 8, value) for i, value in enumerate(fields)]))
        for name, writes in changes:
            corrupted = bytearray(raw)
            for at, value in writes:
                struct.pack_into("<Q", corrupted, at, value)
            try:
                module.Memory(corrupted).population(tokens, tokens)
            except AssertionError as exc:
                negatives.append(dict(category=category, name=name, rejected=True, reason=str(exc)))
            else:
                raise AssertionError("accepted independent corruption: " + name)
    report = dict(status="PASS_STRICT_VIEWS_OBSERVER_ARCHIVED_PARENT_CHECKS", actual_native_parent=1466,
                  no_view159_execution_claimed=True, samples=samples, negative_checks=negatives,
                  observer_sha256=hashlib.sha256(observer.read_bytes()).hexdigest(),
                  reader_check_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
