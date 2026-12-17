"""Bind the complete2757 build, then reuse the unchanged original F64 Owner model."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "3683993a43f03bd068aac6f6fd7dbc2849f0a19e1e85b394204ddd7c1941ecd3"
TYPED = "8b3ec3da3d283bb2c345883bef008b672e46deaec6b27680088067080399105e"
F64 = "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"
NATIVE = "27e649da79c37abd600c65ba28c87b45bb1976527edb7db225eaa6cb96ba1a7a"
PARENT_PACKAGE = ROOT / "tests/common2712_f64_factory_successor_v1"
PARENT_FILES = {
    "adapter.py": "caa4893b518c35c44ba517b2696c134521891f8da6a70320b4879d54b9569c84",
    "admission.py": "7512c39026da605b47081e94780f9b4effa79ba5a34be3db4f61e022e3d3a07a",
    "binding.py": "8d73ad79b87e619634ab4e7f372e71f3c31a6db49bcdbbfdfd5b9c5fb024dcfd",
    "check.py": "53fac5cec02af11a7ac8a3d1a37718f2baee44b75c88fe8e50c03c77f01d8afe",
    "execution-lock.json": "ad49c1c944138ad0fc8fadcdf285fb88c0f648e90f408253c89b3bcc4d6e3793",
    "inputs-lock.json": "30e29948f9c9661a697bca71cb35e8d7b3d4e7523aae6ff3f1de5e8206ed4608",
    "run.py": "ca06a7b84568adc8b2cdd541837f775994b27bed7356e03a9a3de5877ee43d8d",
}
OWN = ("adapter.py", "binding.py", "run.py")


def parent_binding():
    path = PARENT_PACKAGE / "binding.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PARENT_FILES["binding.py"]:
        raise ValueError("entire original common2712 F64 model/admission binding")
    spec = importlib.util.spec_from_file_location("frontier_original2712_f64_model_binding", path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    if path.read_bytes() != raw:
        raise ValueError("original F64 binding changed while loading")
    return module


original = parent_binding()
need = original.need
sha = original.sha
identity = original.identity
bytes_identity = original.bytes_identity
save = original.save
load = original.load
Inputs = original.Inputs
census = original.census


def frontier():
    module = load(ROOT / "tests/common_frontier2757_v1/binding.py",
                  "frontier2757_f64_complete_build_admission")
    module.source_paths()
    return module


def fixed_inputs():
    paths = []
    for name, expected in PARENT_FILES.items():
        path = PARENT_PACKAGE / name
        need(identity(path)["sha256"] == expected, "complete unchanged original2712 file: " + name)
        paths.append(path)
    paths.extend(original.fixed_inputs())
    return paths


def source_paths():
    return sorted(set(fixed_inputs() + original.source_paths() + frontier().source_paths()
                      + [HERE / name for name in OWN]))


def bodies(path, expected, count):
    before = identity(path)
    raw = Path(path).read_bytes()
    need(before["sha256"] == expected and identity(path) == before
         and bytes_identity(raw) == {key: before[key] for key in ("bytes", "sha256")},
         "complete fixed model source: " + str(path))
    found = list(re.finditer(r'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?(?=^fn |\Z)',
                             raw.decode(), re.M | re.S))
    result = {match.group(1): match.group(0).encode() for match in found}
    need(len(found) == len(result) == count, "every complete unique model-source function")
    return result, before


def model_source_contract(source_path, typed_path, f64_path, ancestor_path):
    fixed_inputs()
    baseline = original.model_source_contract(f64_path, ancestor_path)
    current, current_identity = bodies(source_path, SOURCE, 2757)
    typed, typed_identity = bodies(typed_path, TYPED, 2748)
    f64, f64_identity = bodies(f64_path, F64, 2712)
    lock = json.loads((original.original.HERE / "source-lock.json").read_bytes())
    names = set(lock["complete_HIA_model_function_pins"])
    changed = {name for name in names if current[name] != f64[name]}
    need(changed == {"tensor_row_release"},
         "only declared typed release wrapper changes the original2712 F64 model bodies")
    need(current["tensor_row_release"] == typed["tensor_row_release"],
         "entire actual typed release wrapper comes from the exact2748 component")
    alias = "typedclone2711_previous_tensor_row_release"
    old_declaration = ("fn " + alias + "(").encode()
    need(current[alias] == typed[alias] and current[alias].count(old_declaration) == 1,
         "complete exact typed parent release alias in the executed source")
    recovered_release = current[alias].replace(old_declaration, b"fn tensor_row_release(", 1)
    need(recovered_release == f64["tensor_row_release"]
         and bytes_identity(recovered_release) == lock["complete_HIA_model_function_pins"]["tensor_row_release"],
         "every original tensor_row_release byte recovers from the actual2757 alias")
    for name in names - changed:
        need(current[name] == f64[name], "whole original2712 F64 model function: " + name)
    need(current["f64seedversion_original_seed"] == f64["f64seedversion_original_seed"],
         "whole original2712 seed alias remains in the actual2757 image")
    for path, before in ((source_path, current_identity), (typed_path, typed_identity),
                         (f64_path, f64_identity)):
        need(identity(path) == before, "all complete actual model sources unchanged")
    return dict(complete_original2712_model_contract=baseline,
        actual_source=current_identity, typed_component=typed_identity, f64_component=f64_identity,
        actual_model_functions={name: bytes_identity(current[name]) for name in sorted(names)},
        unchanged_original2712_model_functions=sorted(names - changed),
        changed_model_functions=sorted(changed),
        exact_typed_release_wrapper=bytes_identity(current["tensor_row_release"]),
        exact_original_release_alias=dict(name=alias, **bytes_identity(current[alias])),
        complete_original_release_inverse=bytes_identity(recovered_release),
        exact_original_f64_seed_alias=bytes_identity(current["f64seedversion_original_seed"]),
        original_Python_model_and_engine_unchanged=True,
        original_reference_values_versions_and_lifetimes_unchanged=True,
        all84_descriptor_words_and_all8_live_tables_required=True,
        native_executed_by_source_contract=False,
        component_numerical_qualification_transferred=False)


def bind(args):
    proof = frontier().bind(args.build_report, args.binary)
    need(proof["source_sha256"] == SOURCE and proof["functions"] == 2757
         and isinstance(proof["objects"], dict) and proof["objects"],
         "actual complete2757 source, native objects and executable")
    actual_native = proof["native_sha256"]
    need(isinstance(actual_native, str) and re.fullmatch("[0-9a-f]{64}", actual_native)
         and identity(args.binary)["sha256"] == actual_native
         and NATIVE == actual_native, "only the exact newly admitted2757 executable")
    root = Path(args.build_report).resolve().parent.parent
    outer_path = root / "build.json"
    outer_raw = outer_path.read_bytes()
    outer = json.loads(outer_raw)
    source_path = Path(outer["source"]["path"])
    typed_path = Path(outer["components"]["typed"]["path"])
    f64_path = Path(outer["components"]["f64"]["path"])
    need(source_path.resolve() == (root / "aggregate.hepta").resolve(),
         "actual current2757 complete source")
    proof["explicit_original_f64_factory_model_source_contract"] = model_source_contract(
        source_path, typed_path, f64_path, args.ancestor_source)
    adapter = load(HERE / "adapter.py", "frontier2757_complete_f64_runner_inverse")
    proof["whole_original_four_case_runner_inverse"] = adapter.derive()[1]
    need(outer_path.read_bytes() == outer_raw, "complete outer receipt unchanged through model binding")
    proof["original_four_cases_and_full_Owner_predicates_unchanged"] = True
    proof["component_numerical_qualification_transferred"] = False
    return proof
