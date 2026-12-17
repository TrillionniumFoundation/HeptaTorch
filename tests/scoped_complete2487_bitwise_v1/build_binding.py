"""Project all ten original bitwise build fields after complete guarded2487 four-cold admission."""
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
BINDING_PATH = ROOT / "tests/scoped_complete2487_bitwise_family_v1/native_binding.py"
BINDING_IDENTITY = dict(bytes=39857, sha256="7e262ba91ac09e72d4493d60e511b6e9e70d35899b500267ff8ff20b3d908ce1")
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
    sources = module(ROOT / "tests/scoped_complete2487_bitwise_v1/sources.py", "complete_bitwise2469_source_admission")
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
    # The entire historical numerical source gate still executes; current cold products use their own full admission.
    historical = source_proof["complete_frozen_legacy2487_source_proof"]
    scoped = source_proof["complete_scoped_complete2487_source"]
    actual_scoped = inverse["complete_scoped_complete2487_source"]
    physical = inputs.physical_admissions[-1]
    content = binding.paired_content_receipt(physical)
    parent = inputs.json(application.parent / "parent/candidate.json")
    need(application.name == "candidate"
         and historical["status"] == "PASS_COMPLETE_LEGACY_SESSION2487_BITWISE_NUMERICAL_SOURCES_ONLY"
         and historical["complete_python_sources"] == 19
         and historical["complete_source_rejection_count"] == 49
         and historical["complete_frozen2469_source_proof"] == original
         and source_proof["complete_receiving_inverse_count"] == 20
         and candidate["schema"] == parent["schema"] == "heptatorch.scoped-complete2487.cold-build.v1"
         and candidate["status"] == parent["status"] == "PASS_COMPLETE_SCOPED2487_SIDE_TWO_COLD_BUILDS_ONLY"
         and candidate["profile"] == parent["profile"] == "scoped-complete2487-v1"
         and candidate["selected_parent_profile"] == parent["selected_parent_profile"] == "2487"
         and candidate["side"] == "candidate" and parent["side"] == "parent"
         and candidate["functions"] == parent["functions"] == current["functions"] == 2487
         and candidate["complete_object_count"] == parent["complete_object_count"] == current["units"] == 44
         and candidate["source"] == binding.CURRENT == scoped["source"]
         and parent["source"] == binding.GUARDED_PARENT == scoped["original_source"]
         and candidate["source"]["sha256"] == current["source_sha256"] == cold["source_sha256"]
         and candidate["native"] == current["artifacts"]["heptatorch"]
         and candidate["native"]["sha256"] == current["native_sha256"] == cold["native_sha256"]
         and candidate["complete_source_proof"] == actual_scoped
         and set(actual_scoped) == set(scoped) | {
             "parent_path", "complete_base_copy", "complete_parent_copy", "complete_candidate_path", "producer"}
         and all(actual_scoped[key] == value for key, value in scoped.items())
         and inverse["schema"] == "heptatorch.scoped-complete2487.bitwise.complete-four-cold-admission.v1"
         and inverse["complete_paired_build_admission_content"] == content
         and content["sides"]["parent"]["native"] == parent["native"]
         and content["sides"]["candidate"]["native"] == candidate["native"]
         and inverse["original_cold_images"] == inverse["repaired_cold_images"] == 2
         and inverse["complete_cold_images"] == 4
         and inverse["original_native_tool_processes"] == inverse["repaired_native_tool_processes"] == 90
         and inverse["complete_native_tool_processes"] == 180
         and inverse["original_native_identity"] == parent["native"]
         and inverse["repaired_native_identity"] == candidate["native"]
         and inverse["complete_current_candidate"] == binding.identity(inputs.read(application / "candidate.json"))
         and inverse["complete_parent_candidate"] == binding.identity(inputs.read(application.parent / "parent/candidate.json"))
         and all(inverse[key] is True for key in (
             "every_original_artifact_and_cold_predicate_reexecuted",
             "every_complete_native_object_and_ELF_recompared",
             "all_original_numeric_Owner_error_resource_predicates_preserved",
             "physical_receipt_retained_separately",
             "content_and_mode_of_every_shared_input_and_cold_file_preserved",
             "every_local_before_after_stat_predicate_reexecuted"))
         and all(inverse[key] is False for key in (
             "new_native_identity_predicted", "original_failure_reclassified",
             "original_numerical_qualification_transferred", "native_executed",
             "actual_Torch_executed", "runtime_qualified")),
         "complete historical numerical predicates and current four-cold proof precede the unchanged ten-field projection")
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
                 source_proof=source_proof, bind_build=admitted_bind,
                 complete_current_physical_admission=physical)
    _CONTEXTS[application] = value
    return value


def bind_build(report_path, binary):
    report_path = Path(report_path).resolve(strict=True)
    binary = Path(binary).resolve(strict=True)
    need(binary.name == "heptatorch" and binary.parent.name == "cold-a"
         and report_path == binary.parent / "build.json", "complete canonical2483 primary build paths")
    selected = context(binary.parent.parent)
    return selected["bind_build"](report_path, binary)

