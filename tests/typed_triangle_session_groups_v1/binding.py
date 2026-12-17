"""Explicit content-only comparison for complete typed admissions; retain physical receipts separately."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
import stat

ADAPTER_IDENTITY = dict(bytes=39857, sha256="7e262ba91ac09e72d4493d60e511b6e9e70d35899b500267ff8ff20b3d908ce1")
CURRENT = dict(bytes=7757912,sha256="af6ddda6f3773eb80327f56ac06f56ff83d754f3b84e3f3c63bfc887a30762fd")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)


def paired_content_receipt(physical):
    """Project only current input stat fields; keep the whole physical receipt beside this view."""
    expected_keys = {
        "schema", "status", "sides", "complete_input_bindings", "complete_cold_inventories",
        "unchanged_source_and_object_units", "changed_source_and_object_units",
        "complete_original_canonical_parent_derivation", "complete_legacy2487_base_derivation",
        "complete_objects_read", "native_compile_link_processes", "complete_original_image16_derivation",
        "complete_actual_build_implementation", "original_compiler_limits_unchanged",
        "original_stack_limits_unchanged", "native_executed_by_reader", "Torch_executed_by_reader",
        "old_runtime_qualification_transferred", "runtime_qualified", "public_qualification",
    }
    need(type(physical) is dict and set(physical) == expected_keys
         and physical["schema"] == "heptatorch.typed-view-coexistence.paired-build-admission.v1"
         and physical["status"] == "PASS_COMPLETE_EXPLICIT2492_PAIRED_SOURCE_FOUR_COLD_IMAGES_AND_ORIGINAL_BUILD_READERS",
         "exact complete shared admission result; no extra or missing fields")
    need(type(physical["complete_input_bindings"]) is dict and physical["complete_input_bindings"]
         and set(physical["sides"]) == set(physical["complete_cold_inventories"]) == {"parent", "candidate"},
         "complete nonempty input population and exactly both cold sides")
    stat_keys = {"st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink"}
    content_inputs = {}
    for path, row in physical["complete_input_bindings"].items():
        need(type(path) is str and Path(path).is_absolute()
             and type(row) is dict and set(row) == {"bytes", "sha256", "mode", "stat"}
             and type(row["bytes"]) is int and row["bytes"] >= 0
             and type(row["mode"]) is int and 0 <= row["mode"] <= 0o7777
             and type(row["sha256"]) is str and len(row["sha256"]) == 64
             and all(ch in "0123456789abcdef" for ch in row["sha256"])
             and type(row["stat"]) is dict and set(row["stat"]) == stat_keys
             and all(type(row["stat"][key]) is int for key in stat_keys)
             and stat.S_ISREG(row["stat"]["st_mode"])
             and row["stat"]["st_size"] == row["bytes"]
             and stat.S_IMODE(row["stat"]["st_mode"]) == row["mode"]
             and row["stat"]["st_nlink"] == 1 and row["stat"]["st_ino"] > 0,
             "every complete input has exact content/mode and seven-field physical custody")
        content_inputs[path] = {key: row[key] for key in ("bytes", "sha256", "mode")}
    for side, rows in physical["complete_cold_inventories"].items():
        need(type(rows) is dict and rows, "both complete nonempty cold inventories")
        root = Path(physical["sides"][side]["root"])
        for relative, row in rows.items():
            need(type(relative) is str and relative and not Path(relative).is_absolute()
                 and ".." not in Path(relative).parts and type(row) is dict
                 and set(row) == {"bytes", "sha256", "mode"}
                 and type(row["bytes"]) is int and row["bytes"] >= 0
                 and type(row["mode"]) is int and 0 <= row["mode"] <= 0o7777
                 and type(row["sha256"]) is str and len(row["sha256"]) == 64
                 and all(ch in "0123456789abcdef" for ch in row["sha256"])
                 and (str(root / relative) not in content_inputs or content_inputs[str(root / relative)] == row),
                 "every complete cold inventory entry equals its actual local input bytes/hash/mode")
    result = json.loads(canonical(physical))
    result["complete_input_bindings"] = content_inputs
    need(set(result) == set(physical)
         and all(result[key] == physical[key] for key in expected_keys - {"complete_input_bindings"}),
         "only the enumerated per-input physical stat mapping is projected")
    return result

BUILD_KEYS = {
    "schema", "profile", "functions", "units", "source_sha256", "native_sha256", "binary",
    "artifact", "complete_candidate", "complete_paired_build_admission", "actual_source_abi",
    "candidate_identity", "complete_producers", "complete_inputs", "all_inputs_unchanged",
    "old_native_qualification_transferred",
}


def content_build(physical):
    need(type(physical) is dict and set(physical) == BUILD_KEYS,
         "exact whole typed native-admission keys; no extra or missing fields")
    need(physical["schema"] == "heptatorch.typed-view-coexistence2492.complete-native-admission.v1"
         and physical["profile"] == "typed-view-coexistence2492-v1"
         and type(physical["functions"]) is int and physical["functions"] == 2492
         and type(physical["units"]) is int and physical["units"] == 44
         and physical["source_sha256"] == CURRENT["sha256"]
         and physical["binary"] == physical["complete_paired_build_admission"]["sides"]["candidate"]["native"]
         and physical["native_sha256"] == physical["binary"]["sha256"]
         and physical["all_inputs_unchanged"] is True
         and physical["old_native_qualification_transferred"] is False,
         "complete current source and actual native image, without transferring old qualification")
    stable = paired_content_receipt(physical["complete_paired_build_admission"])
    result = json.loads(json.dumps(physical, sort_keys=True, separators=(",", ":"), allow_nan=False))
    result["complete_paired_build_admission"] = stable
    need(all(result[key] == physical[key] for key in BUILD_KEYS
             if key != "complete_paired_build_admission"),
         "no typed source, ABI, artifact, process or numerical field is projected")
    return result


def require_same_content(recorded, current):
    left, right = content_build(recorded), content_build(current)
    need(left == right, "every admitted source, cold object, ELF, complete input and mode matches across restoration")
    return right


def require_local(before, after):
    need(before == after, "whole local physical admission remains identical before and after")
    need(content_build(before) == content_build(after), "explicit content view agrees with the whole local physical receipt")
    return before


def scope():
    return dict(schema="heptatorch.typed3104.explicit-build-content-scope.v1",
        complete_adapter=ADAPTER_IDENTITY,
        typed_outer_keys=sorted(BUILD_KEYS),
        transformed_field="complete_paired_build_admission.complete_input_bindings.<absolute-path>.stat",
        exact_removed_stat_keys=["st_ctime_ns","st_dev","st_ino","st_mode","st_mtime_ns","st_nlink","st_size"],
        full_physical_receipts_required=True,
        exact_local_before_after_equality_required=True,
        whole_local_admit_reexecution_required=True,
        complete_input_and_cold_bytes_hashes_and_modes_preserved=True,
        other_build_fields_preserved=True,
        numerical_Owner_reference_and_process_records_projected=False,
        generic_recursive_field_removal=False,
        native_executed=False, Torch_executed=False)
