"""Reversibly move the complete original F64 model admission to the actual 2776 build."""
import hashlib
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL_PACKAGE = ROOT / "tests/common2757_f64_factory_successor_v1"
ORIGINAL_FILES = {
    "adapter.py": "a9933a88a691de0c66497ba7b6b62fd9960c9115b814456f30d4d87167ee9873",
    "binding.py": "82f8939050ba662a2c1b6fefece665709e671d2a7679dc866ad44d1f2f4f1492",
    "run.py": "9be93ad2db316a3dde623a0061a4ca19767b406fd9548081157c62dcf26de5a2",
}


def _need(value, message):
    if not value:
        raise ValueError(message)


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _originals():
    paths = []
    for name, expected in ORIGINAL_FILES.items():
        path = ORIGINAL_PACKAGE / name
        _need(_sha(path.read_bytes()) == expected, "entire original common2757 F64 producer: " + name)
        paths.append(path)
    return paths


def derive():
    _originals()
    path = ORIGINAL_PACKAGE / "binding.py"
    raw = path.read_bytes()
    edits = [
        ("3683993a43f03bd068aac6f6fd7dbc2849f0a19e1e85b394204ddd7c1941ecd3",
         "89464148309c082426a4dea33832a6e63cb8c2cb9b3bb91290fc406f7b2f4ba2", 1),
        ("27e649da79c37abd600c65ba28c87b45bb1976527edb7db225eaa6cb96ba1a7a",
         "6451b1a5da266abe0d9f5ca9ad16d08b9d0fb3922e7545151a3bb720567d49eb", 1),
        ('ROOT / "tests/common_frontier2757_v1/binding.py"',
         'ROOT / "tests/typed_clone_view_common2765_v1/binding.py"', 1),
        ('typed_path = Path(outer["components"]["typed"]["path"])',
         'typed_path = Path(args.typed_source).resolve(strict=True)', 1),
        ('f64_path = Path(outer["components"]["f64"]["path"])',
         'f64_path = Path(args.f64_source).resolve(strict=True)', 1),
        ("2757", "2776", 10),
        ("    need(current[\"tensor_row_release\"] == typed[\"tensor_row_release\"],\n         \"entire actual typed release wrapper comes from the exact2748 component\")\n",
         "    view_alias = \"typedview2765_previous_tensor_row_release\"\n    view_declaration = (\"fn \" + view_alias + \"(\").encode()\n    need(current[view_alias].count(view_declaration) == 1,\n         \"one complete view-parent release alias declaration in the actual2776 source\")\n    recovered_typed_release = current[view_alias].replace(view_declaration, b\"fn tensor_row_release(\", 1)\n    need(recovered_typed_release == typed[\"tensor_row_release\"],\n         \"every typed2748 release-wrapper byte recovers from the actual2776 parent alias\")\n", 1),
        ("        exact_typed_release_wrapper=bytes_identity(current[\"tensor_row_release\"]),\n",
         "        exact_typed_release_wrapper=bytes_identity(recovered_typed_release),\n        exact_view_release_wrapper=bytes_identity(current[\"tensor_row_release\"]),\n        exact_view_parent_release_alias=dict(name=view_alias, **bytes_identity(current[view_alias])),\n        complete_typed_release_inverse=bytes_identity(recovered_typed_release),\n", 1),
    ]
    derived = raw
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        _need(derived.count(a) == count and b not in derived, "exact entire F64 binding substitution: " + before)
        derived = derived.replace(a, b)
    recovered = derived
    for before, after, count in reversed(edits):
        a, b = before.encode(), after.encode()
        _need(recovered.count(b) == count, "whole F64 binding inverse cardinality")
        recovered = recovered.replace(b, a)
    _need(recovered == raw and path.read_bytes() == raw,
          "every original F64 numerical model and complete physical-source predicate restores")
    proof = dict(schema="heptatorch.typedview2776.whole-f64-model-binding-inverse.v1",
        original=dict(bytes=len(raw), sha256=_sha(raw)),
        derived=dict(bytes=len(derived), sha256=_sha(derived)),
        edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits],
        whole_original_file_inverse=True, original_Python_model_and_engine_unchanged=True,
        original_complete20_HIA_model_function_contract_preserved=True,
        original_reference_values_versions_and_lifetimes_unchanged=True,
        all84_descriptor_words_and_all8_live_tables_required=True,
        component_numerical_qualification_transferred=False)
    return derived, proof


def _admit():
    source, proof = derive()
    value = types.ModuleType("typedview2776_complete_original_f64_model_admission")
    value.__file__ = str(Path(__file__).resolve())
    exec(compile(source, str(ORIGINAL_PACKAGE / "binding.py") + ":typedview2776",
                 "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value, proof


_current, _derivation = _admit()
for _name in ("SOURCE", "NATIVE", "need", "sha", "identity", "bytes_identity", "save",
              "load", "Inputs", "census"):
    globals()[_name] = getattr(_current, _name)


def source_paths():
    return sorted(set(_current.source_paths() + _originals()))


def bind(args):
    before = {str(path.relative_to(ROOT)): identity(path) for path in source_paths()}
    proof = _current.bind(args)
    current_source, current_derivation = derive()
    need(current_derivation == _derivation, "entire original F64 binding inverse unchanged")
    need({str(path.relative_to(ROOT)): identity(path) for path in source_paths()} == before,
         "all original and current F64 model-binding producers unchanged")
    proof["whole_original_common2757_f64_model_binding_inverse"] = _derivation
    proof["component_numerical_qualification_transferred"] = False
    return proof
