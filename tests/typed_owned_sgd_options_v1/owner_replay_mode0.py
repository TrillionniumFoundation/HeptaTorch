#!/usr/bin/env python3
"""Replay all recorded mode-zero Owner bytes with the full pinned options reader."""
import hashlib
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PARENT = HERE / "owner_replay.py"
PARENT_SHA = "43b2a243b2bd3c2446b82894ee185c81d7de456dc065894e49be80dfa1e13fa5"
EDITS = [
    ("\"\"\"Read every SGD options Owner through the pinned lossless CAS.\"\"\"",
     "\"\"\"Read every mode-zero SGD options Owner through the unchanged complete CAS reader.\"\"\""),
    ("PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_SGD_OPTIONS",
     "PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_SGD_OPTIONS_MODE0"),
    ("heptatorch.typed-owned-sgd-options.owner-replay.v1",
     "heptatorch.typed-owned-sgd-options.mode0.owner-replay.v1"),
    ("        producer=identity(Path(__file__)),negative_control=negative,",
     "        producer=identity(Path(__file__)),negative_control=negative,\n        mode0_reader_derivation=MODE0_READER_DERIVATION,"),
]


def derive():
    original = PARENT.read_bytes()
    if hashlib.sha256(original).hexdigest() != PARENT_SHA:
        raise ValueError("complete options Owner reader identity changed")
    actual = original
    for before, after in EDITS:
        a, b = before.encode(), after.encode()
        if actual.count(a) != 1 or b in actual:
            raise ValueError("non-unique mode-zero replay derivation")
        actual = actual.replace(a, b, 1)
    inverse = actual
    for before, after in reversed(EDITS):
        a, b = before.encode(), after.encode()
        if inverse.count(b) != 1:
            raise ValueError("non-unique mode-zero replay inverse")
        inverse = inverse.replace(b, a, 1)
    if inverse != original:
        raise ValueError("complete original physical reader inverse failed")
    return actual, dict(
        schema="heptatorch.typed-owned-sgd-options.mode0-owner-reader-derivation.v1",
        original_sha256=PARENT_SHA,
        derived_sha256=hashlib.sha256(actual).hexdigest(),
        complete_original_inverse=True,
        explicit_edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        every_original_physical_and_negative_control_predicate_preserved=True,
        independent_numerical_oracle_claimed=False,
    )


def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError("use Python -I -S -B with assertions enabled")
    body, proof = derive()
    scope = dict(__file__=str(Path(__file__).resolve()),
                 __name__="options_mode0_owner_replay_derived",
                 MODE0_READER_DERIVATION=proof)
    exec(compile(body, str(Path(__file__).resolve()), "exec", dont_inherit=True, optimize=0), scope)
    scope["main"]()
    if hashlib.sha256(PARENT.read_bytes()).hexdigest() != PARENT_SHA:
        raise ValueError("complete original Owner reader changed during execution")


if __name__ == "__main__":
    main()
