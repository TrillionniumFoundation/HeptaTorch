"""Extend the complete ancestor integration gate with explicitly admitted gates."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "typed_training_v1/verify.py"
ORIGINAL_SHA = "6e7b8b9a467be4e0945392782a53d9ba67851af662eea1c28729621e5d95612b"


def derive():
    original = ORIGINAL.read_bytes()
    assert hashlib.sha256(original).hexdigest() == ORIGINAL_SHA
    edits = [
        ('d7b20a8b3d5e8be8a624177733eb0f260b6ea24999b7838ded006b870c910d58',
         '184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839', 1),
        ('("application", "evidence", "output")', '("application", "evidence", "owned-evidence", "output")', 1),
        ('    app = load("application", application / "report.json")',
         '    for path in INTEGRATOR_INPUTS:\n        matches(path, identity(path))\n\n'
         '    app = load("application", application / "report.json")', 1),
        ('PASS_TYPED_TRAINING_NATIVE_BUILD_ONLY', 'PASS_TYPED_OWNED_TRAINING_NATIVE_BUILD_ONLY', 1),
        ('== 2210', '== 2269', 3),
        ('app["units"] == 40', 'app["units"] == 41', 1),
        ('app["final_compile_link_processes"] == 41', 'app["final_compile_link_processes"] == 42', 1),
        ('build["units_planned"] == 40', 'build["units_planned"] == 41', 1),
        ('len(build["processes"]) == 41', 'len(build["processes"]) == 42', 1),
        ('    need(identity(application / "native/heptatorch") == native\n',
         '    owned = OWNED_GATES.verify(args.owned_evidence.resolve(strict=True), evidence, native,\n'
         '        load, matches, identity, need, private, before["prefix"] if private else None)\n'
         '    need(identity(application / "native/heptatorch") == native\n', 1),
        ('heptatorch.typed-training.integration.v1', 'heptatorch.typed-owned-training.integration.v1', 1),
        ('PASS_TYPED_TRAINING_PRIVATE_REFERENCE', 'PASS_TYPED_OWNED_TRAINING_PRIVATE_REFERENCE', 1),
        ('PASS_TYPED_TRAINING_OBSERVED_TORCH', 'PASS_TYPED_OWNED_TRAINING_OBSERVED_TORCH', 1),
        ('functions=2210', 'functions=2269', 1),
        ('functional_sgd_step_only=True, owned_optimizer_state_qualified=False,',
         'functional_sgd_step_only=False, owned_optimizer_state_qualified=True,\n'
         '                   owned_optimizer_scope=owned, gate_derivation=GATE_DERIVATION,', 1),
        ('momentum_weight_decay_and_fused_variants_qualified=False,',
         'momentum_qualified=True, maximize_qualified=True,\n'
         '                   weight_decay_dampening_nesterov_and_fused_qualified=False,', 1),
    ]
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
    return actual, dict(schema="heptatorch.typed-owned-training.gate-derivation.v1",
        original_sha256=ORIGINAL_SHA, derived_sha256=hashlib.sha256(actual).hexdigest(),
        complete_original_inverse=True,
        explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in edits],
        all_original_ancestor_numerical_owner_and_private_reference_predicates_preserved=True,
        previous_pass_transferred=False)
