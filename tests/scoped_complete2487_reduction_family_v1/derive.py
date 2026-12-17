"""Execute the whole inherited supervisor with one complete selected reduction family."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE_SHA = "8305d1550ffbfe974c61426c527d560bf59831edb54d299335b058cadbe435e3"
COMPILE_FILENAME = str(ROOT / "tests/scoped_complete2487_reduction_family_v1/run.py") + ":complete-selected-family"


def need(ok, reason):
    if not ok:
        raise AssertionError("complete selected-family coordinator: " + reason)


def source_module():
    path = HERE / "sources.py"
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == SOURCE_SHA, "entire fixed family source constructor")
    specification = importlib.util.spec_from_file_location("reduction_family_complete_source", path)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    need(path.read_bytes() == raw, "complete family source constructor unchanged through import")
    return module


def derive():
    source = source_module()
    originals, current, proof = source.derive()
    original, derived = originals["driver"], current["driver"]
    whole = dict(schema="heptatorch.reduction-scoped-complete2487.family-complete-coordinator-inverse.v1",
        original_path="tests/legacy_autograd_session_reduction_family_v1/run.py",
        original_virtual_source_constructor="tests/legacy_autograd_session_reduction_family_v1/sources.py",
        original=source.identity(original), derived=source.identity(derived),
        complete_entire_source_inverse=proof,
        unchanged_complete_functions=proof["complete_derivations"]["driver"]["preserved_complete_functions"],
        original_complete_eighteen_stage_driver_preserved_by_inverse=True,
        complete_private_before_and_after_physical_predicates_unchanged=True,
        all_original_supervision_cleanup_and_native_deadlines_unchanged=True,
        original_selected_family_stages={"all":3,"dim":5,"multi":5,"int32":5}, private_reference_gates=2,
        other_families_executed_here=False, old_numerical_qualification_transferred=False,
        source_only=True)
    need(len(whole["unchanged_complete_functions"]) == 10,
         "all nine original supervision/custody bodies and the complete original reduction budget wrapper")
    return original, derived, whole


def module(location):
    location = Path(location).resolve(strict=True)
    _, derived, proof = derive()
    value = types.ModuleType("complete_selected_reduction-scoped-complete2487_family")
    value.__file__ = str(location)
    value._REDUCTION_DRIVER_DERIVATION = proof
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
