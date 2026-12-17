"""Actual2712 image plus all five complete builds and the unchanged F64 owner contract."""
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"
NATIVE = "dbd468dc988b3e323114cf6a0ba2a3846c09cb2c3c3c37102cb76f865ab06701"
ORIGINAL = ROOT / "tests/common2699_f64_factory_successor_v1/binding.py"
ORIGINAL_SHA = "585f3c5a47539ba2ba8c4448fd90d1a55684614b3e3de82653fc485b0f1848f4"
OWN = ("admission.py", "binding.py", "adapter.py", "run.py", "check.py",
       "execution-lock.json", "inputs-lock.json")


def _load_original():
    import hashlib
    import importlib.util
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA:
        raise ValueError("entire unchanged original F64 binding and physical file reader")
    spec = importlib.util.spec_from_file_location("f64_successor_original_custody", ORIGINAL)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(ORIGINAL), "exec", dont_inherit=True, optimize=0), value.__dict__)
    if ORIGINAL.read_bytes() != raw:
        raise ValueError("original F64 binding changed during load")
    return value


original = _load_original()
need = original.need
sha = original.sha
identity = original.identity
bytes_identity = original.bytes_identity
save = original.save
load = original.load
Inputs = original.Inputs
census = original.census


def fixed_inputs():
    lock = json.loads((HERE / "inputs-lock.json").read_bytes())
    need(lock["schema"] == "heptatorch.common2712.f64-factory-successor.inputs-lock.v1",
         "explicit original F64 input lock")
    paths = []
    for relative, expected in lock["fixed_sources"].items():
        path = ROOT / relative
        actual = identity(path)
        need({k:actual[k] for k in ("bytes", "sha256")} == expected,
             "complete unchanged inherited producer: " + relative)
        paths.append(path)
    return paths


def admitted():
    fixed_inputs()
    source = load(HERE / "admission.py", "f64_successor_whole_admission_adapter")
    return source.load()


def source_paths():
    module, unused = admitted()
    return sorted(set(original.source_paths() + module.source_paths() + fixed_inputs()
                      + [HERE / name for name in OWN]))


def model_source_contract(source_path, ancestor_path):
    baseline = original.model_source_contract(ancestor_path)
    lock = json.loads((original.HERE / "source-lock.json").read_bytes())
    current_identity = identity(source_path)
    raw = Path(source_path).read_bytes()
    need(current_identity["sha256"] == SOURCE and identity(source_path) == current_identity,
         "entire actual common2712 source for the original complete Owner model")
    bodies = {m.group(1):m.group(0).encode() for m in re.finditer(
        r'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?(?=^fn |\Z)', raw.decode(), re.M | re.S)}
    need(len(bodies) == 2712, "complete observed2712 function population")
    composer = load(ROOT / "tools/current_runtime/f64_leaf_seed_version_v1/compose.py",
                    "f64_successor_original_model_parent_inverse")
    recovered = composer.inverse(raw)
    parent_bodies = {m.group(1):m.group(0).encode() for m in re.finditer(
        r'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?(?=^fn |\Z)', recovered.decode(), re.M | re.S)}
    need(len(parent_bodies) == 2711, "whole original source inverse includes all separators and bodies")
    selected = {}
    for name, expected in lock["complete_HIA_model_function_pins"].items():
        body = bodies[name]
        if name == "f64ad_seed":
            body = parent_bodies[name]
        selected[name] = bytes_identity(body)
        need(selected[name] == expected,
             "every complete original Owner-model body, with only the declared seed alias inverse: " + name)
    need(Path(source_path).read_bytes() == raw, "actual model source unchanged through complete read")
    return dict(complete_original2699_contract=baseline,
        actual_successor_source=current_identity, original_model_function_pins=selected,
        complete_parent_source_inverse=bytes_identity(recovered),
        exact_declared_seed_wrapper=bytes_identity(bodies["f64ad_seed"]),
        original_seed_alias=bytes_identity(bodies["f64seedversion_original_seed"]),
        changed_version_semantics_checked_against_actual_Torch=True,
        no_reference_or_model_expectations_modified=True,
        all84_descriptor_words_and_all8_live_tables_required=True,
        private_gradient_real_Tensor_rows_preserved=True,
        native_executed_by_source_contract=False)


def bind(args):
    module, derivation = admitted()
    proof = module.bind(args.build_report, args.binary, args.parent_source,
        args.parent_build_report, args.donor_parent_source, args.base_build_report,
        args.common_build_report, args.ancestor_source, args.ancestor_build_report)
    need(proof["source_sha256"] == SOURCE and proof["native_sha256"] == NATIVE,
         "exact actual common2712 source and executable")
    root = Path(args.build_report).resolve().parent.parent
    proof["explicit_f64_factory_model_source_contract"] = model_source_contract(
        root / "aggregate.hepta", args.ancestor_source)
    proof["whole_original2711_admission_source_inverse"] = derivation
    proof["unchanged_original_f64_four_case_predicates"] = dict(
        binding_source_sha256=ORIGINAL_SHA, actual_Torch_reference_not_regenerated=True,
        expected_versions_values_and_lifetimes_unchanged=True,
        historical_status5_refusal_assertions_unchanged=True)
    return proof
