"""Bind exact2506, preserving original reduction locks and the complete copy inverse."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14"
NATIVE = "cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1"
PRE_COPY2444 = "5936df74b21a29e85726f6a2dc774e98beca947a655d0da120904d985f77dd09"
DEPENDENCY = "rankn_descriptor_valid"
DEPENDENCY_ALIAS = "rankn_clone_ad_previous_rankn_descriptor_valid"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(path.read_bytes() == raw, "entire composed binding dependency remains unchanged")
    return result


def definitions(raw):
    text = raw.decode()
    return {node.name:ast.get_source_segment(text, node) for node in ast.parse(text).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


class Binding:
    SOURCE_SHA256 = SOURCE

    def __init__(self, suite, source_admission, derivation, source_paths, verify_inputs):
        self.suite = suite
        self.source_admission = source_admission
        self.derivation = derivation
        self.source_paths = source_paths
        self.verify_inputs = verify_inputs

    def common(self, report_path, binary, source_sha256):
        self.verify_inputs()
        need(source_sha256 == SOURCE and self.source_admission is not None,
             "exact composed2506 source and explicit complete source admission")
        composer = load(ROOT / "tools/current_runtime/rankn_clone_composed_v1/compose.py",
                        "extensions_composed_original_source")
        raw = composer.read(self.source_admission)
        record = json.loads(raw)
        need(record["schema"] == "heptatorch.rankn-clone-composed.source.v1"
             and record["status"] == "PASS_COMPLETE_SOURCE_INVERSE"
             and record["source_sha256"] == SOURCE and record["functions"] == 2506,
             "complete selected composed2506 source record")

        def source(expected):
            selected = [Path(path) for path, pin in record["inputs"].items() if pin["sha256"] == expected]
            need(len(selected) == 1, "one exact complete source for each admitted ancestor")
            return selected[0]

        layout, copy, logical, original = (source(value) for value in
            (composer.PARENT, composer.ORIGINAL, composer.LOGICAL, composer.LAYOUT_ORIGINAL))
        admission = load(ROOT / "tests/rankn_clone_composed_v1/admission.py",
                         "extensions_composed_unchanged_complete_admission")
        bound = admission.bind(report_path, binary, source_sha256, layout, composer.PARENT,
                               copy, logical, original)
        need(bound["clone_composed_admission"] == record and bound["source_sha256"] == SOURCE
             and bound["native_sha256"] == NATIVE and bound["functions"] == 2506 and bound["objects"] == 45,
             "every actual45-unit product and complete original source admission rebound")
        runtime = composer.read(Path(report_path).resolve().parent / "runtime.hepta")
        need(sha(runtime) == SOURCE and runtime == composer.read(self.source_admission.with_name("aggregate.hepta")),
             "entire executed source equals the exact original aggregate")
        clone = load(ROOT / "tools/current_runtime/rankn_clone_autograd_v1/compose.py",
                     "extensions_composed_original_clone_inverse")
        parent = composer.read(layout)
        need(clone.inverse(runtime, composer.PARENT) == parent,
             "all2506 bytes recover the exact2484 source through unchanged clone inverse")
        need(composer.read(self.source_admission) == raw,
             "original complete composed source record unchanged")
        bound.update(source_admission_record=dict(path=str(self.source_admission), **identity(raw)),
                     complete_selected_source_inverse=True, original_files_modified=False,
                     mathematical_kernel_edits=False, qualification_transferred=False)
        self.verify_inputs()
        return bound, runtime, parent, copy, logical

    def reduction_binding(self, runtime, parent):
        lock = self.verify_inputs()
        entry = lock["suites"][self.suite]
        path = ROOT / entry["original_binding"]
        raw = path.read_bytes()
        folder = ROOT / "tools/current_runtime" / entry["folder"]
        dependencies_raw = (folder / "source-lock.json").read_bytes()
        dependencies = json.loads(dependencies_raw)["dependencies"]
        clone = load(ROOT / "tools/current_runtime/rankn_clone_autograd_v1/compose.py",
                     "extensions_composed_dependency_symbols")
        inherited = clone.functions(parent)
        projection = {}

        def selected(functions, entire_source):
            need(entire_source == runtime and sha(entire_source) == SOURCE,
                 "original dependency checks inspect the complete admitted2506 source")
            changed = {name for name, expected in dependencies.items() if sha(functions[name]) != expected}
            need(changed == {DEPENDENCY}, "exactly one admitted historical reduction dependency changed")
            original = clone.renamed(functions[DEPENDENCY_ALIAS], DEPENDENCY_ALIAS, DEPENDENCY)
            need(original == inherited[DEPENDENCY] and sha(original) == dependencies[DEPENDENCY],
                 "entire retained descriptor alias exactly restores the original locked dependency")
            projection[DEPENDENCY] = dict(actual_wrapper=identity(functions[DEPENDENCY]),
                retained_alias=DEPENDENCY_ALIAS, complete_alias=identity(functions[DEPENDENCY_ALIAS]),
                restored_original=identity(original), complete_alias_inverse=True,
                original_dependency_hash=dependencies[DEPENDENCY], original_dependency_lock_unchanged=True)
            projected = dict(functions)
            projected[DEPENDENCY] = original
            need(set(projected) == set(functions)
                 and {name for name in functions if projected[name] != functions[name]} == {DEPENDENCY},
                 "only the fully admitted retained dependency body is projected")
            return projected

        before = (b"    functions = compose.functions(runtime)" if self.suite == "arg"
                  else b"    functions = composer.functions(raw)")
        after = (b"    functions = _composed_dependencies(compose.functions(runtime), runtime)" if self.suite == "arg"
                 else b"    functions = _composed_dependencies(composer.functions(raw), raw)")
        need(raw.count(before) == 1 and after not in raw, "one complete original dependency-selection assignment")
        adapted = raw.replace(before, after, 1)
        need(adapted.count(after) == 1 and adapted.replace(after, before, 1) == raw,
             "entire original reduction binding byte inverse")
        old, new = definitions(raw), definitions(adapted)
        need(set(old) == set(new) and {name for name in old if old[name] != new[name]} == {"bind"}
             and new["bind"].replace(after.decode(), before.decode(), 1) == old["bind"],
             "only the admitted dependency selection changes; all original checks remain literal")
        proof = dict(original=entry["original_binding"], original_sha256=sha(raw), adapted_sha256=sha(adapted),
            complete_original_inverse=True, changed_binding_definitions=["bind"],
            changed_assignments=["functions"], original_dependency_lock=identity(dependencies_raw),
            unchanged_complete_definitions={name:sha(body.encode()) for name, body in old.items() if name != "bind"},
            all_original_kernel_dependency_dispatch_build_predicates_preserved=True,
            admitted_dependency_names=[DEPENDENCY], original_files_modified=False)
        value = types.ModuleType("extensions_composed_" + self.suite + "_original_binding")
        value.__file__ = str(path)
        value.__dict__["_composed_dependencies"] = selected
        exec(compile(adapted, str(path) + ":composed2506", "exec", dont_inherit=True, optimize=0), value.__dict__)
        need(path.read_bytes() == raw and (folder / "source-lock.json").read_bytes() == dependencies_raw,
             "complete original binding and dependency lock unchanged")
        return value, proof, projection

    def bind(self, report_path, binary, source_sha256=SOURCE, parent_source=None, parent_sha256=None):
        common, runtime, parent, copy_path, logical_path = self.common(report_path, binary, source_sha256)
        if self.suite in ("arg", "logical"):
            need(parent_source is None and parent_sha256 is None, "original reduction binding signature")
            previous, proof, projection = self.reduction_binding(runtime, parent)
            result = previous.bind(report_path, binary, source_sha256)
            need(result["source_sha256"] == common["source_sha256"]
                 and result["native_sha256"] == common["native_sha256"]
                 and result["functions"] == 2506 and result["objects"] == 45
                 and set(projection) == {DEPENDENCY}, "same complete native products and one explicit retained dependency")
            result.update(original_binding_derivation=proof, retained_dependency_projection=projection,
                          original_dependency_lock_unchanged=True)
        else:
            need(self.suite == "copy" and parent_sha256 == PRE_COPY2444 and parent_source is not None,
                 "copy gate retains its explicit exact pre-copy2444 parent")
            previous = load(ROOT / "tests/rankn_to_copy_successor_v1/binding.py",
                            "extensions_composed_original_copy_successor")
            logical = logical_path.read_bytes()
            original = previous.admit_source(logical, previous.LOGICAL2462, parent_source, parent_sha256)
            need(original["functions"] == 2462 and original["complete_parent_inverse"]
                 and original["complete_command_alias_inverse"]
                 and original["original_copy"]["source_sha256"] == sha(copy_path.read_bytes()) == previous.COPY2455,
                 "complete unchanged2444-to2455 copy reconstruction and2455-to2462 inverse")
            result = dict(common)
            inputs = dict(common["clone_composed_admission"]["inputs"])
            inputs.update(original["inputs"])
            admission = dict(schema="heptatorch.rankn-extensions-composed.copy-source.v1",
                source_sha256=SOURCE, source_bytes=len(runtime), functions=2506,
                parent_source_sha256=PRE_COPY2444, complete_parent_inverse=True,
                complete_command_alias_inverse=True, original2462_copy_admission=original,
                complete2484_layout_and2506_clone_admission=common["clone_composed_admission"],
                original_copy_numerical_functions_unchanged=True, inputs=inputs,
                runtime_qualified=False, qualification_transferred=False)
            result.update(parent_source_sha256=parent_sha256, source_admission=admission,
                          complete_original_copy_inverse=True)
        producers = {}
        for path in self.source_paths():
            raw = path.read_bytes()
            producers[str(path.relative_to(ROOT))] = identity(raw)
            if self.suite == "copy":
                result["source_admission"]["inputs"][str(path)] = identity(raw)
        self.verify_inputs()
        result.update(composed2506_source_binding=common, runner_derivation=self.derivation,
                      complete_composed_producer_files=producers,
                      original_runner_functions_unchanged=True, qualification_transferred=False)
        return result
