"""Execute the whole inherited supervisor with one complete selected bitwise family."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE_SHA = "02bfe69f79a9f56bec7ab9deeccfca28a91ab3092a0f8c6454ba2e2d7f4469bb"
COMPILE_FILENAME = str(ROOT / "tests/scoped_complete2487_bitwise_family_v1/run.py") + ":complete-bitwise-legacy2487-family"


def need(ok, reason):
    if not ok:
        raise AssertionError("complete selected-family coordinator: " + reason)


def source_module():
    path = HERE / "sources.py"
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == SOURCE_SHA, "entire fixed family source constructor")
    specification = importlib.util.spec_from_file_location("binary_family_complete_source", path)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    need(path.read_bytes() == raw, "complete family source constructor unchanged through import")
    return module


def derive():
    source = source_module()
    originals, current, proof = source.derive()
    original, derived = originals["driver"], current["driver"]
    whole = dict(schema="heptatorch.scoped-complete2487.bitwise.family-complete-coordinator-inverse.v1",
        original_virtual_constructor="tests/legacy_autograd_session_bitwise_family_v1/derive.py",
        original_wrapper_path="tests/legacy_autograd_session_bitwise_family_v1/run.py",
        original=source.identity(original), derived=source.identity(derived),
        complete_entire_source_inverse=proof,
        unchanged_complete_functions=proof["complete_derivations"]["driver"]["preserved_complete_functions"],
        original_complete_binary_family_driver_preserved_by_inverse=True,
        only_bitwise_numerical_populations_execute_here=True,
        complete_private_before_and_after_physical_predicates_unchanged=True,
        all_original_supervision_cleanup_and_native_deadlines_unchanged=True,
        selected_bitwise_family_stages=3, private_reference_gates=2,
        other_family_executed_here=False, old_numerical_qualification_transferred=False,
        source_only=True)
    need(len(whole["unchanged_complete_functions"]) == 9, "all nine original supervisor and custody bodies")
    return original, derived, whole


def module(location):
    location = Path(location).resolve(strict=True)
    _, derived, proof = derive()
    value = types.ModuleType("complete_selected_bitwise2469_family")
    value.__file__ = str(location)
    value._BITWISE_DRIVER_DERIVATION = proof
    exec(compile(derived, COMPILE_FILENAME, "exec", dont_inherit=True, optimize=0), value.__dict__)
    source_module().live_code(value, derived, COMPILE_FILENAME)
    return value, proof


def execute(location):
    need(__debug__, "unoptimized entire family coordinator")
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output", type=Path, required=True)
    arguments, _ = parser.parse_known_args()
    location = Path(location).resolve(strict=True)
    original, derived, proof = derive()
    helper, wrapper = Path(__file__).read_bytes(), location.read_bytes()
    value, actual = module(location)
    need(actual == proof, "the exact complete admitted coordinator is the actual executed program")
    before = source_module().live_code(value, derived, COMPILE_FILENAME)
    try:
        value.main()
    finally:
        need(derive() == (original, derived, proof)
             and Path(__file__).read_bytes() == helper and location.read_bytes() == wrapper
             and source_module().live_code(value, derived, COMPILE_FILENAME) == before,
             "all original/derived source bytes and every actual CodeType field unchanged through execution")
        if arguments.output.is_dir():
            for name, raw in (
                ("original-coordinator.py", original), ("derived-coordinator.py", derived),
                ("coordinator-wrapper.py", wrapper), ("coordinator-constructor.py", helper),
                ("coordinator-source-inverse.json",
                 (json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())):
                with (arguments.output / name).open("xb") as stream:
                    stream.write(raw)
