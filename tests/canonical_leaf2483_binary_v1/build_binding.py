"""Project all twelve unchanged binary build fields from the complete canonical-leaf2483 source and fresh cold pair."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING_PATH = HERE / "binding.py"
BINDING_SHA = "36f4d4bae55fb1b29609e6b2f64f2941c01ed5b91064f68d3dc039797dc9af89"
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
    need(candidate["schema"] == "heptatorch.public-leaf-canonical-handle.cold-build.v1"
         and candidate["status"] == "PASS_COMPLETE_LEAF_SIDE_TWO_COLD_BUILDS_ONLY"
         and candidate["profile"] == "public-leaf-canonical-handle2483-v1"
         and candidate["selected_parent_profile"] == "2483" and candidate["side"] == "candidate"
         and candidate["functions"] == current["functions"] == 2483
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
         and current["functions"] == report["functions"] == 2483
         and current["units"] == report["units_planned"] == len(report["units"])
         and current["native_sha256"] == report["native_sha256"] ==
             current["artifacts"]["heptatorch"]["sha256"]
         and current["source_sha256"] == report["source_sha256"],
         "exact complete source, full unit population and primary executable")
    view = dict(binding_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        binding_schema="heptatorch.rankn150.complete-canonical-leaf2483.v1",report_path=str(build_path),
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
