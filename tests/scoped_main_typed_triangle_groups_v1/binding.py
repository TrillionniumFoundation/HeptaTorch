"""Compare explicit cold file-content schemas across jobs; keep every complete physical receipt."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "384f49f24c58b0fdbc2ce9bbca1063fce1fee9751779ab1d85569417ab3fe6bf":
    raise AssertionError("whole case12 common source")
_spec = importlib.util.spec_from_file_location("typed2877_case12_full_physical_binding_common", _path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _path.read_bytes() != _raw:
    raise AssertionError("whole common changed during binding import")
need, canonical = common.need, common.canonical
physical_files = common.load(HERE / "physical.py", "typed2877_groups_content_schemas",
    "9652e3fdcf0d23bfc18b2d92d009b427d5dd9c52ab73c3d8fde8b6dccf8e2b6c")
SOURCE = dict(bytes=9367458, sha256="fbf4f7c377506a0955b6d92794b6587fceffa585b756cf1fbfcb718e27d4b1ab")
BUILD_KEYS = {
    "schema", "profile", "functions", "units", "source_sha256", "native_sha256", "binary",
    "selected_binary", "candidate_path", "candidate_identity", "complete_current_double_cold_admission",
    "complete_current_source_check", "complete_current_constructor_admission", "complete_producers",
    "complete_inputs", "complete_physical_inputs", "all_inputs_unchanged", "native_executed_by_reader", "compiler_executed_by_reader",
    "Torch_executed_by_reader", "old_native_qualification_transferred", "public_qualification",
}


COLD_KEYS = {
    "schema", "status", "cold_root", "runtime", "native", "runtime_file", "source", "functions",
    "original_source_report", "original_native_report", "complete_original_build_reports",
    "complete_original_toolchain_reports", "complete_source_proof_files",
    "complete_historical_physical_receipts", "complete_current_physical_readback",
    "complete_current_input_custody", "complete_source_derivations", "complete_source_recovery",
    "complete_current_source_inputs", "complete_actual_cold_reader_code", "complete_actual_physical_schema_code",
    "selected_application_image",
    "same_byte_independent_image_b_admitted", "every_application_cold_source_object_ELF_and_process_stream_read",
    "bootstrap_toolchain_reports_and_inputs_read", "bootstrap_toolchain_process_streams_reread",
    "native_executed_by_reader", "compiler_executed_by_reader", "actual_application_qualification",
    "complete_3104_qualified", "public_qualification",
}


def cold_content(value):
    need(type(value) is dict and set(value) == COLD_KEYS,
         "exact complete grouped cold physical receipt with no unlisted fields")
    need(value["schema"] == "heptatorch.scoped-main-typed-triangle.groups-cold-admission.v1"
         and value["status"] == "PASS_COMPLETE_CURRENT_TYPED2877_SOURCE_AND_BOTH_COLD_BUILDS"
         and value["functions"] == 2877 and value["source"] == SOURCE
         and value["selected_application_image"] == "a"
         and value["same_byte_independent_image_b_admitted"] is True
         and value["runtime"] == str(Path(value["cold_root"]) / "native-pair/a/native/heptatorch")
         and value["native_executed_by_reader"] is False
         and value["compiler_executed_by_reader"] is False
         and value["actual_application_qualification"] is False
         and value["complete_3104_qualified"] is False
         and value["public_qualification"] == "HOLD",
         "exact current cold image and scope without inherited application qualification")
    original_source, original_native = value["original_source_report"], value["original_native_report"]
    historical = value["complete_historical_physical_receipts"]
    current = value["complete_current_physical_readback"]
    source_binding = {key:original_source[key] for key in (
        "complete_source_check", "complete_source_admission", "complete_generated_source_files")}
    need(historical == dict(
            source_fixed_inputs=original_source["complete_fixed_inputs"],
            native_fixed_inputs=original_native["complete_fixed_inputs"],
            source_generated_files=source_binding,
            native_generated_files=original_native["complete_source_phase"]["binding"],
            partition_files=original_native["complete_partition_files"],
            build_files=original_native["physical_build_files"])
         and value["complete_source_proof_files"] == current["generated_source_files"],
         "all historical physical fields remain whole original report values")
    current_content = physical_files.history_matches(current, historical, "whole cold binding")
    inputs = value["complete_current_input_custody"]
    input_content = physical_files.file_map(inputs, physical_files.INPUT_STAT, True,
                                            "entire current cold input custody")
    root = Path(value["cold_root"])
    def require_current(path, fact):
        path = str(path)
        need(path in inputs, "every cold physical file has current local custody")
        actual = inputs[path]
        as_cold = dict(bytes=actual["bytes"], sha256=actual["sha256"], mode=actual["mode"],
                       stat={key:actual["stat"][key] for key in physical_files.COLD_STAT})
        need(as_cold == fact, "every current cold map equals the full local physical receipt")
    for name, fact in current["fixed_inputs"].items():
        require_current(common.ROOT / name, fact)
    for name, fact in current["generated_source_files"]["complete_generated_source_files"].items():
        require_current(root / "admission" / name, fact)
    for side in ("a", "b"):
        for name, fact in current["partition_files"][side].items():
            require_current(root / "native-pair" / side / "source" / name, fact)
        require_current(root / "native-pair" / side / "native/heptatorch",
                        current["build_files"][side]["executable"])
        for name, fact in current["build_files"][side]["objects"].items():
            require_current(root / "native-pair" / side / "native" / (name + ".o"), fact)
    for name, row in value["complete_original_toolchain_reports"].items():
        require_current(root / name / "build.json", row["physical_report"])
    need(value["runtime"] in inputs and inputs[value["runtime"]] == value["runtime_file"]
         and {key:value["runtime_file"][key] for key in ("bytes", "sha256")} == value["native"],
         "whole selected runtime physical receipt and actual cold identity agree")
    projected = physical_files.clone(value)
    transformed = {
        "runtime_file":physical_files.file_fact(value["runtime_file"], physical_files.INPUT_STAT, "runtime"),
        "complete_original_toolchain_reports":physical_files.tool_reports(
            value["complete_original_toolchain_reports"], "current toolchain report files"),
        "complete_source_proof_files":physical_files.generated_files(
            value["complete_source_proof_files"], "current generated source files"),
        "complete_current_physical_readback":current_content,
        "complete_current_input_custody":input_content,
    }
    projected.update(transformed)
    need(all(projected[key] == value[key] for key in COLD_KEYS - set(transformed)),
         "no original report, historical stat, process, source proof or other field is projected")
    return projected


def content_build(physical):
    need(type(physical) is dict and set(physical) == BUILD_KEYS,
         "exact complete current admission fields with no unlisted or absent field")
    cold = physical["complete_current_double_cold_admission"]
    need(physical["schema"] == "heptatorch.scoped-main-typed-triangle.groups-native-admission.v1"
         and physical["profile"] == "scoped-main-typed-triangle-groups-v1"
         and type(physical["functions"]) is int and physical["functions"] == 2877
         and type(physical["units"]) is int and physical["units"] == 55
         and physical["source_sha256"] == SOURCE["sha256"]
         and cold["source"] == SOURCE and cold["functions"] == 2877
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
    local = physical["complete_physical_inputs"]
    local_content = physical_files.file_map(local, physical_files.INPUT_STAT, True,
                                           "whole current native-admission physical inputs")
    for path, fact in cold["complete_current_input_custody"].items():
        need(path not in local or local[path] == fact,
             "independent current cold and outer full physical observations agree")
    for path, fact in physical["complete_inputs"].items():
        need(path in local and {key:local[path][key] for key in ("bytes", "sha256")} == fact,
             "all original complete input byte identities have full current physical receipts")
    result = physical_files.clone(physical)
    result["complete_current_double_cold_admission"] = cold_content(cold)
    result["complete_physical_inputs"] = local_content
    need(all(result[key] == physical[key] for key in BUILD_KEYS - {
         "complete_current_double_cold_admission", "complete_physical_inputs"}),
         "no numerical, Owner, runtime result, source proof or original input identity is projected")
    return result

def require_same_content(recorded, current):
    left, right = content_build(recorded), content_build(current)
    need(left == right, "all admitted historical proofs and current bytes/hash/mode agree across restoration")
    return right


def require_local(before, after):
    need(before == after, "whole local physical admission remains identical before and after")
    need(content_build(before) == content_build(after), "full content view retains the whole local receipt")
    return before


def scope():
    return dict(schema="heptatorch.scoped-main-typed-triangle.groups-explicit-physical-scope.v1",
        typed_outer_keys=sorted(BUILD_KEYS), cold_keys=sorted(COLD_KEYS), same_job_only=False,
        full_physical_receipts_required=True, complete_historical_stats_retained=True,
        current_stat_schemas=dict(cold=list(physical_files.COLD_STAT),
                                  input=list(physical_files.INPUT_STAT)),
        transformed_fields=[
            "complete_physical_inputs.<absolute-path>.stat",
            "complete_current_double_cold_admission.runtime_file.stat",
            "complete_current_double_cold_admission.complete_original_toolchain_reports.<tool>.physical_report.stat",
            "complete_current_double_cold_admission.complete_source_proof_files.complete_generated_source_files.<relative-path>.stat",
            "complete_current_double_cold_admission.complete_current_physical_readback.fixed_inputs.<relative-path>.stat",
            "complete_current_double_cold_admission.complete_current_physical_readback.generated_source_files.complete_generated_source_files.<relative-path>.stat",
            "complete_current_double_cold_admission.complete_current_physical_readback.partition_files.<a|b>.<relative-path>.stat",
            "complete_current_double_cold_admission.complete_current_physical_readback.build_files.<a|b>.executable.stat",
            "complete_current_double_cold_admission.complete_current_physical_readback.build_files.<a|b>.objects.<unit>.stat",
            "complete_current_double_cold_admission.complete_current_input_custody.<absolute-path>.stat"],
        projected_file_keys=["bytes", "sha256", "mode"],
        exact_local_before_after_equality_required=True,
        whole_local_admit_reexecution_required=True,
        complete_input_and_cold_bytes_hashes_modes_and_stats_preserved=True,
        numerical_Owner_reference_and_process_records_projected=False,
        generic_recursive_field_removal=False, native_executed=False, Torch_executed=False)
