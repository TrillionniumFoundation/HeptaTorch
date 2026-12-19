"""Compose the isolated object-streamed linker from the exact fixed image16 source.

This module only transforms and verifies complete source bytes. Native compilation,
linking, and application qualification are separate gates.
"""
import argparse
import hashlib
import json
import os
import re
import stat
from pathlib import Path

PARENT = {"bytes": 307129, "sha256": "cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"}
CANDIDATE = {"bytes": 310378, "sha256": "d3f1fb0d584b07e3a4406082268e04597a4a83aa914743c57858ef282896924b"}
PREFIX = b"hia-asm.v1 hepta.hia.program.v8 cpu_generator_entropy_linker\nexports(f0)\n"
FUNCTION = re.compile(rb"^fn (f[0-9]+)\([^\n]*\n[\s\S]*?^end\n", re.M)
CHANGED = ("f0", "f4")
MAX_SOURCE_BYTES = 1 << 20


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read_regular(path):
    path = Path(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_size <= MAX_SOURCE_BYTES,
             "bounded regular source file")
        pieces = []
        total = 0
        while True:
            part = os.read(fd, min(65536, MAX_SOURCE_BYTES + 1 - total))
            if not part:
                break
            total += len(part)
            need(total <= MAX_SOURCE_BYTES, "complete source byte cap")
            pieces.append(part)
        after = os.fstat(fd)
        keys = ("st_dev", "st_ino", "st_size", "st_mtime_ns")
        need(tuple(getattr(before, k) for k in keys) ==
             tuple(getattr(after, k) for k in keys), "stable source inode")
        raw = b"".join(pieces)
        need(len(raw) == before.st_size, "complete source EOF")
        return raw
    finally:
        os.close(fd)


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    need(PREFIX + b"".join(m[0] for m in matches) == raw,
         "entire fixed module header, export and function bytes")
    names = [m[1].decode("ascii") for m in matches]
    need(len(names) == len(set(names)) == 44, "all 44 unique original functions")
    return names, {name: m[0] for name, m in zip(names, matches)}


def compose_bytes(parent, literal):
    need(identity(parent) == PARENT and identity(literal) == CANDIDATE,
         "both complete fixed source identities")
    order, before = functions(parent)
    current_order, after = functions(literal)
    need(order == current_order, "complete original function order")
    changed = tuple(n for n in order if before[n] != after[n])
    need(changed == CHANGED, "only f0 and f4 complete bodies change")
    need(before["f0"].splitlines()[0] == after["f0"].splitlines()[0],
         "original public entry ABI")
    need(after["f4"].splitlines()[0] ==
         b"fn f4(v0:readbuf,v1:mutbuf,v1000:mutbuf,v1001:u64) -> (u64) effects(read,write,trap) entry(b0)",
         "explicit internal workspace/output/phase ABI")
    output = parent
    edits = []
    for name in CHANGED:
        old, new = before[name], after[name]
        need(output.count(old) == 1, "one whole original function")
        position = output.index(old)
        derived = output[:position] + new + output[position + len(old):]
        need(derived.count(new) == 1 and derived.replace(new, old, 1) == output,
             "whole global inverse")
        need(derived[:position] + old + derived[position + len(new):] == output,
             "whole coordinate inverse")
        edits.append({"function": name, "position": position,
                      "before": identity(old), "after": identity(new),
                      "original_source": identity(output), "derived_source": identity(derived)})
        output = derived
    need(output == literal, "complete literal equals source-derived candidate")
    inverse = output
    for edit in reversed(edits):
        name, position = edit["function"], edit["position"]
        old, new = before[name], after[name]
        need(inverse[position:position + len(new)] == new, "inverse current interval")
        inverse = inverse[:position] + old + inverse[position + len(new):]
    need(inverse == parent, "complete exact parent recovery")
    unchanged = [{"function": n, **identity(before[n])} for n in order if n not in CHANGED]
    need(len(unchanged) == 42 and before["f5"] == after["f5"],
         "all 42 other bodies including full relocation validator")
    report = {
        "schema": "heptatorch.linker-image16.object-streamed-composition.v1",
        "status": "PASS_EXACT_SOURCE_COMPOSITION_ONLY",
        "profile": "linker_image16_object_stream_v1",
        "parent": identity(parent), "candidate": identity(output),
        "functions": 44, "changed_functions": list(CHANGED),
        "complete_function_edits": edits, "complete_unchanged_functions": unchanged,
        "whole_forward_and_global_and_coordinate_inverse": True,
        "original_global_capacity_profile_unchanged": True,
        "native_compiler_executed": False, "native_linker_executed": False,
        "application_executed": False, "Torch_executed": False,
        "qualification": "HOLD_PENDING_NEW_TOOLCHAIN_NATIVE_VALIDATION",
    }
    return output, report


def compose(parent_path, literal_path=None):
    literal_path = Path(literal_path) if literal_path is not None else Path(__file__).with_name("candidate.hepta")
    return compose_bytes(read_regular(parent_path), read_regular(literal_path))


def write_exclusive(path, raw):
    fd = os.open(Path(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        position = 0
        while position < len(raw):
            amount = os.write(fd, raw[position:])
            need(amount > 0, "complete output write")
            position += amount
    finally:
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--literal", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.literal)
    write_exclusive(args.output, source)
    write_exclusive(args.report, (json.dumps(report, indent=2, sort_keys=True) + "\n").encode("ascii"))
    print(json.dumps({"status": report["status"], "candidate": report["candidate"]}, sort_keys=True))


if __name__ == "__main__":
    main()
