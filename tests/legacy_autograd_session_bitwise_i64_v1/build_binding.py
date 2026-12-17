"""Project ten original bitwise fields after complete original2483 and current2487 four-cold admission."""
import hashlib
import importlib.util
import json
from pathlib import Path


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise AssertionError(message)


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING_PATH = ROOT / "tests/legacy_autograd_session_backward422_v1/native_binding.py"
BINDING_IDENTITY = dict(bytes=40185, sha256="a484e7c63d21c84ed1cf144b11156d13cc57ba3609fa6fc4b96db139dd3c81f9")
BUILD_KEYS = ("report_path", "report_sha256", "source_sha256", "manifest_sha256", "functions",
              "objects", "compiler_sha256", "linker_sha256", "native_sha256", "cold_build")
_CONTEXTS = {}


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def context(application):
    application = Path(application).resolve(strict=True)
    if application in _CONTEXTS:
        value = _CONTEXTS[application]
        value["inputs"].recheck()
        return value
    sources = module(ROOT / "tests/legacy_autograd_session_bitwise_v1/sources.py", "complete_bitwise2469_source_admission")
    source_proof = sources.check()
    raw = BINDING_PATH.read_bytes()
    need(len(raw) == BINDING_IDENTITY["bytes"] and sha(raw) == BINDING_IDENTITY["sha256"],
         "exact whole canonical2483 artifact-first source and two-cold reader")
    binding = module(BINDING_PATH, "complete2469_bitwise_receiving_admission")
    inputs = binding.Inputs()
    for path, fact in source_proof["complete_inputs"].items():
        inputs.read(path, fact)
    inputs.read(BINDING_PATH, BINDING_IDENTITY)
    current, inverse, binary, cold = binding.admit_application(application, inputs)
    candidate = inputs.json(application / "candidate.json")
    original = source_proof["complete_frozen2469_source_proof"]
    need(original["status"] == "PASS_COMPLETE2469_BITWISE_NUMERICAL_SOURCES_ONLY"
         and original["complete_python_sources"] == 19
         and len(original["complete_original_source_inverses"]) == 18
         and original["complete_source_rejection_count"] == 49
         and original["receiving_binding"] == {
             "path": "tests/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/binding.py",
             "bytes": 29685, "sha256": "c7a78c896e1be93079784dd586da1c75b10cf3575c6db9a04adaa6252af365cb",
             "functions": 2469, "profile": "nestedint32publicaddirectieeecomparebitwise_2469",
             "artifact_first": True, "actual_planner_units": True}
         and all(original[key] is True for key in (
             "original_56MiB_native_resource_limit_unchanged",
             "original_native_transport_timeout_unchanged",
             "all_original_I64_numeric_and_Owner_predicates_unchanged",
             "all_original_Int32_input_geometry_and_2559_bitwise_cases_present"))
         and not any(original[key] for key in
             ("native_executed", "actual_Torch_executed", "numerical_qualification_transferred")),
         "all complete original2469 numerical sources, full populations, Owner and resource predicates")
    # Reexecute every original bitwise source/cold predicate on the distinct parent application.
    original_path = ROOT / "tests/canonical_leaf2483_bitwise_v1/build_binding.py"
    inputs.read(original_path, dict(bytes=8624,
        sha256="d14ca2530e85466045c99bc3b8d93c8a293d1f13053a4748e19b970a767d2030"))
    original_bridge = module(original_path, "legacy_session_complete_original_bitwise_binding")
    original_context = original_bridge.context(application.parent / "application")
    for path, fact in original_context["inputs"].recheck().items():
        inputs.read(path, fact)
    original_candidate = inputs.json(application.parent / "application/candidate.json")
    legacy = inverse["complete_legacy_session_source"]
    expected_legacy = dict(source_proof["complete_legacy_session_source"],
        parent_path=str(application.parent / "application/composed/aggregate.hepta"),
        complete_parent_copy="parent2483.hepta", complete_candidate_copy="aggregate.hepta",
        producer={name: binding.identity(inputs.read(
            ROOT / "tools/current_runtime/legacy_autograd_session_v1" / name))
            for name in ("compose.py", "source-edits.json", "gateways.hepta")})
    original_cold = inverse["complete_original_canonical_cold_pair"]
    cold_reports = inverse["complete_original_cold_reports"]
    need(application.name == "legacy-application"
         and candidate["schema"] == "heptatorch.legacy-autograd-session.cold-build.v1"
         and candidate["status"] == "PASS_COMPLETE_LEGACY_SESSION_SIDE_TWO_COLD_BUILDS_ONLY"
         and candidate["profile"] == "legacy-autograd-session2487-v1"
         and candidate["selected_parent_profile"] == "canonical2483" and candidate["side"] == "candidate"
         and candidate["functions"] == current["functions"] == 2487
         and candidate["complete_object_count"] == current["units"] == 44
         and candidate["source"] == binding.CURRENT == legacy["source"]
         and candidate["source"]["sha256"] == current["source_sha256"] == cold["source_sha256"]
         and candidate["native"] == current["artifacts"]["heptatorch"]
         and candidate["native"]["sha256"] == current["native_sha256"] == cold["native_sha256"]
         and candidate["complete_source_proof"] == legacy == expected_legacy
         and inverse["schema"] == "heptatorch.legacy-autograd-session.complete-four-cold-admission.v1"
         and original_context["current"] == inverse["complete_original_canonical_build"]
         and original_context["inverse"] == inverse["complete_original_canonical_admission_inverse"]
         and original_context["cold"] == original_cold
         and original_context["source_proof"] == source_proof["complete_frozen2483_source_proof"]
         and original_context["source_proof"]["complete_frozen2469_source_proof"] == original
         and original_candidate["source"] == binding.ORIGINAL_CANONICAL == legacy["original_source"]
         and original_candidate["native"] == binding.ORIGINAL_NATIVE
         and source_proof["complete_receiving_inverse_count"] == 20
         and all(legacy[key] is True for key in (
             "full_forward", "full_position_inverse", "full_global_inverse",
             "new_version_and_explicit_mixed_routes_excluded"))
         and legacy["unchanged_function_count"] == 2480
         and inverse["original_cold_images"] == inverse["repaired_cold_images"] == 2
         and inverse["complete_cold_images"] == 4
         and inverse["original_native_tool_processes"] == inverse["repaired_native_tool_processes"] == 90
         and inverse["complete_native_tool_processes"] == 180
         and inverse["original_native_identity"] == binding.ORIGINAL_NATIVE
         and inverse["repaired_native_identity"] == candidate["native"]
         and inverse["original_failure_reclassified"] is False
         and inverse["original_failed_run"] == 49930625347
         and inverse["new_version_and_explicit_mixed_routes_preserved"] is True
         and inverse["all_original_numeric_Owner_error_resource_predicates_preserved"] is True
         and inverse["complete_current_candidate"] == binding.identity(inputs.read(application / "candidate.json"))
         and all(inverse[key] is True for key in (
             "every_original_artifact_and_cold_predicate_reexecuted",
             "every_complete_native_object_and_ELF_recompared",
             "all_newer_IEEE_typed_compare_bitwise_and_F32_source_bodies_preserved"))
         and [row["label"] for row in cold_reports] == ["cold-a", "cold-b"]
         and all(row["source_sha256"] == current["source_sha256"]
                 and row["native"] == candidate["native"] for row in cold_reports)
         and candidate["cold_builds"] == [
             {key: row[key] for key in ("label", "report", "source_sha256", "native", "units", "stack", "limits")}
             for row in cold_reports]
         and cold["compared_files"] == original_cold["compared_files"] == 3 * current["units"] + 6
         and all(pair[key] is True for pair in (cold, original_cold) for key in (
             "actual_artifacts_compared_byte_for_byte",
             "shared_artifact_inodes_rejected", "receipts_independently_bound"))
         and all(inverse[key] is False for key in
             ("original_numerical_qualification_transferred", "native_executed",
              "actual_Torch_executed", "runtime_qualified")),
         "all original numerical/source predicates and all four complete cold images precede the ten-field projection")
    build_path = application / "cold-a/build.json"
    report = inputs.json(build_path, current["build_report"])
    need(binary == application / "cold-a/heptatorch"
         and report["schema"] == "heptatorch.complete-runtime-build.v1"
         and report["status"] == "PASS_NATIVE_BUILD_ONLY"
         and report["all_inputs_unchanged"] is True and report["objects_reused"] is False
         and report["link_exit"] == 0
         and report["functions"] == current["functions"] == 2487
         and report["units_planned"] == len(report["units"]) == current["units"]
         and report["source_sha256"] == current["source_sha256"]
         and report["native_sha256"] == current["native_sha256"]
         and current["artifacts"]["heptatorch"] ==
             dict(bytes=report["native_bytes"], sha256=report["native_sha256"]),
         "all actual planner units and complete linked primary image, without a fixed historical unit count")
    view = dict(report_path=str(build_path), report_sha256=sha(build_path.read_bytes()),
                source_sha256=report["source_sha256"], manifest_sha256=report["manifest_sha256"],
                functions=report["functions"], objects=len(report["units"]),
                compiler_sha256=report["compiler_sha256"], linker_sha256=report["linker_sha256"],
                native_sha256=report["native_sha256"], cold_build=True)
    need(tuple(view) == BUILD_KEYS, "all ten original bitwise build fields retain their actual values")
    def admitted_bind(requested_report, requested_binary):
        need(Path(requested_report).resolve(strict=True) == build_path
             and Path(requested_binary).resolve(strict=True) == binary,
             "only the whole admitted current primary source and executable")
        inputs.recheck()
        return dict(view)
    value = dict(application=application, binary=binary, build_report=build_path,
                 build=view, current=current, inverse=inverse, cold=cold, inputs=inputs,
                 source_proof=source_proof, bind_build=admitted_bind)
    _CONTEXTS[application] = value
    return value


def bind_build(report_path, binary):
    report_path = Path(report_path).resolve(strict=True)
    binary = Path(binary).resolve(strict=True)
    need(binary.name == "heptatorch" and binary.parent.name == "cold-a"
         and report_path == binary.parent / "build.json", "complete canonical2483 primary build paths")
    selected = context(binary.parent.parent)
    return selected["bind_build"](report_path, binary)

