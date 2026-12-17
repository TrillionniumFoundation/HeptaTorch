"""Complete original isfinite admission on the exact common2671 image."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_isfinite_layout_full_v1/binding.py"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


lock = json.loads((HERE / "finite-lock.json").read_bytes())
for relative, pin in lock["fixed_producers"].items():
    raw = (ROOT / relative).read_bytes()
    need(len(raw) == pin["bytes"] and sha(raw) == pin["sha256"], "entire fixed finite producer: " + relative)
common = load(HERE / "binding.py", "common2671_finite_complete_image_admission")
original = load(ORIGINAL, "common2671_finite_entire_original_binding")


def _source_paths():
    return sorted(set(original.source_paths() + common.source_paths()
                      + [ROOT / p for p in lock["fixed_producers"]]
                      + [HERE / p for p in ("finite_binding.py", "finite_run.py", "finite-lock.json")]))


raw = ORIGINAL.read_bytes()
text = raw.decode()
start = text.index("def source_paths():\n")
end = text.index("\ndef bind(", start)
old_paths = text[start:end]
old_domain = """    reader.need(admission['unchanged_parent_functions']==2541 and admission['exact_transitive_layout_dependencies']==72 and admission['functions']==2547,'entire three-wrapper domain')"""
new_domain = """    finite = admission['original_isfinite_report']
    reader.need(finite['unchanged_parent_functions']==2659 and finite['exact_transitive_layout_dependencies']==72 and finite['functions']==2665,'entire three-wrapper domain')"""
edits = [
    ("SOURCE='" + original.SOURCE + "'", "SOURCE='" + common.SOURCE_SHA256 + "'", 1),
    ("PARENT='" + original.PARENT + "'", "PARENT='" + common.PARENT_SHA256 + "'", 1),
    ("NATIVE='" + original.NATIVE + "'", "NATIVE='" + common.NATIVE_SHA256 + "'", 1),
    (old_paths, "def source_paths():\n    return _source_paths()\n", 1),
    ("def bind(binary,build_report,parent_source):", "def bind(binary,build_report,parent_source,donor_parent_source):", 1),
    ("proof=reader.bind(build_report,binary,SOURCE)", "proof=_common.bind(build_report,binary,SOURCE,parent_source,donor_parent_source)", 1),
    ("proof['objects']==46 and proof['functions']==2547", "proof['objects']==51 and proof['functions']==2671", 1),
    ("ROOT/'tools/current_runtime/rankn_isfinite_layout_v1/compose.py'", "ROOT/'tools/current_runtime/unified_isfinite_logical_not_v1/compose.py'", 1),
    ("composer.compose(parent_source,PARENT)", "composer.compose(parent_source,donor_parent_source)", 1),
    ("composer.inverse(actual,PARENT)", "_common._inverse_common(actual,composer)", 1),
    (old_domain, new_domain, 1),
]
derived = text
for before, after, count in edits:
    need(derived.count(before) == count and after not in derived, "one complete finite binding replacement")
    derived = derived.replace(before, after)
inverse = derived
for before, after, count in reversed(edits):
    need(inverse.count(after) == count, "one complete finite binding inverse site")
    inverse = inverse.replace(after, before)
need(inverse.encode() == raw, "every byte of the complete original finite binding restores")
DERIVATION = dict(schema="heptatorch.common2671.complete-finite-binding-derivation.v1",
                  original_sha256=sha(raw), derived_sha256=sha(derived.encode()),
                  complete_original_binding_inverse=True,
                  original_native_artifact_reader_unchanged=True,
                  complete_common_build_admission_required=True,
                  all72_original_transitive_layout_dependency_predicates_retained=True,
                  fixed_parent_functions=2662, intermediate_functions=2665, functions=2671,
                  edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])
scope = dict(__name__="common2671_finite_binding_body", __file__=str(ORIGINAL),
             _common=common, _source_paths=_source_paths)
exec(compile(derived, str(HERE / "derived-finite-binding.py"), "exec"), scope)
SOURCE, PARENT, NATIVE = (scope[n] for n in ("SOURCE", "PARENT", "NATIVE"))


def source_paths():
    return _source_paths()


def bind(binary, build_report, parent_source, donor_parent_source):
    result = scope["bind"](binary, build_report, parent_source, donor_parent_source)
    result["finite_binding_derivation"] = DERIVATION
    return result
