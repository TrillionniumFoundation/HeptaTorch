#!/usr/bin/env python3
"""Retain the complete successful shared and scalar gates with fresh reader receipts only."""
import argparse
import hashlib
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHARED = ROOT / "tests/public_dtype_shared_linker_v1/readback.py"
SCALAR = ROOT / "tests/public_dtype_sysv_v1/readback.py"
PINS = {
    "shared": dict(bytes=26927, sha256="b6dff93eee4379dce9e6f64a842c8c2fdd1ba689b623b703656ce3d65035e68f"),
    "scalar": dict(bytes=20103, sha256="fa3a54344c90cc0c90cb3d4662b4cf86ecdf8876bfd96855b47e9fd36aea4b55"),
}
PHASES = ("before", "after", "final")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def changed(original, edits):
    current, positions = original, []
    for before, after in edits:
        need(current.count(before) == 1, "one complete parent receipt-only source edit")
        at = current.index(before)
        positions.append(at)
        current = current[:at] + after + current[at+len(before):]
    reverse = current
    for (before, after), at in reversed(list(zip(edits, positions))):
        need(reverse[at:at+len(after)] == after, "whole positioned parent source inverse")
        reverse = reverse[:at] + before + reverse[at+len(after):]
    need(reverse == original, "every original parent source byte restored")
    return current


def derive_scalar(phase):
    need(phase in PHASES, "one explicit argument-runtime scalar readback phase")
    original = SCALAR.read_bytes()
    need(identity(original) == PINS["scalar"], "entire frozen scalar qualifier")
    label = "layout-memory-format-arguments-" + phase
    edits = [
        (b'reference.read(args.reference,"after-native")',
         ('reference.read(args.reference,"' + label + '")').encode()),
        (b'"after-native-original-pure.json"',
         ('"' + label + '-original-pure.json"').encode()),
    ]
    result = changed(original, edits)
    return result, dict(schema="heptatorch.public-dtype.arguments.scalar-receipt-inverse.v1",
        phase=phase, original=PINS["scalar"], receiving=identity(result),
        edits=[dict(before=a.decode(), after=b.decode()) for a,b in edits],
        whole_inverse=True, original_numeric_raw_private_and_Owner_predicates_unchanged=True)


def qualify_scalar(phase, upstream, first, second, reference, output):
    raw, proof = derive_scalar(phase)
    spec = importlib.util.spec_from_file_location("arguments_parent_scalar_" + phase, SCALAR)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(SCALAR), "exec", dont_inherit=True, optimize=0), module.__dict__)
    result = module.qualify(argparse.Namespace(upstream=Path(upstream), first=Path(first),
        second=Path(second), reference=Path(reference), output=Path(output)))
    need(derive_scalar(phase) == (raw,proof), "entire scalar receipt adapter unchanged")
    return result, proof


def derive_shared(phase):
    need(phase in PHASES, "one explicit argument-runtime full shared readback phase")
    original = SHARED.read_bytes()
    need(identity(original) == PINS["shared"], "entire frozen shared qualifier")
    before = b'final_parent,final_inverse = parent.qualify("final",upstream,first,second,reference,final_parent_path)'
    after = ('final_parent,final_inverse = _arguments_scalar_parent("' + phase
             + '",upstream,first,second,reference,final_parent_path)').encode()
    result = changed(original, [(before,after)])
    return result, dict(schema="heptatorch.public-dtype.arguments.shared-receipt-inverse.v1",
        phase=phase, original=PINS["shared"], receiving=identity(result),
        edits=[dict(before=before.decode(), after=after.decode())], whole_inverse=True,
        original_full_flat_Owner_ELF_loader_reference_and_population_predicates_unchanged=True,
        scalar_adapter=derive_scalar(phase)[1])


def qualify(phase, upstream, first, second, reference, application, output):
    raw, proof = derive_shared(phase)
    spec = importlib.util.spec_from_file_location("arguments_parent_shared_" + phase, SHARED)
    module = importlib.util.module_from_spec(spec)
    module.__dict__["_arguments_scalar_parent"] = qualify_scalar
    exec(compile(raw, str(SHARED), "exec", dont_inherit=True, optimize=0), module.__dict__)
    result = module.qualify(argparse.Namespace(upstream=Path(upstream), first=Path(first),
        second=Path(second), reference=Path(reference), application=Path(application),
        output=Path(output)))
    need(derive_shared(phase) == (raw,proof), "entire shared receipt adapter unchanged")
    return result, proof
