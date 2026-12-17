"""Project all twelve unchanged binary build fields from the complete original and repaired four-cold source chain."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING_PATH = HERE / "binding.py"
BINDING_SHA = "a484e7c63d21c84ed1cf144b11156d13cc57ba3609fa6fc4b96db139dd3c81f9"
BUILD_KEYS = ("binding_source_sha256", "binding_schema", "report_path", "report_sha256", "source_sha256", "manifest_sha256",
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
    source = load(HERE / "sources.py", "canonical2483_binary_source_admission")
    source_proof = source.check()
    need(hashlib.sha256(BINDING_PATH.read_bytes()).hexdigest() == BINDING_SHA,
         "exact complete canonical-leaf2483 receiving admission")
    binding = load(BINDING_PATH, "canonical2483_binary_receiving_admission")
    inputs = binding.Inputs()
    for path, fact in source_proof["complete_inputs"].items():
        inputs.read(path, fact)
    current, inverse, binary, cold = binding.admit_application(application, inputs)
    candidate = inputs.json(application / "candidate.json")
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
         "entire canonical2483 source, original2483 ancestry, actual cold pair and all original artifact predicates")
    build_path = application / "cold-a/build.json"
    report = inputs.json(build_path, current["build_report"])
    need(binary == application / "cold-a/heptatorch"
         and current["functions"] == report["functions"] == 2487
         and current["units"] == report["units_planned"] == len(report["units"])
         and current["native_sha256"] == report["native_sha256"] ==
             current["artifacts"]["heptatorch"]["sha256"]
         and current["source_sha256"] == report["source_sha256"],
         "exact complete source, full unit population and primary executable")
    # Execute the complete frozen binary binding on the independently rebuilt original pair.
    original_path = ROOT / "tests/canonical_leaf2483_binary_v1/build_binding.py"
    inputs.read(original_path, dict(bytes=5134,
        sha256="0ff5446eed7e0f6cdf23d6831caed23a656ff9ed42ab9d3a95d51ab602d2e649"))
    original_bridge = load(original_path, "legacy_session_full_original_binary_binding")
    original_application = application.parent / "application"
    original_context = original_bridge.context(original_application)
    original_candidate = inputs.json(original_application / "candidate.json")
    for path, fact in original_context["inputs"].recheck().items():
        inputs.read(path, fact)
    legacy = inverse["complete_legacy_session_source"]
    expected_legacy = dict(source_proof["complete_legacy_session_source"],
        parent_path=str(original_application / "composed/aggregate.hepta"),
        complete_parent_copy="parent2483.hepta", complete_candidate_copy="aggregate.hepta",
        producer={name: binding.identity(inputs.read(
            ROOT / "tools/current_runtime/legacy_autograd_session_v1" / name))
            for name in ("compose.py", "source-edits.json", "gateways.hepta")})
    original_cold = inverse["complete_original_canonical_cold_pair"]
    cold_reports = inverse["complete_original_cold_reports"]
    need(application.name == "legacy-application"
         and inverse["schema"] == "heptatorch.legacy-autograd-session.complete-four-cold-admission.v1"
         and original_context["current"] == inverse["complete_original_canonical_build"]
         and original_context["inverse"] == inverse["complete_original_canonical_admission_inverse"]
         and original_context["cold"] == original_cold
         and original_context["source_proof"] == source_proof["complete_frozen2483_source_proof"]
         and original_candidate["source"] == binding.ORIGINAL_CANONICAL
         and original_candidate["native"] == binding.ORIGINAL_NATIVE
         and legacy == candidate["complete_source_proof"] == expected_legacy
         and legacy["source"] == candidate["source"] == binding.CURRENT
         and legacy["original_source"] == candidate["original_source"] == binding.ORIGINAL_CANONICAL
         and all(legacy[key] is True for key in (
             "full_forward", "full_position_inverse", "full_global_inverse",
             "new_version_and_explicit_mixed_routes_excluded"))
         and legacy["unchanged_function_count"] == 2480
         and source_proof["complete_receiving_inverse_count"] == 22
         and source_proof["complete_original_inverse_count"] == 15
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
         and cold["compared_files"] == original_cold["compared_files"] == 3 * current["units"] + 6
         and all(pair[key] is True for pair in (cold, original_cold) for key in (
             "actual_artifacts_compared_byte_for_byte",
             "shared_artifact_inodes_rejected", "receipts_independently_bound"))
         and cold["source_sha256"] == legacy["source"]["sha256"] == current["source_sha256"]
         and cold["native_sha256"] == candidate["native"]["sha256"] == current["native_sha256"],
         "the whole frozen binary binding, complete original source ancestry and all four actual cold images")
    view = dict(binding_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        binding_schema="heptatorch.rankn150.complete-legacy-session2487.v1",report_path=str(build_path),
        report_sha256=hashlib.sha256(build_path.read_bytes()).hexdigest(),
        source_sha256=report["source_sha256"], manifest_sha256=report["manifest_sha256"],
        functions=report["functions"], objects=len(report["units"]),
        compiler_sha256=report["compiler_sha256"], linker_sha256=report["linker_sha256"],
        native_sha256=report["native_sha256"], cold_build=True)
    need(tuple(view) == BUILD_KEYS, "all twelve original binary build fields retained with their actual values")
    def admitted_bind(requested_report, requested_binary):
        need(Path(requested_report).resolve(strict=True) == build_path
             and Path(requested_binary).resolve(strict=True) == binary,
             "only the complete admitted source and primary executable")
        inputs.recheck()
        return dict(view)
    value = dict(application=application, binary=binary, build_report=build_path,
        build=view, current=current, inverse=inverse, cold=cold,
        inputs=inputs, source_proof=source_proof, bind_build=admitted_bind)
    _CONTEXTS[application] = value
    return value


def bind_build(report_path, binary):
    binary = Path(binary).resolve(strict=True)
    report_path = Path(report_path).resolve(strict=True)
    need(binary.name == "heptatorch" and binary.parent.name == "cold-a"
         and report_path == binary.parent / "build.json",
         "complete canonical-leaf2483 primary build paths")
    selected = context(binary.parent.parent)
    return selected["bind_build"](report_path, binary)
