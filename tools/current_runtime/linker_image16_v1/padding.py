#!/usr/bin/env python3
"""Append fixed valid HIA functions to an exact2154 parent; no ELF or object metadata edits."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT_SHA = "96b2c9b1eaf1ec93d686dda4ec409fafd99310e3d5372c5b5e455c3ea88f2fd9"
FUNCTIONS, CONSTANTS = 64, 768


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def compose(parent):
    raw = parent.read_bytes()
    need(sha(raw) == PARENT_SHA and len(re.findall(rb"^fn ", raw, re.M)) == 2154,
         "complete explicitly selected2154 source")
    functions = []
    for index in range(FUNCTIONS):
        name = "image16_capacity_padding_" + str(index).zfill(3)
        need(("fn " + name + "(").encode() not in raw, "new padding name")
        lines = [f"fn {name}() -> (u64) effects() entry(start)", "block start()"]
        lines += [f'  v{number}:u64 = const() {{"value":{number}}}' for number in range(CONSTANTS)]
        lines += [f"  ret(v{CONSTANTS - 1})", "end"]
        functions.append(("\n".join(lines) + "\n").encode())
    tail = b"".join(functions)
    source = raw + tail
    need(source[:-len(tail)] == raw and parent.read_bytes() == raw,
         "all2154 parent bodies byte-identical; complete source inverse")
    need(len(re.findall(rb"^fn ", source, re.M)) == 2154 + FUNCTIONS
         and b" = call(" not in tail and b"external(" not in tail,
         "only fixed isolated valid constant functions added")
    proof = dict(schema="heptatorch.linker-image16.valid-padding-source.v1",
        status="PASS_COMPLETE_PARENT_SOURCE_INVERSE", parent_source_sha256=PARENT_SHA,
        source_sha256=sha(source), source_bytes=len(source), parent_functions=2154,
        functions=2154 + FUNCTIONS, added_functions=FUNCTIONS, constants_per_function=CONSTANTS,
        unchanged_parent_functions=2154, complete_parent_source_inverse=True,
        padding_sha256=sha(tail), padding_bytes=len(tail), dispatcher_unchanged=True,
        existing_function_bodies_unchanged=True, no_new_external_dependencies=True,
        object_or_ELF_metadata_modified=False, native_compilation_executed=False,
        application_capacity_validated=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return source, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    source, proof = compose(args.parent.resolve(strict=True))
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: proof[k] for k in ("status", "functions", "source_sha256", "complete_parent_source_inverse")}, sort_keys=True))


if __name__ == "__main__":
    main()
