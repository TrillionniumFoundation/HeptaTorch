"""Complete common2678 native admission plus the original common2671 admission."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACKAGE = ROOT / "tools/current_runtime/unified_typed_classify_v1"
ORIGINAL = ROOT / "tests/rankn_typed_classify_v1/binding.py"
SOURCE_SHA256 = "828bf589d544ed5a8480402de209ae98d34ff333e16f17682457a84787fb15b7"
PARENT_SHA256 = "86b3f0c46811e6d310c669276334eb8c5b7090202ab9bef7e44a59cadb46fdc8"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


lock = json.loads((HERE / "adapter-lock.json").read_bytes())
for relative, pin in lock["fixed_producers"].items():
    raw = (ROOT / relative).read_bytes()
    need(len(raw) == pin["bytes"] and sha(raw) == pin["sha256"], "whole fixed admission producer: " + relative)
original = module(ORIGINAL, "common2678_complete_original_classification_binding")
reader = module(ROOT / "tests/rankn_join_promotion_v1/binding.py", "common2678_original_complete_native_reader")
base = module(ROOT / "tests/unified_isfinite_logical_not_v1/binding.py", "common2678_complete_parent_admission")
common = module(PACKAGE / "compose.py", "common2678_complete_composer")


def identity(path):
    raw = reader.read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def source_paths():
    own = [HERE / name for name in (
        "binding.py", "run.py", "adapter-lock.json", "execution-lock.json",
        "resource-profile.json", "replay.py", "replay-lock.json")]
    return sorted(set([*own, ORIGINAL, *original.source_paths(), *base.source_paths(), *common.source_paths(),
                       PACKAGE / "build.py", *[ROOT / path for path in lock["fixed_producers"]]]))


def parent_bind(base_build_report, parent_source):
    root = Path(base_build_report).resolve().parent.parent
    outer = json.loads(reader.read(root / "build.json"))
    admission = json.loads(reader.read(root / "source-admission.json"))
    need(Path(outer["native_build"]["path"]).resolve() == Path(base_build_report).resolve(),
         "explicit baseline report matches its complete outer build")
    donor_inputs = [Path(path) for path, pin in admission["inputs"].items()
                    if pin["sha256"] == "021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb"]
    need(len(donor_inputs) == 1, "one exact original2547 donor-parent input in baseline receipt")
    result = base.bind(base_build_report, Path(outer["native"]["path"]), PARENT_SHA256,
                       Path(outer["parent"]["path"]), donor_inputs[0])
    need(reader.read(Path(outer["source"]["path"])) == reader.read(parent_source),
         "entire new common parent equals the fully admitted original2671 image source")
    return result


effective_original = original.scope["source"]
need(sha(effective_original.encode()) == "bd341f1fc65f99b28a7d6e940564e704c64a72d34234e53223febb3202af3aa9",
     "entire original effective typed2560 binding")
old_paths = '''def source_paths():
    package = ROOT / "tools/current_runtime/rankn_typed_classify_v1"
    return [ROOT / name for name in INHERITED] + [
        path for path in sorted(package.rglob("*"))
        if path.is_file() and path.suffix in (".py", ".hepta", ".json") and "__pycache__" not in path.parts
    ]'''
old_domain = '''    original.need(admission["opcode"] == 60027 and admission["gradient_inputs_supported"] is True
                  and admission["output_dtype"] == "Bool" and admission["output_requires_grad"] is False
                  and admission["unary_input"] is True and admission["dtype_conversion"] is False and admission["complete_native_specialization_inverses"] is True,
                  "explicit binary noAD domain and all native derivations")'''
new_domain = '''    domain = admission["original_donor_report"]
    original.need(domain["opcode"] == 60027 and domain["existing_gradient_graphs_preserved"] is True
                  and domain["existing_gradient_input_flags_unchanged"] is True
                  and domain["output_dtype"] == "Bool" and domain["output_requires_grad"] is False
                  and domain["unary_input"] is True and domain["dtype_conversion"] is False
                  and domain["complete_native_specialization_inverses"] is True
                  and domain["actions"] == {"1": "isnan", "2": "isinf", "3": "isfinite"}
                  and domain["dtypes"] == [0, 1, 2, 4, 5, 6] and domain["maximum_rank"] == 64,
                  "exact typed donor scope and complete original native derivations")'''
edits = (
    ('SOURCE_SHA256 = "ef7434d951eb45054b0d783d2f9444ceabd6a1c9d071784198f49deac3ddf96f"',
     'SOURCE_SHA256 = "' + SOURCE_SHA256 + '"', 1),
    ('PARENT_SHA256 = "4d78f900c395ba41c71514340b77cbcc75643e3715002a25ce60cc6ae5eaf37d"',
     'PARENT_SHA256 = "' + PARENT_SHA256 + '"', 1),
    (old_paths, 'def source_paths():\n    return _source_paths()', 1),
    ('def bind(report_path, binary, source_sha256, parent_source):',
     'def bind(report_path, binary, source_sha256, parent_source, donor_parent_source):', 1),
    ('"tools/current_runtime/rankn_typed_classify_v1/compose.py"',
     '"tools/current_runtime/unified_typed_classify_v1/compose.py"', 1),
    ('composer.compose(parent_source, PARENT_SHA256)', 'composer.compose(parent_source, donor_parent_source)', 1),
    ('every original 2553 byte', 'every original common2671 byte', 1),
    (old_domain, new_domain, 1),
)
derived = effective_original
for before, after, count in edits:
    need(derived.count(before) == count and after not in derived, "complete binding-only substitution")
    derived = derived.replace(before, after)
inverse = derived
for before, after, count in reversed(edits):
    need(inverse.count(after) == count, "complete binding inverse site")
    inverse = inverse.replace(after, before)
need(inverse == effective_original, "entire original binding source restores")
scope = dict(__name__="common2678_complete_binding", __file__=str(ORIGINAL), _source_paths=source_paths)
exec(compile(derived, str(HERE / "derived-binding.py"), "exec"), scope)
DERIVATION = dict(schema="heptatorch.common2678.complete-binding-derivation.v1",
    original_effective_sha256=sha(effective_original.encode()), derived_sha256=sha(derived.encode()),
    complete_original_source_inverse=True, original_native_artifact_reader_unchanged=True,
    exact_source_metadata_field_mapping=True, donor_scope_not_expanded=True,
    missing_legacy_gradient_inputs_supported_field_not_assumed=True,
    actual_donor_graph_preservation_fields_both_required=True,
    edits=[dict(before=a, after=b, occurrences=n) for a,b,n in edits], inherited=original.DERIVATION)


def bind(report_path, binary, source_sha256, parent_source, donor_parent_source, base_build_report):
    execution = json.loads(reader.read(HERE / "execution-lock.json"))
    need(execution["status"] == "OBSERVED_COMPLETE_COLD_BUILD"
         and execution["source_sha256"] == source_sha256 == SOURCE_SHA256
         and isinstance(execution["native_sha256"], str) and len(execution["native_sha256"]) == 64
         and isinstance(execution["units"], int) and execution["units"] > 0,
         "a real complete common2678 cold-build identity is required before native admission")
    parent_result = parent_bind(base_build_report, parent_source)
    result = scope["bind"](report_path, binary, source_sha256, parent_source, donor_parent_source)
    units = execution["units"]
    need(result["native_sha256"] == execution["native_sha256"] and result["functions"] == 2678
         and result["objects"] == units, "observed exact complete common2678 ELF and object census")
    root = Path(report_path).resolve().parent.parent
    outer_raw = reader.read(root / "build.json")
    outer = json.loads(outer_raw)
    need(outer["schema"] == "heptatorch.common2678.build.v1" and outer["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY"
         and outer["functions"] == 2678 and outer["units"] == units, "complete actual common2678 builder report")
    for key in ("builder", "original_build_driver", "parent", "source", "source_admission", "native_build", "native"):
        pin = outer[key]
        need(identity(Path(pin["path"])) == {name: pin[name] for name in ("bytes", "sha256")},
             "whole physical outer artifact: " + key)
    need(Path(outer["native_build"]["path"]).resolve() == Path(report_path).resolve()
         and Path(outer["native"]["path"]).resolve() == Path(binary).resolve(), "same actual build and execution image")
    need(json.loads(reader.read(root / "source-admission.json")) == result["source_admission"],
         "entire physical source receipt equals fresh full recomposition")
    builder = module(PACKAGE / "build.py", "common2678_complete_build_inverse")
    unused_source, driver_proof = builder.derive()
    need(driver_proof == outer["whole_build_driver_derivation"], "whole common and primary build-driver inverses")
    native_report = json.loads(reader.read(report_path))
    native_inputs = {}
    for path, expected in native_report["inputs"].items():
        observed = identity(Path(path))
        need(observed == expected, "every actual portable input: " + path)
        native_inputs[path] = observed
    need(len(native_report["processes"]) == units + 1
         and len(native_inputs) == execution["portable_inputs"], "all observed compiler/linker processes and complete input census")
    processes = []
    for row in outer["processes"]:
        need(row["exit_code"] == 0 and row["stdout_EOF"] is True and row["stderr_EOF"] is True
             and row["timed_out"] is False, "all original outer processes terminate completely")
        for channel in ("stdout", "stderr"):
            pin = row[channel]
            need(identity(Path(pin["path"])) == {name: pin[name] for name in ("bytes", "sha256")},
                 "complete original outer stream")
        need(row["stderr"]["bytes"] == 0, "empty complete outer stderr")
        processes.append(row)
    need([row["name"] for row in processes] == ["partition", "native"], "both complete original build phases")
    need(reader.read(root / "build.json") == outer_raw, "entire outer report unchanged after readback")
    result.update(common_build_custody=dict(outer=identity(root / "build.json"), complete_native_inputs=native_inputs,
                  whole_build_driver_inverse=driver_proof, complete_outer_processes=processes,
                  native_units=units, native_processes=units+1, original_artifact_predicates_unchanged=True),
                  complete_original_common2671_admission=parent_result,
                  parent_numerical_qualification_transferred=False, binding_derivation=DERIVATION)
    return result

