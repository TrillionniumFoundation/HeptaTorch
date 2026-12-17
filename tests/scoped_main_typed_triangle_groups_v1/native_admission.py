"""Admit the actual typed2877 double-cold image and every unchanged groups producer."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "384f49f24c58b0fdbc2ce9bbca1063fce1fee9751779ab1d85569417ab3fe6bf":
    raise AssertionError("whole typed2877 groups file and CodeType custody")
_spec = importlib.util.spec_from_file_location("typed2877_groups_common", _path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _path.read_bytes() != _raw:
    raise AssertionError("whole groups common changed during import")
legacy = common.load(ROOT / "tests/typed_triangle_session_groups_v1/native_admission.py",
    "typed2877_unchanged_groups_source_inventory",
    "876dc84625c623989ceac37b1a4690fcbb815ca6b9224a1528149159cb4dc5fa")
reference = legacy.reference
need, load, sha, canonical = reference.need, reference.load, reference.sha, reference.canonical
cold_binding = common.load(HERE / "cold_binding.py", "typed2877_complete_double_cold_reader",
    "134e593e080991b4a239126702b0860b0f091efcfa96a4702fe7d7e07d0916f9")
SOURCE = dict(bytes=9367458, sha256="fbf4f7c377506a0955b6d92794b6587fceffa585b756cf1fbfcb718e27d4b1ab")


def producer_paths():
    inventory = common.source_inventory()
    original = {path.relative_to(ROOT).as_posix() for path in legacy.producer_paths()}
    need(original <= set(inventory),
         "every complete original numerical, transport, reference and source producer is retained")
    return sorted(ROOT / name for name in inventory)


def source_inventory(inputs):
    original = legacy.source_inventory(inputs)
    current = common.source_inventory()
    need(all(current.get(path) == fact for path, fact in original.items()),
         "all original complete groups source identities preserved without replacement")
    result = {}
    for relative, expected in current.items():
        result[relative] = reference.byte_identity(inputs.read(ROOT / relative, expected))
    need(set(result) == {path.relative_to(ROOT).as_posix() for path in producer_paths()},
         "complete original and typed2877 producer census")
    return dict(sorted(result.items()))


def binding_census(predicates):
    return dict(schema="heptatorch.scoped-main-typed-triangle.groups-binding-code.v1",
        complete_original_source_binding=legacy.binding_census(predicates),
        actual_original_admission=predicates.assert_actual_module(legacy),
        actual_current_common=predicates.assert_actual_module(common),
        actual_complete_current_cold_reader=predicates.assert_actual_module(cold_binding),
        actual_exact_physical_schemas=predicates.assert_actual_module(cold_binding.physical),
        original_numerical_or_native_qualification_transferred=False)


def bind(binary, candidate_path):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "unoptimized isolated CPython3.12 complete admission")
    binary = Path(binary).resolve(strict=True)
    candidate_path = Path(candidate_path).resolve(strict=True)
    need(candidate_path.name == "result.json" and candidate_path.parent.name == "native-pair",
         "complete actual new double-cold native result")
    root = candidate_path.parent.parent
    need(binary == root / "native-pair/a/native/heptatorch",
         "the selected complete production ELF is cold a from this actual pair")
    inputs = reference.Inputs()
    current_sources = source_inventory(inputs)
    physical_inputs = common.Inputs()
    for name, expected in current_sources.items():
        physical_inputs.read(ROOT / name, expected)
    for path in (binary, candidate_path, root / "admission/source-check.json",
                 root / "admission/composed/source-admission.json"):
        physical_inputs.read(path)
    admission = cold_binding.admit(root)
    need(admission["schema"] == "heptatorch.scoped-main-typed-triangle.groups-cold-admission.v1"
         and admission["status"] == "PASS_COMPLETE_CURRENT_TYPED2877_SOURCE_AND_BOTH_COLD_BUILDS"
         and admission["runtime"] == str(binary) and admission["cold_root"] == str(root)
         and admission["functions"] == 2877 and admission["source"] == SOURCE
         and admission["selected_application_image"] == "a"
         and admission["same_byte_independent_image_b_admitted"] is True
         and admission["native_executed_by_reader"] is False
         and admission["compiler_executed_by_reader"] is False
         and admission["actual_application_qualification"] is False
         and admission["public_qualification"] == "HOLD",
         "whole new actual cold admission without transferring an earlier image's qualification")
    candidate = inputs.json(candidate_path)
    source_check = inputs.json(root / "admission/source-check.json")
    source_admission = inputs.json(root / "admission/composed/source-admission.json")
    need(candidate == admission["original_native_report"]
         and source_check["schema"] == "heptatorch.scoped-main-typed-triangle.source-check.v1"
         and source_check["status"] == "PASS_COMPLETE_TYPED_SUCCESSOR_SOURCE_GATE_ONLY"
         and source_check["source"] == SOURCE and source_check["functions"] == 2877
         and source_check["source_only"] is True
         and source_check["native_executed"] is False
         and source_check["functional_qualification"] is False
         and source_check["public_qualification"] == "HOLD",
         "complete current source gate and native pair report remain distinct from groups qualification")
    additions = {"input_paths", "complete_source_copies", "complete_candidate_path", "producer",
                 "complete_partition_manifest", "complete_partition_files"}
    need(additions <= set(source_admission)
         and {key:value for key,value in source_admission.items() if key not in additions}
             == source_check["complete_source_admission"],
         "entire actual constructor proof equals the independent checker before its exact CLI additions")
    image = reference.byte_identity(inputs.read(binary, admission["native"]))
    need(image == admission["native"]
         and source_inventory(inputs) == current_sources,
         "whole admitted executable and complete original/current producers remain unchanged")
    complete_inputs = inputs.recheck()
    return dict(schema="heptatorch.scoped-main-typed-triangle.groups-native-admission.v1",
        profile="scoped-main-typed-triangle-groups-v1", functions=2877, units=55,
        source_sha256=SOURCE["sha256"], native_sha256=image["sha256"], binary=image,
        selected_binary=str(binary), candidate_path=str(candidate_path),
        candidate_identity=reference.identity(candidate_path),
        complete_current_double_cold_admission=admission,
        complete_current_source_check=source_check,
        complete_current_constructor_admission=source_admission,
        complete_producers=current_sources, complete_inputs=complete_inputs,
        complete_physical_inputs=physical_inputs.finish(),
        all_inputs_unchanged=True, native_executed_by_reader=False,
        compiler_executed_by_reader=False, Torch_executed_by_reader=False,
        old_native_qualification_transferred=False, public_qualification="HOLD")
