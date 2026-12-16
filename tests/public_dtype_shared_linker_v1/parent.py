#!/usr/bin/env python3
"""Whole original scalar gate with only two fresh pure-reader receipt names."""
import argparse
import hashlib
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / "tests/public_dtype_sysv_v1/readback.py"
ORIGINAL_SHA = "fa3a54344c90cc0c90cb3d4662b4cf86ecdf8876bfd96855b47e9fd36aea4b55"
DERIVED = {"before":{"bytes":20105,"sha256":"26a3a9c4c754f43c768bf0badfe0c71144c92359d8a0e329b78ffd0344b65357"},"after":{"bytes":20103,"sha256":"1867cdc9e438bdb6b99830335e7350ee0e6c2d28ad11e311e92e776f23a31090"},"final":{"bytes":20103,"sha256":"82997dd07380c8da1d89fb51dc165068c48335aea411317c3bcedc4a07c80b2f"}}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def derive(phase):
    need(phase in DERIVED, "one exact parent readback phase")
    original = ORIGINAL.read_bytes()
    need(len(original) == 20103 and sha(original) == ORIGINAL_SHA,
         "whole original complete two-cold SysV and actual30186 qualifier")
    edits = [
        (b'reference.read(args.reference,"after-native")',
         ('reference.read(args.reference,"shared-' + phase + '")').encode()),
        (b'"after-native-original-pure.json"',
         ('"shared-' + phase + '-original-pure.json"').encode()),
    ]
    current, positions = original, []
    for before,after in edits:
        need(current.count(before) == 1, "one complete explicit receipt-name edit")
        at = current.index(before)
        positions.append(at)
        current = current[:at] + after + current[at+len(before):]
    need(dict(bytes=len(current), sha256=sha(current)) == DERIVED[phase],
         "whole derived original qualifier identity")
    reversed_source = current
    for (before,after),at in reversed(list(zip(edits,positions))):
        need(reversed_source[at:at+len(after)] == after, "complete positioned receipt-name inverse")
        reversed_source = reversed_source[:at] + before + reversed_source[at+len(after):]
    need(reversed_source == original, "all original source bytes recovered")
    return current, dict(schema="heptatorch.public-dtype.shared-parent-receipt.v1",
        phase=phase, original=dict(bytes=len(original),sha256=ORIGINAL_SHA),
        derived=DERIVED[phase], literal_edits=2, full_inverse=True,
        native_numerical_Owner_private_and_raw_predicates_unchanged=True)


def qualify(phase, upstream, first, second, reference, output):
    source,proof = derive(phase)
    spec = importlib.util.spec_from_file_location("shared_original_sysv_" + phase,ORIGINAL)
    module = importlib.util.module_from_spec(spec)
    exec(compile(source,str(ORIGINAL),"exec",dont_inherit=True,optimize=0),module.__dict__)
    result = module.qualify(argparse.Namespace(upstream=Path(upstream),first=Path(first),
        second=Path(second),reference=Path(reference),output=Path(output)))
    again,proof_again = derive(phase)
    need(again == source and proof_again == proof, "whole receipt-only derived source unchanged")
    return result,proof
