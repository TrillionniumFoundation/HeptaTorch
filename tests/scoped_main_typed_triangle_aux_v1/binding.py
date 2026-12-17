"""Retain the entire physical typed2877 admission in one fresh-job native and pure replay."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "462a42e9626f9c15dab8b1be43efbc3aaa4c211dd5e7f2882885354407504a8f":
    raise AssertionError("whole auxiliary common source")
_spec = importlib.util.spec_from_file_location("typed2877_auxiliary_full_physical_binding_common", _path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _path.read_bytes() != _raw:
    raise AssertionError("whole common changed during binding import")
need, canonical = common.need, common.canonical
SOURCE = dict(bytes=9367458, sha256="fbf4f7c377506a0955b6d92794b6587fceffa585b756cf1fbfcb718e27d4b1ab")
BUILD_KEYS = {
    "schema", "profile", "functions", "units", "source_sha256", "native_sha256", "binary",
    "selected_binary", "candidate_path", "candidate_identity", "complete_current_double_cold_admission",
    "complete_current_source_check", "complete_current_constructor_admission", "complete_producers",
    "complete_inputs", "all_inputs_unchanged", "native_executed_by_reader", "compiler_executed_by_reader",
    "Torch_executed_by_reader", "old_native_qualification_transferred", "public_qualification",
}


def content_build(physical):
    need(type(physical) is dict and set(physical) == BUILD_KEYS,
         "exact complete current admission fields with no unlisted or absent field")
    cold = physical["complete_current_double_cold_admission"]
    need(physical["schema"] == "heptatorch.scoped-main-typed-triangle.auxiliary-native-admission.v1"
         and physical["profile"] == "scoped-main-typed-triangle-auxiliary-v1"
         and type(physical["functions"]) is int and physical["functions"] == 2877
         and type(physical["units"]) is int and physical["units"] == 55
         and physical["source_sha256"] == SOURCE["sha256"]
         and cold["source"] == SOURCE and cold["functions"] == 2877
         and cold["schema"] == "heptatorch.scoped-main-typed-triangle.auxiliary-cold-admission.v1"
         and cold["status"] == "PASS_COMPLETE_CURRENT_TYPED2877_SOURCE_AND_BOTH_COLD_BUILDS"
         and physical["binary"] == cold["native"]
         and physical["native_sha256"] == physical["binary"]["sha256"]
         and physical["selected_binary"] == cold["runtime"]
         and physical["candidate_path"] == str(Path(cold["cold_root"]) / "native-pair/result.json")
         and physical["all_inputs_unchanged"] is True
         and all(physical[key] is False for key in
             ("native_executed_by_reader", "compiler_executed_by_reader",
              "Torch_executed_by_reader", "old_native_qualification_transferred"))
         and physical["public_qualification"] == "HOLD",
         "exact admitted current source/image and honest reader scope")
    result = json.loads(canonical(physical))
    need(result == physical, "every source, object, process, mode and physical stat field retained")
    return result


def require_same_content(recorded, current):
    left, right = content_build(recorded), content_build(current)
    need(left == right, "entire same-job physical native and pure admissions are identical")
    return right


def require_local(before, after):
    need(before == after, "whole local physical admission remains identical before and after")
    need(content_build(before) == content_build(after), "full content view retains the whole local receipt")
    return before


def scope():
    return dict(schema="heptatorch.scoped-main-typed-triangle.auxiliary-full-physical-scope.v1",
        typed_outer_keys=sorted(BUILD_KEYS), same_job_only=True,
        full_physical_receipts_required=True, exact_removed_stat_keys=[],
        transformed_fields=[], exact_local_before_after_equality_required=True,
        whole_local_admit_reexecution_required=True,
        complete_input_and_cold_bytes_hashes_modes_and_stats_preserved=True,
        numerical_Owner_reference_and_process_records_projected=False,
        generic_recursive_field_removal=False, native_executed=False, Torch_executed=False)
