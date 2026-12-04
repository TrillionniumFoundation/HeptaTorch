#!/usr/bin/env python3
"""Apply the exact PR120 normal-input guard change to a bound common image.

The original PR120 projector remains immutable. This opt-in composition binds
a new complete parent source, retains every other function byte, and grants
no native-build or runtime qualification.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
ORIGINAL_PROJECTOR_SHA256 = "82deb723dbb8988f59072ad5e327d51822a7c9596474c2b7704a1f1c4cdf4968"
OLD = b'  lower:u64 = const() {"value":864026624}\n'
NEW = b'  lower:u64 = const() {"value":796917760}\n'
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n.*?^end\n", re.M | re.S)
PINS = {
    b"conv_fma_gate_words": "3838e75a957a694a058a04ac712144f067e4bfe2f02572ad69ca54bcbb7769b0",
    b"conv_fma_point": "faea0bd982c4fd49b5e18e70f53013a7b7f8cfb7f6c91c304164d0a366c3538a",
    b"conv_fma_fill": "d6a4122f6d11b0c45bdc216c4170acf51da944ed5c85f4e7381f187a460e055c",
    b"conv_fma_explicit": "95ca713a057fafac08a2d80cfacc0a900092f0e7ce2d144e78944ca1ab12cc86",
}
NEW_GUARD_SHA256 = "8176073858ba362fd26eeb7aa1313f3fffbf78e474209c763bbc644d0a31df79"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def functions(raw):
    spans = list(FUNCTION.finditer(raw))
    bodies = {match[1]: match[0] for match in spans}
    require(bool(spans) and len(spans) == len(bodies), "invalid function inventory")
    require(raw[spans[0].start():] == b"".join(bodies.values()), "unparsed source bytes")
    return bodies


def project(parent, parent_sha256):
    require(isinstance(parent, bytes), "parent must be source bytes")
    require(re.fullmatch(r"[0-9a-f]{64}", parent_sha256) is not None,
            "parent digest must be lowercase SHA-256 hexadecimal")
    require(sha(parent) == parent_sha256, "parent source digest mismatch")
    original = HERE.parent / "opt_in_conv2d_fma_small_normal/project.py"
    require(sha(original.read_bytes()) == ORIGINAL_PROJECTOR_SHA256,
            "original PR120 projector changed")
    before = functions(parent)
    require(set(PINS) <= set(before), "FMA source functions missing")
    require(all(sha(before[name]) == digest for name, digest in PINS.items()),
            "FMA source differs from the exact original implementation")
    require(b"command" in before and b"entry" in before, "common dispatchers missing")
    command = before[b"command"]
    for label in (b"first_opcode", b"pre_code"):
        require(command.count(b"  " + label + b':u64 = const() {"value":133}\n') == 1,
                "common bias-first133 mapping missing or ambiguous")
    require(b'{"value":126}' not in command, "bias-first126 conflict remains")
    require(before[b"entry"].count(
        b'  signbit_entry_opcode:u64 = const() {"value":126}\n') == 1,
        "common signbit126 entry missing")
    guard = before[b"conv_fma_gate_words"]
    require(guard.count(OLD) == 1, "lower guard anchor absent or ambiguous")
    changed = guard.replace(OLD, NEW, 1)
    require(sha(changed) == NEW_GUARD_SHA256, "expanded guard differs from PR120")
    require(parent.count(guard) == 1, "ambiguous original guard body")
    candidate = parent.replace(guard, changed, 1)
    after = functions(candidate)
    require(tuple(after) == tuple(before), "function inventory or order changed")
    require({name for name in before if before[name] != after[name]}
            == {b"conv_fma_gate_words"}, "an unrelated function changed")
    require(candidate.count(changed) == 1 and candidate.replace(changed, guard, 1) == parent,
            "whole-source inverse differs")
    return candidate, {
        "schema": "heptatorch.unified-fma-small-normal-projection.v1",
        "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
        "parent_source_sha256": parent_sha256,
        "source_sha256": sha(candidate),
        "functions": len(after),
        "original_pr120_projector_sha256": ORIGINAL_PROJECTOR_SHA256,
        "original_fma_function_sha256": {name.decode("ascii"): digest
                                         for name, digest in PINS.items()},
        "changed_functions": ["conv_fma_gate_words"],
        "changed_guard_sha256": NEW_GUARD_SHA256,
        "lower_absolute_word_before": "33800000",
        "lower_absolute_word_after": "2f800000",
        "upper_absolute_word": "41000000",
        "signed_zero_admitted": True,
        "unchanged_functions": len(after) - 1,
        "all_other_function_bytes_unchanged": True,
        "whole_source_inverse_byte_identical": True,
        "signbit_opcode": 126,
        "bias_first_opcode": 133,
        "compiler_executed": False,
        "runtime_executed": False,
        "original_pr117_gate_passed": False,
        "original_pr117_domain_refusal_successor_required": True,
        "canonical_runtime_changed": False,
        "full_pytorch_qualification": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--parent-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source = args.parent_source.resolve(strict=True)
    parent = source.read_bytes()
    raw, report = project(parent, args.parent_sha256)
    program = Path(__file__).resolve(strict=True)
    program_raw = program.read_bytes()
    require(source.read_bytes() == parent, "parent changed during projection")
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(raw)
    require(source.read_bytes() == parent and program.read_bytes() == program_raw,
            "projection input changed during publication")
    report["projector_sha256"] = sha(program_raw)
    (args.output / "projection.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({name: report[name] for name in
                      ("status", "source_sha256", "parent_source_sha256", "functions")},
                     sort_keys=True))


if __name__ == "__main__":
    main()
