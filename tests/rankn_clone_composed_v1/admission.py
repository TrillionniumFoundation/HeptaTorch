"""Complete source/native admission for the unchanged clone gate on image2506."""
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMPOSER = ROOT / "tools/current_runtime/rankn_clone_composed_v1/compose.py"
SOURCE = "e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14"
NATIVE = "cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1"
COLD = ROOT / "tests/f64_trunc_profile_v1/cold_build.py"
COLD_SHA = "f617f8d99dd230cc7bb120cf19529cf57ad4f1994fa323359fe806efffc26cb4"


def load(path, name):
    before = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    if path.read_bytes() != before:
        raise ValueError("complete composed-gate dependency unchanged during load")
    return value


def verify_inputs():
    h = load(COMPOSER, "clone_composed_input_checker")
    lock = json.loads(h.read(HERE / "inputs-lock.json"))
    for name, expected in lock["original_gate_sources"].items():
        h.need(h.sha(h.read(ROOT / name)) == expected, "entire frozen clone gate input: " + name)
    return lock


def inventory():
    h = load(COMPOSER, "clone_composed_inventory_checker")
    paths = {ROOT / name for name in verify_inputs()["original_gate_sources"]}
    paths.update(HERE / name for name in ("admission.py", "run.py", "cross.py", "inputs-lock.json"))
    paths.update(COMPOSER.parent / name for name in ("compose.py", "source-lock.json"))
    return {str(path.relative_to(ROOT)):h.sha(h.read(path)) for path in sorted(paths)}


def bind(report, binary, source_sha256, parent_source, expected_parent_sha256,
         original_parent, logical_parent, layout_original_parent):
    verify_inputs()
    h = load(COMPOSER, "clone_composed_complete_source_gate")
    h.need(source_sha256 == SOURCE and expected_parent_sha256 == h.PARENT,
           "exact initial2506 source and2484 parent")
    h.need(h.sha(h.read(COLD)) == COLD_SHA, "complete unchanged original cold native binder")
    source, admission = h.compose(parent_source, original_parent, logical_parent,
                                   layout_original_parent, expected_parent_sha256)
    h.need(h.sha(source) == SOURCE and admission["functions"] == 2506
           and admission["complete_parent_inverse"] and admission["complete_parent_reconstruction"],
           "entire original clone and current logical/layout derivations")
    cold = load(COLD, "clone_composed_unchanged_cold_native_gate")

    def admit(runtime):
        h.need(runtime == source, "every actual runtime byte equals fully reconstructed2506 source")

    result = cold.bind(report, binary, source_sha256, admit)
    h.need(result["native_sha256"] == NATIVE and result["functions"] == 2506
           and result["objects"] == 45, "exact45-unit freshly compiled image2506")
    result.update(clone_composed_admission=admission, complete_parent_inverse=True,
                  complete_parent_reconstruction=True, unchanged_original_clone_derivation=True,
                  all_expected_function_bodies_bound=2506, standalone_source_sha256=SOURCE,
                  later_composition_aliases={}, ancestor_qualification_transferred=False)
    verify_inputs()
    return result


def runner(original_parent, logical_parent, layout_original_parent):
    lock = verify_inputs()
    path = ROOT / "tests/rankn_clone_autograd_v1/run.py"
    native = load(path, "clone_composed_entire_original_native_gate")
    native.s.need(Path(native.binder.__file__).resolve() == ROOT / "tests/rankn_clone_autograd_v1/binding.py",
                  "only the original complete source/native admission dependency is replaced")

    def admitted(report, binary, source_sha256, parent_source, expected_parent_sha256):
        return bind(report, binary, source_sha256, parent_source, expected_parent_sha256,
                    original_parent, logical_parent, layout_original_parent)

    native.binder = SimpleNamespace(bind=admitted)
    native.COMPOSED_GATE_DERIVATION = dict(original=str(path.relative_to(ROOT)),
        original_sha256=lock["original_gate_sources"][str(path.relative_to(ROOT))],
        original_source_modified=False, changed_function_definitions=[],
        only_rebound_dependency="binder", all_numerical_owner_lifetime_resource_predicates_unchanged=True)
    verify_inputs()
    return native
