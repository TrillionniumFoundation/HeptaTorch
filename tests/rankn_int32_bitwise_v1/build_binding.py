"""Project ten original bitwise fields only after whole2469 parent/source/two-cold admission."""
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
BINDING_PATH = ROOT / "tests/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/binding.py"
BINDING_IDENTITY = dict(bytes=26487, sha256="1819b1281e8dc37b7ee368c7ca23e074259ca32d771aef700eab2200c2f67c61")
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
    sources = module(ROOT / "tests/rankn_int32_bitwise_v1/sources.py", "complete_bitwise2469_source_admission")
    source_proof = sources.check()
    raw = BINDING_PATH.read_bytes()
    need(len(raw) == BINDING_IDENTITY["bytes"] and sha(raw) == BINDING_IDENTITY["sha256"],
         "exact whole2469 artifact-first source and two-cold reader")
    binding = module(BINDING_PATH, "complete2469_bitwise_receiving_admission")
    inputs = binding.Inputs()
    for path, fact in source_proof["complete_inputs"].items():
        inputs.read(path, fact)
    inputs.read(BINDING_PATH, BINDING_IDENTITY)
    current, inverse, binary, cold = binding.admit_application(application, inputs)
    candidate = inputs.json(application / "candidate.json")
    need(candidate["schema"] ==
             "heptatorch.nested-options-int32-public-ad-direct-ieee-compare-bitwise.cold-build.v1"
         and candidate["status"] == "PASS_COMPLETE2469_IEEE_COMPARE_BITWISE_NATIVE_BUILD_ONLY"
         and candidate["prefix"] == "hianestedint32publicaddirectieeecomparebitwise"
         and candidate["functions"] == current["functions"] == 2469
         and candidate["units"] == current["units"]
         and candidate["source_sha256"] == current["source_sha256"] == cold["source_sha256"]
         and candidate["native_sha256"] == current["native_sha256"] == cold["native_sha256"],
         "same complete2469 candidate, primary artifact and two independent cold builds")
    need(inverse["schema"] ==
             "heptatorch.nested-options-int32-public-ad-direct-ieee-compare-bitwise.source.v1"
         and inverse["status"] == "PASS_COMPLETE2469_IEEE_COMPARE_BITWISE_SOURCE_INVERSES"
         and inverse["functions"] == 2469
         and inverse["complete_parent_inverse"] and inverse["complete_ieee_parent_inverse"]
         and inverse["complete_common_parent_inverse"] and inverse["complete_original_common_inverse"]
         and inverse["complete_original_I64_and_Int32_comparison_and_bitwise_math_bodies_preserved"]
         and inverse["complete_original_clone_planner_Owner10_19_and_external_ABI_preserved"]
         and inverse["original_bitwise_resource_limit_bytes"] == 56 << 20
         and not any(inverse[name] for name in
                     ("native_executed", "actual_Torch_executed", "old_image_evidence_transferred",
                      "numerical_or_resource_qualification_transferred", "runtime_qualified",
                      "full_pytorch_rewrite_complete")),
         "complete exact operator source parents, all original resource boundaries and no transferred qualification")
    build_path = application / "native/build.json"
    report = inputs.json(build_path, current["build_report"])
    need(binary == application / "native/heptatorch"
         and report["schema"] == "heptatorch.complete-runtime-build.v1"
         and report["status"] == "PASS_NATIVE_BUILD_ONLY"
         and report["all_inputs_unchanged"] is True and report["objects_reused"] is False
         and report["link_exit"] == 0
         and report["functions"] == current["functions"] == 2469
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
    need(binary.name == "heptatorch" and binary.parent.name == "native"
         and report_path == binary.parent / "build.json", "complete2469 primary build paths")
    selected = context(binary.parent.parent)
    return selected["bind_build"](report_path, binary)

