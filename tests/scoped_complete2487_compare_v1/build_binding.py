"""Project all ten unchanged comparison fields from the complete guarded2487 four-cold admission."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING_PATH = ROOT / "tests/scoped_complete2487_compare_family_v1/native_binding.py"
BINDING_SHA = "7e92a2943369fbf5337cb108871579cb9148169ad87b7ca81c707547fb7cafe1"
BUILD_KEYS = ("report_path", "report_sha256", "source_sha256", "manifest_sha256",
              "functions", "objects", "compiler_sha256", "linker_sha256",
              "native_sha256", "cold_build")
_CONTEXTS = {}


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def context(application):
    application = Path(application).resolve(strict=True)
    if application in _CONTEXTS:
        value = _CONTEXTS[application]
        value["inputs"].recheck()
        return value
    source = load(ROOT / "tests/scoped_complete2487_compare_v1/sources.py", "complete_comparison_source_admission")
    source_proof = source.check()
    need(hashlib.sha256(BINDING_PATH.read_bytes()).hexdigest() == BINDING_SHA,
         "exact whole guarded2487 receiving admission")
    binding = load(BINDING_PATH, "guarded2487_comparison_receiving_admission")
    inputs = binding.Inputs()
    for path, fact in source_proof["complete_inputs"].items():
        inputs.read(path, fact)
    current, inverse, binary, cold = binding.admit_application(application, inputs)
    candidate = inputs.json(application / "candidate.json")
    original = source_proof["complete_frozen2444_source_proof"]
    need(original["receiving_binding"] == {
             "path": "tests/nested_options_int32_compare_v1/binding.py",
             "bytes": 18510,
             "sha256": "216d6bb3c8b9335834595ddca34f210b18c9eeba104a37eba10e12cfccfc76ac",
             "functions": 2444, "profile": "nestedint32compare_2444",
             "prefix": "hianestedint32compare"}
         and original["original_I64_numerical_Owner_resource_reader_bodies_unchanged"]
         and original["original24MiB_memory_limit_per_dtype"]
         and original["original8_raw_controls_per_dtype"]
         and original["original_I64_cases"] == 2566 and original["original_I64_calls"] == 15396
         and original["Int32_cases"] == 2569 and original["Int32_calls"] == 15414
         and not original["numerical_qualification_transferred"],
         "every original comparison source, complete numeric population, Owner and resource contract")
    need(candidate["schema"] == "heptatorch.scoped-complete2487.cold-build.v1"
         and candidate["status"] == "PASS_COMPLETE_SCOPED2487_SIDE_TWO_COLD_BUILDS_ONLY"
         and candidate["profile"] == "scoped-complete2487-v1"
         and candidate["selected_parent_profile"] == "2487" and candidate["side"] == "candidate"
         and candidate["functions"] == candidate["parent_functions"] == current["functions"] == 2487
         and candidate["complete_object_count"] == current["units"] == 44
         and candidate["source"]["sha256"] == current["source_sha256"] == cold["source_sha256"]
         and candidate["native"]["sha256"] == current["native_sha256"] == cold["native_sha256"]
         and inverse["every_original_artifact_and_cold_predicate_reexecuted"]
         and inverse["every_complete_native_object_and_ELF_recompared"]
         and inverse["all_original_numeric_Owner_error_resource_predicates_preserved"]
         and not inverse["original_numerical_qualification_transferred"],
         "complete guarded source, full original ancestry, fresh cold pair and every original artifact predicate")
    build_path = application / "cold-a/build.json"
    report = inputs.json(build_path, current["build_report"])
    need(binary == application / "cold-a/heptatorch"
         and current["functions"] == report["functions"] == 2487
         and current["units"] == report["units_planned"] == len(report["units"])
         and current["native_sha256"] == report["native_sha256"] ==
             current["artifacts"]["heptatorch"]["sha256"]
         and current["source_sha256"] == report["source_sha256"],
         "exact complete source, full unit population and primary executable")
    parent = application.parent / "parent"
    parent_candidate = inputs.json(parent / "candidate.json")
    paired = inverse["complete_paired_build_admission_content"]
    physical = inputs.physical_admissions[-1]
    source_only = source_proof["complete_guarded2487_source"]
    expected_source = dict(source_only,
        parent_path=str(ROOT / "reports/scoped_complete2487_v1/original2487.hepta"),
        complete_base_copy="base.hepta", complete_parent_copy="parent.hepta",
        complete_candidate_path="aggregate.hepta",
        producer={name: binding.identity(inputs.read(
            ROOT / "tools/current_runtime/scoped_complete2487_v1" / name))
            for name in ("compose.py", "source-edits.json", "gateways.hepta")})
    parent_cold = inverse["complete_guarded_parent_cold_pair"]
    need(application.name == "candidate"
         and inverse["schema"] == "heptatorch.scoped-complete2487.comparison.complete-four-cold-admission.v1"
         and binding.paired_content_receipt(physical) == paired
         and paired["sides"]["candidate"]["root"] == str(application)
         and paired["sides"]["parent"]["root"] == str(parent)
         and inverse["complete_scoped_complete2487_source"] ==
             candidate["complete_source_proof"] == parent_candidate["complete_source_proof"] == expected_source
         and source_only["complete_prior_legacy_source_admission"] ==
             source_proof["complete_legacy_session_source"] ==
             source_proof["complete_frozen_legacy2487_source_proof"]["complete_legacy_session_source"]
         and source_only["source"] == candidate["source"] == binding.CURRENT
         and source_only["original_source"] == candidate["original_source"] ==
             parent_candidate["source"] == binding.GUARDED_PARENT
         and source_only["base_parent"] == binding.LEGACY_BASE
         and all(source_only[key] is True for key in (
             "whole_forward", "whole_position_inverse", "whole_global_inverse",
             "legacy_version1_only", "explicit_v2_v3_routes_unchanged",
             "original_call_graph_unchanged", "existing_entry_unchanged"))
         and source_only["unchanged_function_count"] == 2482
         and source_proof["complete_receiving_inverse_count"] == 27
         and source_proof["complete_original_inverse_count"] == 24
         and inverse["original_cold_images"] == inverse["repaired_cold_images"] == 2
         and inverse["complete_cold_images"] == 4
         and inverse["original_native_tool_processes"] == inverse["repaired_native_tool_processes"] == 90
         and inverse["complete_native_tool_processes"] == 180
         and inverse["original_native_identity"] == parent_candidate["native"]
         and inverse["repaired_native_identity"] == candidate["native"] == current["artifacts"]["heptatorch"]
         and inverse["original_failure_reclassified"] is inverse["new_native_identity_predicted"] is False
         and inverse["complete_current_candidate"] == binding.identity(inputs.read(application / "candidate.json"))
         and inverse["complete_parent_candidate"] == binding.identity(inputs.read(parent / "candidate.json"))
         and inverse["content_and_mode_of_every_shared_input_and_cold_file_preserved"] is True
         and inverse["every_local_before_after_stat_predicate_reexecuted"] is True
         and inverse["physical_receipt_retained_separately"] is True
         and inverse["projected_field"] == "complete_input_bindings.<absolute-path>.stat"
         and inverse["every_original_artifact_and_cold_predicate_reexecuted"] is True
         and inverse["every_complete_native_object_and_ELF_recompared"] is True
         and inverse["original_numerical_qualification_transferred"] is False
         and paired["complete_objects_read"] == 176 and paired["native_compile_link_processes"] == 180
         and paired["unchanged_source_and_object_units"] == 42
         and paired["changed_source_and_object_units"] == ["scope_complete2487_02", "scope_complete2487_13"]
         and cold["compared_files"] == parent_cold["compared_files"] == 3*current["units"]+6
         and all(pair[key] is True for pair in (cold, parent_cold) for key in (
             "actual_artifacts_compared_byte_for_byte",
             "shared_artifact_inodes_rejected", "receipts_independently_bound"))
         and cold["source_sha256"] == binding.CURRENT["sha256"] == current["source_sha256"]
         and cold["native_sha256"] == candidate["native"]["sha256"] == current["native_sha256"],
         "the whole shared admission, every original artifact predicate and all four actual cold images justify the comparison view")
    compatibility = dict(
        complete_corrected_source_inverses_reexecuted=True,
        complete_two_cold_builds_compared=True,
        complete_current_source_sha256=current["source_sha256"],
        complete_current_native_sha256=current["native_sha256"])
    need(not set(compatibility).intersection(inverse), "preserve every complete current inverse field")
    inverse = dict(inverse, **compatibility)
    view = dict(report_path=str(build_path),
        report_sha256=hashlib.sha256(build_path.read_bytes()).hexdigest(),
        source_sha256=report["source_sha256"], manifest_sha256=report["manifest_sha256"],
        functions=report["functions"], objects=len(report["units"]),
        compiler_sha256=report["compiler_sha256"], linker_sha256=report["linker_sha256"],
        native_sha256=report["native_sha256"], cold_build=True)
    need(tuple(view) == BUILD_KEYS, "all ten original build fields retained with their actual values")
    def admitted_bind(requested_report, requested_binary):
        need(Path(requested_report).resolve(strict=True) == build_path
             and Path(requested_binary).resolve(strict=True) == binary,
             "only the complete admitted source and primary executable")
        inputs.recheck()
        return dict(view)
    value = dict(application=application, binary=binary, build_report=build_path,
        build=view, current=current, candidate=candidate, inverse=inverse, cold=cold,
        inputs=inputs, source_proof=source_proof, bind_build=admitted_bind,
        complete_physical_admissions=list(inputs.physical_admissions),
        paired_content_receipt=binding.paired_content_receipt)
    _CONTEXTS[application] = value
    return value


def bind_build(report_path, binary):
    binary = Path(binary).resolve(strict=True)
    report_path = Path(report_path).resolve(strict=True)
    need(binary.name == "heptatorch" and binary.parent.name == "cold-a"
         and report_path == binary.parent / "build.json",
         "complete canonical2483 primary build paths")
    selected = context(binary.parent.parent)
    return selected["bind_build"](report_path, binary)
