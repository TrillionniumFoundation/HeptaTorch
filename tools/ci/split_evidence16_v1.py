#!/usr/bin/env python3
"""Use the complete original splitter with sixteen fixed 96 MiB upload slots."""
import hashlib
from pathlib import Path

ORIGINAL = Path(__file__).resolve().with_name("split_evidence_v1.py")
ORIGINAL_SHA256 = "ba1fa2e0b41956b5938aa587d9e8c856fd5fc43a7de7b306dec45a7894cd3299"


def derive():
    original = ORIGINAL.read_bytes()
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("the complete original evidence splitter changed")
    changes = [
        (b"MAX_PARTS = 8\n", b"MAX_PARTS = 16\n"),
        (b"the complete archive must fit at most eight raw parts",
         b"the complete archive must fit at most sixteen raw parts"),
    ]
    derived = original
    for before, after in changes:
        if derived.count(before) != 1 or after in derived:
            raise ValueError("exact one-site sixteen-part transport specialization")
        derived = derived.replace(before, after, 1)
    inverse = derived
    for before, after in reversed(changes):
        if inverse.count(after) != 1:
            raise ValueError("one-site complete original splitter inverse")
        inverse = inverse.replace(after, before, 1)
    if inverse != original:
        raise ValueError("whole original splitter must restore byte for byte")
    proof = dict(schema="heptatorch.complete-evidence-split16.whole-inverse.v1",
                 original_sha256=ORIGINAL_SHA256,
                 derived_sha256=hashlib.sha256(derived).hexdigest(),
                 original_bytes=len(original), derived_bytes=len(derived),
                 complete_original_file_recovered=True,
                 changed_sites=[dict(before=a.decode(), after=b.decode(), occurrences=1)
                                for a, b in changes],
                 maximum_part_count=16, part_byte_limit=96 * 1024 * 1024,
                 original_byte_mode_hash_crc_and_reassembly_predicates_unchanged=True)
    return derived, proof


DERIVED_SOURCE, WHOLE_SPLITTER_INVERSE = derive()
exec(compile(DERIVED_SOURCE, str(Path(__file__).resolve()) + ":complete-original16",
             "exec", dont_inherit=True, optimize=0), globals())
