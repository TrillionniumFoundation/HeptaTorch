"""Project the old ten build fields only after the complete2444 two-cold/source admission."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING_PATH = ROOT / "tests/nested_options_int32_compare_v1/binding.py"
BINDING_SHA = "216d6bb3c8b9335834595ddca34f210b18c9eeba104a37eba10e12cfccfc76ac"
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
    source = load(ROOT / "tests/rankn_int32_compare_v1/sources.py", "complete_comparison_source_admission")
    source_proof = source.check()
    need(hashlib.sha256(BINDING_PATH.read_bytes()).hexdigest() == BINDING_SHA,
         "exact whole complete2444 receiving admission")
    binding = load(BINDING_PATH, "complete2444_unary_receiving_admission")
    inputs = binding.Inputs()
    for path, fact in source_proof["complete_inputs"].items():
        inputs.read(path, fact)
    current, inverse, binary, cold = binding.admit_application(application, inputs)
    # The first result is the complete artifact proof; candidate metadata is separate.
    candidate = inputs.json(application / "candidate.json")
    need(candidate["schema"] == "heptatorch.nested-options-int32-compare.cold-build.v1"
         and candidate["status"] == "PASS_COMPLETE2444_INT32_COMPARE_NATIVE_BUILD_ONLY"
         and candidate["prefix"] == "hianestedint32compare"
         and candidate["native_int32_comparison_added_functions"] == 4
         and candidate["native_int32_comparison_changed_functions"] == 1
         and candidate["native_int32_comparison_command_callee_edits"] == 1
         and candidate["unchanged_original_acquire2440_functions"] == 2439
         and candidate["complete_original_acquire2440_source_and_admission_reexecuted"]
         and candidate["complete_original_acquire2440_source_inverse_required"]
         and candidate["int32_comparison_opcode"] == 153
         and candidate["int32_comparison_version"] == 1
         and candidate["int32_comparison_actions"] == ["eq", "ne", "lt", "le", "gt", "ge"]
         and candidate["int32_comparison_input_dtype"] == 7
         and candidate["int32_comparison_input_width"] == 4
         and candidate["int32_comparison_output_dtype"] == 1
         and candidate["int32_comparison_output_width"] == 1
         and candidate["int32_comparison_geometry_width"] == 8
         and candidate["original_I64_comparison_math_and_Bool_layout_bodies_unchanged"]
         and candidate["full_original_I64_comparison2566_inputs15396_calls_required"]
         and candidate["full_original_I64_comparison8_raw_controls_required"]
         and candidate["original_comparison24MiB6_allocation_failures_and6_recoveries_required"]
         and candidate["full_new_Int32_comparison_Bool_layout_Owner_and_resource_gates_required"]
         and candidate["all_original_acquire2440_populations_required_on_this_successor"]
         and not candidate["original_acquire2440_numerical_qualification_transferred"],
         "complete comparison source boundary, all original populations and exact new signed32 domain")
    need(candidate["functions"] == current["functions"] == 2444
         and candidate["units"] == current["units"]
         and candidate["source_sha256"] == current["source_sha256"] == cold["source_sha256"]
         and candidate["native_sha256"] == current["native_sha256"] == cold["native_sha256"],
         "candidate metadata, complete admitted artifact and both cold builds agree")
    build_path = application / "native/build.json"
    report = inputs.json(build_path, current["build_report"])
    need(binary == application / "native/heptatorch"
         and current["functions"] == report["functions"] == 2444
         and current["units"] == report["units_planned"] == len(report["units"])
         and current["native_sha256"] == report["native_sha256"] ==
             current["artifacts"]["heptatorch"]["sha256"]
         and current["source_sha256"] == report["source_sha256"],
         "exact complete source, full unit population and primary executable")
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
    need(binary.name == "heptatorch" and binary.parent.name == "native"
         and report_path == binary.parent / "build.json",
         "complete2444 primary build paths")
    selected = context(binary.parent.parent)
    return selected["bind_build"](report_path, binary)
