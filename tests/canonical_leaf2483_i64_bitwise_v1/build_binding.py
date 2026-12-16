"""Project ten original bitwise fields after complete canonical2483 ancestry and both cold builds."""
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
BINDING_PATH = ROOT / "tests/canonical_leaf2483_binary_v1/binding.py"
BINDING_IDENTITY = dict(bytes=36510, sha256="36f4d4bae55fb1b29609e6b2f64f2941c01ed5b91064f68d3dc039797dc9af89")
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
    sources = module(ROOT / "tests/canonical_leaf2483_bitwise_v1/sources.py", "complete_bitwise2469_source_admission")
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
    ancestry, leaf = inverse["complete_original2483_ancestry"], inverse["complete_canonical_leaf_source"]
    need(candidate["schema"] == "heptatorch.public-leaf-canonical-handle.cold-build.v1"
         and candidate["status"] == "PASS_COMPLETE_LEAF_SIDE_TWO_COLD_BUILDS_ONLY"
         and candidate["profile"] == "public-leaf-canonical-handle2483-v1"
         and candidate["selected_parent_profile"] == "2483" and candidate["side"] == "candidate"
         and candidate["functions"] == current["functions"] == 2483
         and candidate["complete_object_count"] == current["units"] == 44
         and candidate["source"] == binding.CURRENT == leaf["source"]
         and candidate["source"]["sha256"] == current["source_sha256"] == cold["source_sha256"]
         and candidate["native"] == current["artifacts"]["heptatorch"]
         and candidate["native"]["sha256"] == current["native_sha256"] == cold["native_sha256"]
         and candidate["complete_source_proof"] == leaf
         and inverse["schema"] == "heptatorch.canonical-leaf2483.binary-full-source-cold-admission.v1"
         and ancestry["source"] == binding.ORIGINAL2483 == leaf["original_source"]
         and ancestry["parent"] == ancestry["complete_parent_inverse_identity"] == binding.PARENT2469
         and ancestry["donor"] == ancestry["complete_donor_inverse_identity"] == binding.DONOR2454
         and ancestry["common"] == ancestry["complete_common_inverse_identity"] == binding.COMMON2440
         and all(ancestry[key] is True for key in (
             "all_original_native_branch_APIs_reexecuted",
             "both_complete_parent_sources_independently_reconstructed",
             "all_newer_parent_numeric_and_layout_bodies_byte_identical"))
         and all(leaf[key] is True for key in (
             "whole_forward", "whole_position_inverse", "whole_global_inverse",
             "original_validation_and_requires_grad_write_preserved"))
         and all(inverse[key] is True for key in (
             "every_original_artifact_and_cold_predicate_reexecuted",
             "every_complete_native_object_and_ELF_recompared",
             "all_newer_IEEE_typed_compare_bitwise_and_F32_source_bodies_preserved"))
         and all(cold[key] is True for key in (
             "actual_artifacts_compared_byte_for_byte",
             "shared_artifact_inodes_rejected", "receipts_independently_bound"))
         and cold["compared_files"] == 3 * current["units"] + 6
         and all(inverse[key] is False for key in
             ("original_numerical_qualification_transferred", "native_executed",
              "actual_Torch_executed", "runtime_qualified"))
         and ancestry["old_numerical_qualification_transferred"] is False,
         "whole current source ancestors, unchanged bitwise mathematics and exact independently built cold artifacts")
    build_path = application / "cold-a/build.json"
    report = inputs.json(build_path, current["build_report"])
    need(binary == application / "cold-a/heptatorch"
         and report["schema"] == "heptatorch.complete-runtime-build.v1"
         and report["status"] == "PASS_NATIVE_BUILD_ONLY"
         and report["all_inputs_unchanged"] is True and report["objects_reused"] is False
         and report["link_exit"] == 0
         and report["functions"] == current["functions"] == 2483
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

