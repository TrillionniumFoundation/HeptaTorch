"""Exact common2671 admission through the entire original native artifact reader."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_logical_not_v2/binding.py"
SOURCE_SHA256 = "86b3f0c46811e6d310c669276334eb8c5b7090202ab9bef7e44a59cadb46fdc8"
PARENT_SHA256 = "7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853"
NATIVE_SHA256 = "94f77adff46fb74192f3754e0195b6f0bdb68d50be1e8ad8a7fc6589b414eeb8"
PACKAGE = ROOT / "tools/current_runtime/unified_isfinite_logical_not_v1"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    raw = reader.read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


lock = json.loads((HERE / "adapter-lock.json").read_bytes())
for relative, pin in lock["fixed_producers"].items():
    raw = (ROOT / relative).read_bytes()
    need(len(raw) == pin["bytes"] and sha(raw) == pin["sha256"], "entire fixed admission producer: " + relative)
original = module(ORIGINAL, "common2671_complete_original_logical_binding")
reader = module(ROOT / "tests/rankn_join_promotion_v1/binding.py", "common2671_complete_original_artifact_reader")
common = module(PACKAGE / "compose.py", "common2671_complete_original_composer")


def _source_paths():
    paths = list(original.source_paths()) + common.source_paths()
    paths += [ROOT / p for p in lock["fixed_producers"]]
    paths += [HERE / n for n in ("binding.py", "run.py", "adapter-lock.json", "resource-profile.json")]
    return sorted(set(paths))


def _inverse_common(raw, composer):
    bodies = composer.functions(raw)
    source_lock = json.loads(composer.read(PACKAGE / "source-lock.json"))
    names = sorted(source_lock["logical_not_functions"])
    alias = bodies[composer.ALIAS]
    suffix = alias + b"".join(bodies[n] for n in names)
    need(raw.endswith(suffix), "entire common logical_not suffix for independent inverse")
    previous = composer.renamed(alias, composer.ALIAS, "command")
    restored = raw[:-len(suffix)].replace(bodies["command"], previous, 1)
    need(sha(restored) == source_lock["isfinite_source_sha256"], "every common2665 byte restored")
    finite = module(ROOT / "tools/current_runtime/rankn_isfinite_layout_v1/compose.py", "common2671_inverse_finite")
    parent = finite.inverse(restored, PARENT_SHA256)
    need(sha(parent) == PARENT_SHA256, "every fixed common2662 byte restored")
    return parent


effective_original = original.source
need(sha(effective_original.encode()) == "6b20280d5abeccce52ccd12e1100f476ce0e7868e31ef95d5eabf44f3a386374",
     "complete original effective2553 source binding")
old_paths = '''def source_paths():
    package = ROOT / "tools/current_runtime/rankn_logical_not_v2"
    return [ROOT / name for name in INHERITED] + [
        path for path in sorted(package.rglob("*"))
        if path.is_file() and path.suffix in (".py", ".hepta", ".json") and "__pycache__" not in path.parts
    ]'''
old_domain = '''    original.need(admission["opcode"] == 60026 and admission["gradient_inputs_supported"] is True
                  and admission["output_dtype"] == "Bool" and admission["output_requires_grad"] is False
                  and admission["unary_input"] is True and admission["dtype_conversion"] is False and admission["complete_native_specialization_inverses"] is True,
                  "explicit binary noAD domain and all native derivations")'''
edits = [
    ('SOURCE_SHA256 = "4d78f900c395ba41c71514340b77cbcc75643e3715002a25ce60cc6ae5eaf37d"', 'SOURCE_SHA256 = "' + SOURCE_SHA256 + '"', 1),
    ('PARENT_SHA256 = "021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb"', 'PARENT_SHA256 = "' + PARENT_SHA256 + '"', 1),
    (old_paths, 'def source_paths():\n    return _source_paths()', 1),
    ('def bind(report_path, binary, source_sha256, parent_source):',
     'def bind(report_path, binary, source_sha256, parent_source, donor_parent_source):', 1),
    ('"tools/current_runtime/rankn_logical_not_v2/compose.py"', '"tools/current_runtime/unified_isfinite_logical_not_v1/compose.py"', 1),
    ('composer.compose(parent_source, PARENT_SHA256)', 'composer.compose(parent_source, donor_parent_source)', 1),
    ('composer.inverse(actual, PARENT_SHA256)', '_inverse_common(actual, composer)', 1),
    ('every original 2547 byte', 'every original common2662 byte', 1),
    (old_domain, '    domain = admission["original_donor_report"]\n' + old_domain.replace('admission[', 'domain['), 1),
]
derived = effective_original
for before, after, count in edits:
    need(derived.count(before) == count and after not in derived, "one complete common binding substitution")
    derived = derived.replace(before, after)
inverse = derived
for before, after, count in reversed(edits):
    need(inverse.count(after) == count, "one complete common binding inverse site")
    inverse = inverse.replace(after, before)
need(inverse == effective_original, "every byte of the entire original binding restores")
scope = dict(__name__="common2671_complete_binding", __file__=str(ORIGINAL),
             _source_paths=_source_paths, _inverse_common=_inverse_common)
exec(compile(derived, str(HERE / "derived-binding.py"), "exec"), scope)
DERIVATION = dict(schema="heptatorch.common2671.complete-binding-derivation.v1",
                  original_wrapper=lock["fixed_producers"][str(ORIGINAL.relative_to(ROOT))],
                  original_effective_sha256=sha(effective_original.encode()), derived_sha256=sha(derived.encode()),
                  complete_original_source_inverse=True, original_native_artifact_reader_unchanged=True,
                  original_donor_scope_predicates_unchanged=True, edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits],
                  inherited=original.DERIVATION)


def source_paths():
    return _source_paths()


def bind(report_path, binary, source_sha256, parent_source, donor_parent_source):
    need(source_sha256 == SOURCE_SHA256, "explicit exact common2671 candidate")
    result = scope["bind"](report_path, binary, source_sha256, parent_source, donor_parent_source)
    need(result["native_sha256"] == NATIVE_SHA256 and result["functions"] == 2671 and result["objects"] == 51,
         "fixed complete common2671 ELF and all51 native units")
    root = Path(report_path).resolve().parent.parent
    outer_raw = reader.read(root / "build.json")
    outer = json.loads(outer_raw)
    need(outer["schema"] == "heptatorch.common2671.build.v1" and outer["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY"
         and outer["functions"] == 2671 and outer["units"] == 51, "complete actual common builder report")
    for key in ("builder", "original_build_driver", "parent", "source", "source_admission", "native_build", "native"):
        pin = outer[key]
        need(identity(Path(pin["path"])) == {k: pin[k] for k in ("bytes", "sha256")}, "whole original outer artifact: " + key)
    need(Path(outer["native_build"]["path"]).resolve() == Path(report_path).resolve()
         and Path(outer["native"]["path"]).resolve() == Path(binary).resolve(), "actual outer and executed image are identical")
    need(json.loads(reader.read(root / "source-admission.json")) == result["source_admission"],
         "entire physical composition receipt equals fresh complete recomposition")
    builder = module(PACKAGE / "build.py", "common2671_full_build_driver_inverse")
    unused_source, driver_proof = builder.derive()
    need(driver_proof == outer["whole_build_driver_derivation"], "entire original build-driver inverse reexecuted")
    native_report = json.loads(reader.read(report_path))
    native_inputs = {}
    for path, expected in native_report["inputs"].items():
        observed = identity(Path(path))
        need(observed == expected, "every physical portable input: " + path)
        native_inputs[path] = observed
    need(len(native_report["processes"]) == 52 and len(native_inputs) == 59, "all fixed51 compiler inputs and52 processes")
    processes = []
    for row in outer["processes"]:
        need(row["exit_code"] == 0 and row["stdout_EOF"] is True and row["stderr_EOF"] is True
             and row["timed_out"] is False, "all outer original processes terminate completely")
        for channel in ("stdout", "stderr"):
            pin = row[channel]
            need(identity(Path(pin["path"])) == {k: pin[k] for k in ("bytes", "sha256")}, "complete actual outer stream")
        need(row["stderr"]["bytes"] == 0, "empty complete outer stderr")
        processes.append(row)
    need([row["name"] for row in processes] == ["partition", "native"], "both complete original build phases")
    need(reader.read(root / "build.json") == outer_raw, "outer report unchanged after full read")
    result.update(common_build_custody=dict(outer=identity(root / "build.json"), complete_native_inputs=native_inputs,
                  whole_build_driver_inverse=driver_proof, complete_outer_processes=processes,
                  native_units=51, native_processes=52, original_artifact_predicates_unchanged=True),
                  binding_derivation=DERIVATION)
    return result
