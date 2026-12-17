"""Project all ten unchanged comparison fields from the complete original and repaired four-cold admission."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING_PATH = ROOT / "tests/legacy_autograd_session_backward422_v1/native_binding.py"
BINDING_SHA = "a484e7c63d21c84ed1cf144b11156d13cc57ba3609fa6fc4b96db139dd3c81f9"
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
    source = load(ROOT / "tests/legacy_autograd_session_compare_v1/sources.py", "complete_comparison_source_admission")
    source_proof = source.check()
    need(hashlib.sha256(BINDING_PATH.read_bytes()).hexdigest() == BINDING_SHA,
         "exact whole canonical2483 receiving admission")
    binding = load(BINDING_PATH, "canonical2483_comparison_receiving_admission")
    inputs = binding.Inputs()
    for path, fact in source_proof["complete_inputs"].items():
        inputs.read(path, fact)
    current, inverse, binary, cold = binding.admit_application(application, inputs)
    # Preserve the complete original comparison source proof and admit the whole current ancestry.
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
    need(candidate["schema"] == "heptatorch.legacy-autograd-session.cold-build.v1"
         and candidate["status"] == "PASS_COMPLETE_LEGACY_SESSION_SIDE_TWO_COLD_BUILDS_ONLY"
         and candidate["profile"] == "legacy-autograd-session2487-v1"
         and candidate["selected_parent_profile"] == "canonical2483" and candidate["side"] == "candidate"
         and candidate["functions"] == current["functions"] == 2487
         and candidate["complete_object_count"] == current["units"] == 44
         and candidate["source"]["sha256"] == current["source_sha256"] == cold["source_sha256"]
         and candidate["native"]["sha256"] == current["native_sha256"] == cold["native_sha256"]
         and inverse["every_original_artifact_and_cold_predicate_reexecuted"]
         and inverse["every_complete_native_object_and_ELF_recompared"]
         and inverse["all_newer_IEEE_typed_compare_bitwise_and_F32_source_bodies_preserved"]
         and not inverse["original_numerical_qualification_transferred"],
         "complete canonical2483 source, full original ancestry, fresh cold pair and all artifact predicates")
    build_path = application / "cold-a/build.json"
    report = inputs.json(build_path, current["build_report"])
    need(binary == application / "cold-a/heptatorch"
         and current["functions"] == report["functions"] == 2487
         and current["units"] == report["units_planned"] == len(report["units"])
         and current["native_sha256"] == report["native_sha256"] ==
             current["artifacts"]["heptatorch"]["sha256"]
         and current["source_sha256"] == report["source_sha256"],
         "exact complete source, full unit population and primary executable")
    # Reexecute the entire immutable original comparison binding and all of its predicates.
    original_path = ROOT / "tests/canonical_leaf2483_compare_v1/build_binding.py"
    inputs.read(original_path, dict(bytes=9429,
        sha256="edb73c34ef7ac1bc69225e4ab1658b4b0107f413fe06f27074d595ef9539c8c2"))
    original_bridge = load(original_path, "legacy_session_complete_original_comparison_binding")
    original_context = original_bridge.context(application.parent / "application")
    compatibility_keys = {
        "complete_corrected_source_inverses_reexecuted", "complete_two_cold_builds_compared",
        "complete_current_source_sha256", "complete_current_native_sha256"}
    original_inverse = {key: value for key, value in original_context["inverse"].items()
                        if key not in compatibility_keys}
    for path, fact in original_context["inputs"].recheck().items():
        inputs.read(path, fact)
    legacy = inverse["complete_legacy_session_source"]
    expected_legacy = dict(source_proof["complete_legacy_session_source"],
        parent_path=str(application.parent / "application/composed/aggregate.hepta"),
        complete_parent_copy="parent2483.hepta", complete_candidate_copy="aggregate.hepta",
        producer={name: binding.identity(inputs.read(
            ROOT / "tools/current_runtime/legacy_autograd_session_v1" / name))
            for name in ("compose.py", "source-edits.json", "gateways.hepta")})
    cold_reports = inverse["complete_original_cold_reports"]
    original_cold = inverse["complete_original_canonical_cold_pair"]
    need(application.name == "legacy-application"
         and inverse["schema"] == "heptatorch.legacy-autograd-session.complete-four-cold-admission.v1"
         and original_context["current"] == inverse["complete_original_canonical_build"]
         and original_inverse == inverse["complete_original_canonical_admission_inverse"]
         and original_context["cold"] == original_cold
         and original_context["source_proof"] == source_proof["complete_frozen2483_source_proof"]
         and original_context["candidate"]["source"] == binding.ORIGINAL_CANONICAL
         and original_context["candidate"]["native"] == binding.ORIGINAL_NATIVE
         and legacy == candidate["complete_source_proof"] == expected_legacy
         and legacy["source"] == candidate["source"] == binding.CURRENT
         and legacy["original_source"] == candidate["original_source"] == binding.ORIGINAL_CANONICAL
         and all(legacy[key] is True for key in (
             "full_forward", "full_position_inverse", "full_global_inverse",
             "new_version_and_explicit_mixed_routes_excluded"))
         and legacy["unchanged_function_count"] == 2480
         and source_proof["complete_receiving_inverse_count"] == 27
         and source_proof["complete_original_inverse_count"] == 24
         and inverse["original_cold_images"] == inverse["repaired_cold_images"] == 2
         and inverse["complete_cold_images"] == 4
         and inverse["original_native_tool_processes"] == inverse["repaired_native_tool_processes"] == 90
         and inverse["complete_native_tool_processes"] == 180
         and inverse["original_native_identity"] == binding.ORIGINAL_NATIVE
         and inverse["repaired_native_identity"] == candidate["native"] == current["artifacts"]["heptatorch"]
         and inverse["original_failure_reclassified"] is False
         and inverse["original_failed_run"] == 49930625347
         and inverse["new_version_and_explicit_mixed_routes_preserved"] is True
         and inverse["all_original_numeric_Owner_error_resource_predicates_preserved"] is True
         and inverse["complete_current_candidate"] == binding.identity(inputs.read(application / "candidate.json"))
         and inverse["every_original_artifact_and_cold_predicate_reexecuted"] is True
         and inverse["every_complete_native_object_and_ELF_recompared"] is True
         and inverse["original_numerical_qualification_transferred"] is False
         and [row["label"] for row in cold_reports] == ["cold-a", "cold-b"]
         and all(row["source_sha256"] == current["source_sha256"]
                 and row["native"] == candidate["native"] == current["artifacts"]["heptatorch"]
                 for row in cold_reports)
         and candidate["cold_builds"] == [
             {key: row[key] for key in ("label", "report", "source_sha256", "native", "units", "stack", "limits")}
             for row in cold_reports]
         and cold["compared_files"] == original_cold["compared_files"] == 3*current["units"]+6
         and all(pair[key] is True for pair in (cold, original_cold) for key in (
             "actual_artifacts_compared_byte_for_byte",
             "shared_artifact_inodes_rejected", "receipts_independently_bound"))
         and cold["source_sha256"] == legacy["source"]["sha256"] == current["source_sha256"]
         and cold["native_sha256"] == candidate["native"]["sha256"] == current["native_sha256"],
         "the complete unchanged original binding and all four actual cold images justify every compatibility field")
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
        inputs=inputs, source_proof=source_proof, bind_build=admitted_bind)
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
