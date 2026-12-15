"""Preserve complete owned2269 integration predicates on the exact captured2299 image."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "typed_owned_training_v1"
PARENT_DERIVER_SHA = "eb0ce8fa1b77121484dd959964ccf4c6a78fdca8bfbd3e5902f17042668a4fc6"
PARENT_WRAPPER_SHA = "0fd3c1475e24a77c65cd494405bfdd7ca6a6741def0f6d2f83e3ea749a04d3c3"
PARENT_BODY_SHA = "5ccc8a564b15f96cb54bf33c2902b875d7fbd2ba757d771cf768322a199ef727"
PARENT_OWNED_SHA = "05f85bf747a375e17d1888f70548b19663779d36d64e4ab3434e0f6099dad585"
PARENT_NATIVE_SHA = "57fe4026215d8a24b922610c697a07c1e6396948adea6fdd783570284d29c126"
NATIVE_SHA = "89c26eeadfc56d7c0c41b321f5ea43c6bb085a65260c965b8382c1a79f38d61f"
SOURCE_SHA = "ed8272fe5c1fd35f5cf494f69305d04eb237660f96dacd5d56c865bb52d3c0b3"


def transform(original, edits):
    actual = original
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        assert actual.count(a) == count and b not in actual, before
        actual = actual.replace(a, b)
    inverse = actual
    for before, after, count in reversed(edits):
        assert inverse.count(after.encode()) == count, after
        inverse = inverse.replace(after.encode(), before.encode())
    assert inverse == original
    return actual, dict(original_sha256=hashlib.sha256(original).hexdigest(),
        derived_sha256=hashlib.sha256(actual).hexdigest(), complete_original_inverse=True,
        explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in edits])


def derive():
    path = PARENT / "derive.py"
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PARENT_DERIVER_SHA
    assert hashlib.sha256((PARENT / "verify.py").read_bytes()).hexdigest() == PARENT_WRAPPER_SHA
    spec = importlib.util.spec_from_file_location("complete_owned2269_gate", path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    original, inherited = module.derive()
    assert inherited["complete_original_inverse"]
    assert hashlib.sha256(original).hexdigest() == PARENT_BODY_SHA
    edits = [
        ('184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839', SOURCE_SHA, 1),
        ('("application", "evidence", "owned-evidence", "output")',
         '("application", "evidence", "owned-evidence", "captured-evidence", "output")', 1),
        ('PASS_TYPED_OWNED_TRAINING_NATIVE_BUILD_ONLY', 'PASS_TYPED_OWNED_CAPTURED_TRAINING_NATIVE_BUILD_ONLY', 1),
        ('== 2269', '== 2299', 3),
        ('app["units"] == 41', 'app["units"] == 42', 1),
        ('app["final_compile_link_processes"] == 42', 'app["final_compile_link_processes"] == 43', 1),
        ('build["units_planned"] == 41', 'build["units_planned"] == 42', 1),
        ('len(build["processes"]) == 42', 'len(build["processes"]) == 43', 1),
        ('    need(identity(application / "native/heptatorch") == native\n',
         '    captured = CAPTURED_GATES.verify(args.captured_evidence.resolve(strict=True), evidence, native,\n'
         '        load, matches, identity, need, private, before["prefix"] if private else None, OWNED_GATES)\n'
         '    need(identity(application / "native/heptatorch") == native\n', 1),
        ('heptatorch.typed-owned-training.integration.v1', 'heptatorch.typed-owned-captured-training.integration.v1', 1),
        ('PASS_TYPED_OWNED_TRAINING_PRIVATE_REFERENCE', 'PASS_TYPED_OWNED_CAPTURED_TRAINING_PRIVATE_REFERENCE', 1),
        ('PASS_TYPED_OWNED_TRAINING_OBSERVED_TORCH', 'PASS_TYPED_OWNED_CAPTURED_TRAINING_OBSERVED_TORCH', 1),
        ('functions=2269', 'functions=2299', 1),
        ('owned_optimizer_scope=owned, gate_derivation=GATE_DERIVATION,',
         'owned_optimizer_scope=owned, captured_optimizer_scope=captured, gate_derivation=GATE_DERIVATION,', 1),
    ]
    actual, proof = transform(original, edits)
    proof.update(schema="heptatorch.typed-owned-captured-training.gate-derivation.v1",
        inherited_derivation=inherited, parent_deriver_sha256=PARENT_DERIVER_SHA,
        parent_wrapper_sha256=PARENT_WRAPPER_SHA,
        all_original_ancestor_numerical_owner_and_private_reference_predicates_preserved=True,
        added_complete_captured96_qualification=True, previous_pass_transferred=False)
    return actual, proof


def derive_owned():
    original = (PARENT / "owned_gates.py").read_bytes()
    assert hashlib.sha256(original).hexdigest() == PARENT_OWNED_SHA
    edits = [
        ('bytes=8671232', 'bytes=8781824', 1),
        (PARENT_NATIVE_SHA, NATIVE_SHA, 1),
        ('combined2269', 'captured2299', 5),
        ('need(len(rows) == case["owner_observations"] == count_per_case, "whole per-case raw Owner list")',
         'need(len(rows) == case["owner_observations"] and\n'
         '             (count_per_case is None or len(rows) == count_per_case), "whole per-case raw Owner list")', 1),
    ]
    body, proof = transform(original, edits)
    proof.update(schema="heptatorch.typed-owned-captured-training.owned-gate-derivation.v1",
        old_fixed_count_defaults_preserved=True, new_variable_count_captured_population=True,
        complete_physical_owner_and_block_checks_preserved=True, previous_pass_transferred=False)
    return body, proof
