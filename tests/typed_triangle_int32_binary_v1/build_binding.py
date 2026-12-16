"""Project all twelve original binary build fields only after the complete2440 two-cold/source admission."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING_PATH = ROOT / "tests/nested_options_int32_public_ad_acquire_v1/binding.py"
BINDING_SHA = "fb00274a69bf6e23fa81ac1a94d8b75da0aa318f9f41748a644e2c821ea89df1"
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
         "exact whole complete2440 receiving admission")
    binding = load(BINDING_PATH, "complete2440_binary_receiving_admission")
    inputs = binding.Inputs()
    for path, fact in source_proof["complete_inputs"].items():
        inputs.read(path, fact)
    current, inverse, binary, cold = binding.admit_application(application, inputs)
    candidate = inputs.json(application / "candidate.json")
    need(candidate["schema"] == "heptatorch.nested-options-int32-public-ad-acquire.cold-build.v1"
         and candidate["status"] == "PASS_COMPLETE2440_PUBLIC_ACQUIRE_NATIVE_BUILD_ONLY"
         and candidate["native_private_binary_layout_functions"] == 4
         and candidate["native_private_binary_layout_changed_functions"] == 1
         and candidate["private_binary_layout_tensor_callee_edits"] == 1
         and candidate["intermediate_layout2413_unchanged_capacity2409_parent_functions"] == 2408
         and candidate["complete_capacity2409_and_empty2379_and_common2375_sources_reconstructed"]
         and candidate["intermediate2413_original_capacity_planner_and_Owner10_19_unchanged"]
         and candidate["original_I64_F32_layout_and_whole_nonempty_suffix_unchanged"]
         and candidate["empty_C_extension_source_present"]
         and not candidate["original2379_or_capacity2409_numerical_qualification_transferred"]
         and candidate["native_clone_planner_changed_functions"] == 1
         and candidate["native_clone_planner_added_functions"] == 0
         and candidate["complete_original2413_source_and_admission_reexecuted"]
         and candidate["complete_unchanged_Owner_definitions"] == 10
         and candidate["complete_unchanged_Owner_imports"] == 19
         and candidate["original20MiB_and128MiB_resource_limits_retained"]
         and candidate["native_typed_triangle_added_functions"] == 27
         and candidate["native_typed_triangle_changed_functions"] == 5
         and candidate["intermediate_typed2440_unchanged_clone2413_functions"] == 2408
         and candidate["complete_clone2413_typed2435_and_common2409_source_inverses_required"]
         and candidate["complete_clone2413_parent_source_sha256"] ==
             "74b4dbd2960db22d76bccaff91a7997281e6a7583a41d2905e0d9657012eada9"
         and candidate["complete_clone_planner_and_all_four_private_binary_helpers_preserved"]
         and candidate["intermediate_typed2440_complete_original_F32_paths_and_all_previous_public_versions_preserved"]
         and candidate["native_direct_first_changed_intermediate_functions"] == 4
         and candidate["native_direct_first_added_functions"] == 1
         and candidate["complete_intermediate2439_source_inverse_required"]
         and candidate["typed_direct_first_gradient_version"] == 0
         and candidate["typed_user_view_first_gradient_version"] == 1
         and candidate["complete_original_view_first_binding_scatter_and_IEEE_regions_preserved"]
         and candidate["all_original_and_new_typed_numerical_Owner_lifetime_and_resource_populations_required"]
         and not candidate["original2413_numerical_qualification_transferred"]
         and not candidate["typed2440_numerical_or_actual_Torch_qualification_transferred"]
         and candidate["native_explicit_public_acquire_changed_functions"] == 1
         and candidate["native_explicit_public_acquire_added_functions"] == 0
         and candidate["unchanged_original_typed2440_functions"] == 2439
         and candidate["complete_original_typed2440_source_and_admission_reexecuted"]
         and candidate["complete_original_typed2440_source_inverse_required"]
         and candidate["explicit_public_acquire_opcode"] == 221
         and candidate["explicit_public_acquire_version"] == 2
         and candidate["explicit_public_acquire_action"] == 12
         and candidate["explicit_public_acquire_amount"] == 1
         and candidate["all_original_getters_public_count_decoder_acquire_and_drop_bodies_unchanged"]
         and candidate["existing_action11_refusal_and_all_original_version_domains_unchanged"]
         and candidate["complete_typed_version3_outer_and_F32_version2_fallback_preserved"]
         and candidate["original_exact720_public_count3_and_three_releases_required"]
         and candidate["full720_lifecycle_5436_same_graph_and_all_original2440_same_image_gates_required"]
         and not candidate["original_typed2440_cold_or_numerical_qualification_transferred"],
         "entire public-acquire2440 typed/direct/clone admission and all four private binary helpers; no parent numeric transfer")
    need(candidate["functions"] == current["functions"] == 2440
         and candidate["units"] == current["units"]
         and candidate["source_sha256"] == current["source_sha256"] == cold["source_sha256"]
         and candidate["native_sha256"] == current["native_sha256"] == cold["native_sha256"],
         "complete candidate matches the admitted primary artifact and both cold builds")
    build_path = application / "native/build.json"
    report = inputs.json(build_path, current["build_report"])
    need(binary == application / "native/heptatorch"
         and current["functions"] == report["functions"] == 2440
         and current["units"] == report["units_planned"] == len(report["units"])
         and current["native_sha256"] == report["native_sha256"] ==
             current["artifacts"]["heptatorch"]["sha256"]
         and current["source_sha256"] == report["source_sha256"],
         "exact complete source, full unit population and primary executable")
    view = dict(binding_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        binding_schema="heptatorch.rankn150.complete2440.v1",report_path=str(build_path),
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
         "complete2440 primary build paths")
    selected = context(binary.parent.parent)
    return selected["bind_build"](report_path, binary)
