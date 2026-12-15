"""Complete original view predicates with the actual entry326 collector role.

Only the strict custody reader's parent role and its explicit producer-helper
locator are derived. Every numerical view/family predicate keeps its original
code object and physical source identity. The reference process still executes
the untouched original reference.py and pinned_reference_custody.py.
"""
import ast
import hashlib
import importlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "tests/pinned_reference_custody.py": "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e",
    "tests/f64_view/evidence.py": "01dfce8c8b580241fb84ab2df62fa0d69343990ac4e93bde4dd29d5dd3104415",
    "tests/f64_view/family_evidence.py": "64e90c11c6453a17b82e23eeb5625ac9d4f38d3dbc0b01bd3d0da80bca2e50c1"
}


def need(value, message):
    if not value:
        raise ValueError("original326 view reference role: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def functions(raw):
    lines = raw.splitlines(keepends=True)
    result = {}
    for node in ast.parse(raw).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            need(node.name not in result, "unique complete original helper definition")
            first = min([node.lineno] + [item.lineno for item in node.decorator_list])
            result[node.name] = b"".join(lines[first - 1:node.end_lineno])
    return result


def derive(raw):
    edits = [
        ("actual complete collector source",
         "parent_script==bind(repo/PurePosixPath(script_relative).with_name('run.py'))",
         "parent_script==bind(_entry326_collector_path)"),
        ("actual complete collector path",
         "parent['script']['path']==paths['repository']+'/'+str(PurePosixPath(script_relative).with_name('run.py'))",
         "parent['script']['path']==str(_entry326_collector_path)"),
        ("explicit original producer helper bytes",
         "helper=bind(Path(__file__))",
         "helper=bind(_entry326_original_custody_path)"),
        ("explicit original producer helper mode",
         "mode=stat.S_IMODE(Path(__file__).stat().st_mode)),",
         "mode=stat.S_IMODE(_entry326_original_custody_path.stat().st_mode)),"),
    ]
    current = raw
    for label, before, after in edits:
        before, after = before.encode(), after.encode()
        need(current.count(before) == 1 and after not in current, "one exact source edit: " + label)
        current = current.replace(before, after, 1)
    inverse = current
    for label, before, after in reversed(edits):
        before, after = before.encode(), after.encode()
        need(inverse.count(after) == 1, "one exact inverse edit: " + label)
        inverse = inverse.replace(after, before, 1)
    need(inverse == raw, "every original custody source byte recovered")
    original_functions, current_functions = functions(raw), functions(current)
    need(original_functions.keys() == current_functions.keys()
         and [name for name in original_functions if original_functions[name] != current_functions[name]] == ["read"],
         "only the explicit custody reader role/producer locator changes")
    compile(current, "entry326_view_custody.py", "exec", dont_inherit=True, optimize=0)
    proof = dict(original_sha256=sha(raw), derived_sha256=sha(current),
        original_bytes=len(raw), derived_bytes=len(current),
        whole_file_inverse_exact=True, changed_functions=["read"],
        edits=[dict(label=label, before=before, after=after) for label, before, after in edits],
        unchanged_function_sha256={name: sha(body) for name, body in original_functions.items() if name != "read"},
        parent_role="tests/original35_entry326_v1/collect.py",
        original_producer_helper="tests/pinned_reference_custody.py",
        original_reference_script="tests/f64_view/reference.py",
        numerical_predicates_modified=False, actual_process_identity_spoofed=False)
    return current, proof


def retained(path, raw, inputs, create):
    path = Path(path)
    if create:
        need(not path.exists(), "fresh explicit role evidence")
        with path.open("xb") as stream:
            stream.write(raw)
    need(inputs.bind(path, sha(raw)) == raw, "complete unchanged retained role evidence")
    return path


def custody_reader(execution, inputs, create=False):
    execution = Path(execution).resolve(strict=True)
    original_path = ROOT / "tests/pinned_reference_custody.py"
    original = inputs.bind(original_path, PINS["tests/pinned_reference_custody.py"])
    current, proof = derive(original)
    collector = HERE / "collect.py"
    collector_raw = inputs.bind(collector)
    inputs.bind(Path(__file__).resolve())
    proof["actual_collector"] = dict(path=str(collector), bytes=len(collector_raw), sha256=sha(collector_raw))
    path = retained(execution / "entry326-view-custody.py", current, inputs, create)
    retained(execution / "entry326-view-custody-derivation.json", encoded(proof), inputs, create)
    reader = types.ModuleType("entry326_actual_view_custody")
    reader.__dict__.update(__file__=str(path), _entry326_collector_path=collector,
                           _entry326_original_custody_path=original_path)
    exec(compile(current, str(path), "exec", dont_inherit=True, optimize=0), reader.__dict__)
    need(reader.read.__code__.co_filename == str(path), "actual derived reader physical source")
    return reader, proof


def clone_namespace(original, dependencies, inputs):
    path = Path(original.__file__).resolve(strict=True)
    relative = path.relative_to(ROOT).as_posix()
    raw = inputs.bind(path, PINS[relative])
    copied = types.ModuleType("entry326_bound_" + original.__name__.replace(".", "_"))
    copied.__dict__.update(original.__dict__)
    copied.__dict__.update(dependencies)
    rows = {}
    for name, value in original.__dict__.items():
        if isinstance(value, types.FunctionType) and value.__globals__ is original.__dict__:
            function = types.FunctionType(value.__code__, copied.__dict__, value.__name__,
                                          value.__defaults__, value.__closure__)
            function.__kwdefaults__ = value.__kwdefaults__
            function.__annotations__ = value.__annotations__
            function.__dict__.update(value.__dict__)
            function.__qualname__ = value.__qualname__
            copied.__dict__[name] = function
            need(function.__code__ is value.__code__, "identical complete original predicate code object")
            rows[name] = dict(original_code_object_retained=True, physical_filename=value.__code__.co_filename)
    return copied, dict(path=str(path), bytes=len(raw), sha256=sha(raw), functions=rows,
                        explicit_dependency_names=sorted(dependencies))


def readers(execution, inputs, create=False):
    need(__debug__ and "torch" not in sys.modules, "pure unoptimized original reference readback")
    reader, role = custody_reader(execution, inputs, create)
    original_evidence = importlib.import_module("f64_view.evidence")
    original_families = importlib.import_module("f64_view.family_evidence")
    evidence, evidence_proof = clone_namespace(original_evidence, {"custody": reader}, inputs)
    families, family_proof = clone_namespace(original_families, {"evidence": evidence}, inputs)
    proof = dict(custody=role, original_view_predicates=evidence_proof,
                 original_family_predicates=family_proof,
                 all_original_numerical_code_objects_unchanged=True,
                 actual_collector_parent_role_explicit=True)
    return evidence, families, proof


def read_view(directory, execution, inputs, create=False):
    evidence, family_reader, proof = readers(execution, inputs, create)
    families = family_reader.read_families(directory, execution, inputs)
    original = families["original_reference"]
    need(original["strict_reference_qualified"] is families["strict_reference_qualified"] is True,
         "complete original188 and complete family raw-wheel custody")
    inputs.recheck()
    return original, families, proof
