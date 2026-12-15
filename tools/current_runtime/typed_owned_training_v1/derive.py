"""Derive the owned-training coordinator with a complete original byte inverse."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "typed_training_v1/build.py"
ORIGINAL_SHA = "3aeeda4b490059ad9acd1e342171b0f03da2018710978e00b698ed975dbf46c7"
NATIVE_SHA = "57fe4026215d8a24b922610c697a07c1e6396948adea6fdd783570284d29c126"

def derive():
    original = ORIGINAL.read_bytes()
    assert hashlib.sha256(original).hexdigest() == ORIGINAL_SHA
    stages = '''    ("owned", "typed_owned_sgd_v1", 2260,
     "f2e8090e6bc1ca5fe3ef21f9bae708970acc9ea2a08a919f539f0742458394ae"),
    ("combined", "typed_owned_sgd_combined_v1", 2269,
     "184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839"),
'''
    edits = [
        (')\nTOOLS = {', stages + ')\nTOOLS = {'),
        ('heptatorch.typed-training-build.v1', 'heptatorch.typed-owned-training-build.v1'),
        ('inputs={}, child_reports={}, sources={}, processes=[],',
         'inputs={}, child_reports={}, sources={}, processes=[], coordinator_derivation=COORDINATOR_DERIVATION,'),
        ('        bind(__file__)\n',
         '        bind(__file__)\n        bind(HERE / "derive.py")\n        bind(CURRENT / "typed_training_v1/build.py", "' + ORIGINAL_SHA + '")\n'),
        ('admission = child_report(label, output / label / "source-admission.json", "PASS_COMPLETE_SOURCE_INVERSE")',
         'admission = child_report(label, output / label / "source-admission.json", "PASS_BOTH_COMPLETE_BRANCH_INVERSES" if label == "combined" else "PASS_COMPLETE_SOURCE_INVERSE")'),
        ('                 "complete source inverse: " + label)\n',
         '                 "complete source inverse: " + label)\n            if label == "combined":\n                need(admission["complete_view2262_inverse"] and admission["complete_maximize2267_inverse"]\n                     and admission["branches_regenerated_from_declared_inputs"], "both complete owned-training branch inverses")\n'),
        ('"typed-empty-backward2210-v1", "--prefix", "hiatempty"',
         '"typed-owned-sgd-combined2269-v1", "--prefix", "hiatosgdc"'),
        ('native = identity(output / "native/heptatorch")\n',
         'native = identity(output / "native/heptatorch")\n        need(native["sha256"] == "' + NATIVE_SHA + '", "complete reproduced owned-training native image")\n'),
        ('native_report["units_planned"] == 40', 'native_report["units_planned"] == 41'),
        ('len(native_report["processes"]) == 41', 'len(native_report["processes"]) == 42'),
        ('complete fresh forty-unit native application', 'complete fresh forty-one-unit native application'),
        ('PASS_TYPED_TRAINING_NATIVE_BUILD_ONLY', 'PASS_TYPED_OWNED_TRAINING_NATIVE_BUILD_ONLY'),
        ('functions=count, units=40, final_compile_link_processes=41',
         'functions=count, units=41, final_compile_link_processes=42'),
        ('FAIL_TYPED_TRAINING_BUILD', 'FAIL_TYPED_OWNED_TRAINING_BUILD'),
    ]
    actual = original
    for before, after in edits:
        a, b = before.encode(), after.encode()
        assert actual.count(a) == 1 and b not in actual, before
        actual = actual.replace(a, b, 1)
    inverse = actual
    for before, after in reversed(edits):
        assert inverse.count(after.encode()) == 1, after
        inverse = inverse.replace(after.encode(), before.encode(), 1)
    assert inverse == original
    return actual, dict(schema="heptatorch.typed-owned-training.coordinator-derivation.v1",
        original_sha256=ORIGINAL_SHA, derived_sha256=hashlib.sha256(actual).hexdigest(),
        complete_original_inverse=True, explicit_edits=[dict(before=a, after=b, count=1) for a, b in edits],
        inherited_process_input_registry_and_cold_build_predicates_preserved=True,
        nested_new_session_timeout_cleanup_limitation_unchanged=True,
        numerical_qualification_transferred=False)
