"""Project all twelve original binary build fields only after the complete2413 two-cold/source admission."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING_PATH = ROOT / "tests/nested_options_int32_public_ad_capacity_layout_v1/binding.py"
BINDING_SHA = "ea0d116327312d4ed69d9937d681020fbe93173e5f87cb23663e2346847755ff"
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
    source = load(HERE / "sources.py", "complete_binary_source_admission")
    source_proof = source.check()
    need(hashlib.sha256(BINDING_PATH.read_bytes()).hexdigest() == BINDING_SHA,
         "exact whole complete2413 receiving admission")
    binding = load(BINDING_PATH, "complete2413_binary_receiving_admission")
    inputs = binding.Inputs()
    for path, fact in source_proof["complete_inputs"].items():
        inputs.read(path, fact)
    current, inverse, binary, cold = binding.admit_application(application, inputs)
    candidate = inputs.json(application / "candidate.json")
    need(candidate["schema"] == "heptatorch.nested-options-int32-public-ad-capacity-layout.cold-build.v1"
         and candidate["native_private_binary_layout_functions"] == 4
         and candidate["native_private_binary_layout_changed_functions"] == 1
         and candidate["private_binary_layout_tensor_callee_edits"] == 1
         and candidate["unchanged_capacity2409_parent_functions"] == 2408
         and candidate["complete_capacity2409_and_empty2379_and_common2375_sources_reconstructed"]
         and candidate["complete_original_capacity_planner_and_Owner10_19_unchanged"]
         and candidate["original_I64_F32_layout_and_whole_nonempty_suffix_unchanged"]
         and candidate["empty_C_extension_source_present"]
         and not candidate["original2379_or_capacity2409_numerical_qualification_transferred"],
         "entire2413 capacity and four-function binary layout source proof; no parent numeric transfer")
    need(candidate["functions"] == current["functions"] == 2413
         and candidate["units"] == current["units"]
         and candidate["source_sha256"] == current["source_sha256"] == cold["source_sha256"]
         and candidate["native_sha256"] == current["native_sha256"] == cold["native_sha256"],
         "complete candidate matches the admitted primary artifact and both cold builds")
    build_path = application / "native/build.json"
    report = inputs.json(build_path, current["build_report"])
    need(binary == application / "native/heptatorch"
         and current["functions"] == report["functions"] == 2413
         and current["units"] == report["units_planned"] == len(report["units"])
         and current["native_sha256"] == report["native_sha256"] ==
             current["artifacts"]["heptatorch"]["sha256"]
         and current["source_sha256"] == report["source_sha256"],
         "exact complete source, full unit population and primary executable")
    view = dict(binding_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        binding_schema="heptatorch.rankn150.complete2413.v1",report_path=str(build_path),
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
    need(binary.name == "heptatorch" and binary.parent.name == "native"
         and report_path == binary.parent / "build.json",
         "complete2413 primary build paths")
    selected = context(binary.parent.parent)
    return selected["bind_build"](report_path, binary)
