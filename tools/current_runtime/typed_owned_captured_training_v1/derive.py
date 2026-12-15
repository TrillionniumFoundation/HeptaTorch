"""Derive the captured2299 coordinator and invert its complete owned2269 parent."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "typed_owned_training_v1"
PARENT_DERIVER_SHA = "7c8d5b5a59e251996381d0b52d67b60c6f603b0b261746819d579bd98c95c5d8"
PARENT_WRAPPER_SHA = "90470eed6e40acf302848a08b7de1e9d47e5f956f1947ff20c306caba89ce146"
PARENT_BODY_SHA = "47bb1c2e45b143797444680205148b9cf10da61213f65103e93b082055220150"
PARENT_NATIVE_SHA = "57fe4026215d8a24b922610c697a07c1e6396948adea6fdd783570284d29c126"
NATIVE_SHA = "89c26eeadfc56d7c0c41b321f5ea43c6bb085a65260c965b8382c1a79f38d61f"
SOURCE_SHA = "ed8272fe5c1fd35f5cf494f69305d04eb237660f96dacd5d56c865bb52d3c0b3"


def derive():
    path = PARENT / "derive.py"
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PARENT_DERIVER_SHA
    assert hashlib.sha256((PARENT / "build.py").read_bytes()).hexdigest() == PARENT_WRAPPER_SHA
    spec = importlib.util.spec_from_file_location("complete_owned2269_coordinator", path)
    parent = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), parent.__dict__)
    original, inherited = parent.derive()
    assert inherited["complete_original_inverse"]
    assert hashlib.sha256(original).hexdigest() == PARENT_BODY_SHA
    stages = '''    ("weight_decay", "typed_owned_sgd_weight_decay_v1", 2275,
     "f31230b6b81658a790ec9a23d5edcf7d9794834565eba62ac04abd6766a0bbf0"),
    ("checked_alpha", "typed_sgd_alpha_checked_v1", 2278,
     "aedf15d0d485c431c109626d98490045dc1634cc181ba2a7f2c1244c7cb1e5ad"),
    ("captured", "typed_owned_sgd_captured_v1", 2299,
     "ed8272fe5c1fd35f5cf494f69305d04eb237660f96dacd5d56c865bb52d3c0b3"),
'''
    mode_check = '''        bind(registry / "request-modes.json")
        run("request-mode-registry", registry / "check_modes.py",
            ["--runtime", parent, "--require", "--output", output / "request-mode-registry.json"])
        mode_report = child_report("request-mode-registry", output / "request-mode-registry.json",
                                   "PASS_REGISTERED_REQUEST_MODE_RUNTIME_SOURCE")
        need(mode_report["runtime"]["present"] and mode_report["runtime"]["functions"] == 2299,
             "complete captured mode registered on final source")
'''
    edits = [
        (')\nTOOLS = {', stages + ')\nTOOLS = {'),
        ('heptatorch.typed-owned-training-build.v1', 'heptatorch.typed-owned-captured-training-build.v1'),
        ('        bind(HERE / "derive.py")\n',
         '        bind(HERE / "derive.py")\n'
         '        bind(CURRENT / "typed_owned_training_v1/derive.py", "' + PARENT_DERIVER_SHA + '")\n'
         '        bind(CURRENT / "typed_owned_training_v1/build.py", "' + PARENT_WRAPPER_SHA + '")\n'),
        ('        partition = CURRENT / "integrated_is_set_to1317_v1"\n',
         mode_check + '        partition = CURRENT / "integrated_is_set_to1317_v1"\n'),
        ('"typed-owned-sgd-combined2269-v1", "--prefix", "hiatosgdc"',
         '"typed-owned-captured2299", "--prefix", "captured2299"'),
        (PARENT_NATIVE_SHA, NATIVE_SHA),
        ('complete reproduced owned-training native image', 'complete reproduced captured-training native image'),
        ('native_report["units_planned"] == 41', 'native_report["units_planned"] == 42'),
        ('len(native_report["processes"]) == 42', 'len(native_report["processes"]) == 43'),
        ('complete fresh forty-one-unit native application', 'complete fresh forty-two-unit native application'),
        ('PASS_TYPED_OWNED_TRAINING_NATIVE_BUILD_ONLY', 'PASS_TYPED_OWNED_CAPTURED_TRAINING_NATIVE_BUILD_ONLY'),
        ('functions=count, units=41, final_compile_link_processes=42',
         'functions=count, units=42, final_compile_link_processes=43'),
        ('FAIL_TYPED_OWNED_TRAINING_BUILD', 'FAIL_TYPED_OWNED_CAPTURED_TRAINING_BUILD'),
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
    return actual, dict(schema="heptatorch.typed-owned-captured-training.coordinator-derivation.v1",
        original_sha256=PARENT_BODY_SHA, derived_sha256=hashlib.sha256(actual).hexdigest(),
        parent_wrapper_sha256=PARENT_WRAPPER_SHA, parent_deriver_sha256=PARENT_DERIVER_SHA,
        complete_original_inverse=True, inherited_coordinator_derivation=inherited,
        explicit_edits=[dict(before=a, after=b, count=1) for a, b in edits],
        inherited_process_input_registry_and_cold_build_predicates_preserved=True,
        nested_new_session_timeout_cleanup_limitation_unchanged=True,
        added_final_request_mode_registry_check=True, numerical_qualification_transferred=False)
