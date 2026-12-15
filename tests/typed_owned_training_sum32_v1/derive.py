"""Admit the complete original Sum32 runner, worker and build binding for2269."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINALS = {
    "binding": ("tests/typed_training_v1/binding.py", "ca63c9a08f835b42c25c1880d0fe8f8122e047b55c6de312256f7459e92fcd58"),
    "run": ("tests/typed_training_sum32_v1/run.py", "5dba71f0d435bbcb8b3c24091501269fb71bc05d9bfbb8094052f13e3e47b7be"),
    "worker": ("tests/typed_training_sum32_v1/worker.py", "a545f233103d1fd3740f4eb8d55cc82ae459814cfe56fe6c1afd07797e8721c4"),
}


def derive(kind):
    spelling, expected = ORIGINALS[kind]
    path = ROOT / spelling
    original = path.read_bytes()
    assert hashlib.sha256(original).hexdigest() == expected
    if kind == "binding":
        edits = [
            ("2210", "2269", 7),
            ("d7b20a8b3d5e8be8a624177733eb0f260b6ea24999b7838ded006b870c910d58",
             "184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839", 1),
            ("3a5eacb3972e825db55d274d13e439240b6d07e3581378c523230fffd2457b73",
             "57fe4026215d8a24b922610c697a07c1e6396948adea6fdd783570284d29c126", 1),
            ('proof["compiler_linker_processes"] == 41', 'proof["compiler_linker_processes"] == 42', 1),
            ("== 40", "== 41", 3), ("units=40", "units=41", 1),
            ("forty cold compilation units", "forty-one cold compilation units", 1),
            ("PASS_TYPED_TRAINING_NATIVE_BUILD_ONLY", "PASS_TYPED_OWNED_TRAINING_NATIVE_BUILD_ONLY", 1),
            ('    inputs.read(Path(__file__).resolve())\n',
             '    inputs.read(Path(__file__).resolve())\n    inputs.read(DERIVATION_FILE)\n'
             '    inputs.read(DERIVED_ORIGINAL_PATH, dict(sha256=DERIVATION_PROOF["original_sha256"]))\n', 1),
            ('native_executed=False, numerical_qualification_transferred=False,',
             'native_executed=False, numerical_qualification_transferred=False, derivation=DERIVATION_PROOF,', 1),
        ]
    else:
        edits = [
            ("2210", "2269", 2),
            ('"tests/typed_training_v1/binding.py"', '"tests/typed_owned_training_sum32_v1/binding.py"', 1),
            ("heptatorch.typed-training.original-sum32", "heptatorch.typed-owned-training.original-sum32", 1),
        ]
        if kind == "run":
            edits += [
                ('    try:\n        for path in (Path(__file__), HERE / "worker.py", source_path):',
                 '    try:\n        inputs.bind(DERIVATION_FILE)\n'
                 '        inputs.bind(DERIVED_ORIGINAL_PATH, DERIVATION_PROOF["original_sha256"])\n'
                 '        for path in (Path(__file__), HERE / "worker.py", source_path):', 1),
                ('                  cases=32, reference_events=626, completed_cases=0,',
                 '                  cases=32, reference_events=626, completed_cases=0, derivation=DERIVATION_PROOF,', 1),
                ("PASS_ALL_ORIGINAL_SUM32_ON_TYPED_TRAINING2269", "PASS_ALL_ORIGINAL_SUM32_ON_TYPED_OWNED_TRAINING2269", 1),
            ]
        else:
            edits += [
                ('        inputs.bind(Path(__file__))\n',
                 '        inputs.bind(Path(__file__))\n        inputs.bind(DERIVATION_FILE)\n'
                 '        inputs.bind(DERIVED_ORIGINAL_PATH, DERIVATION_PROOF["original_sha256"])\n', 1),
                ('                 index=args.case_index, original_worker_sha256=ORIGINAL_SHA,',
                 '                 index=args.case_index, original_worker_sha256=ORIGINAL_SHA, derivation=DERIVATION_PROOF,', 1),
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
    return actual, dict(schema="heptatorch.owned2269.original-sum32-derivation.v1", kind=kind,
        original_path=spelling, original_sha256=expected,
        derived_sha256=hashlib.sha256(actual).hexdigest(), complete_original_inverse=True,
        explicit_edits=[dict(before=a, after=b, count=n) for a, b, n in edits],
        original_numerical_owner_process_and_reference_predicates_unchanged=True,
        previous_pass_transferred=False), path
