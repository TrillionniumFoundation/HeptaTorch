"""Admit every complete unary producer and its literal, reversible Int32 derivation."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "927ceef82f6dbb0b404c228c0867d3e62906db754a5d316890d2ca1ff60be68f"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def transform(original, edits):
    current = original
    for edit in edits:
        a, b, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(a != b and type(count) is int and count > 0 and current.count(a) == count,
             "exact whole-source forward context and multiplicity")
        current = current.replace(a, b)
    inverse = current
    for edit in reversed(edits):
        a, b, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(inverse.count(b) == count, "exact whole-source inverse context and multiplicity")
        inverse = inverse.replace(b, a)
    need(inverse == original, "complete original producer restored byte for byte")
    return current


def verify_derivation(original, derived, item):
    need(identity(original) == item["original"] and identity(derived) == item["derived"],
         "both entire original and physical derived source identities")
    need(transform(original, item["edits"]) == derived, "all and only the declared literal changes")
    return dict(original=item["original"], derived=item["derived"],
                edits=item["edits"], complete_original_source_inverse=True)


def code_record(code):
    def constant(value):
        if isinstance(value, types.CodeType):
            return dict(code=code_record(value))
        if isinstance(value, bytes):
            return dict(bytes=value.hex())
        if isinstance(value, tuple):
            return dict(tuple=[constant(item) for item in value])
        if isinstance(value, frozenset):
            return dict(frozenset=sorted((constant(item) for item in value),
                                        key=lambda item: json.dumps(item, sort_keys=True)))
        if value is None or type(value) in (str, int, bool, float):
            return value
        raise AssertionError(("unsupported immutable code constant", type(value).__name__))
    fields = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
              "co_stacksize", "co_flags", "co_name", "co_qualname", "co_firstlineno",
              "co_names", "co_varnames", "co_freevars", "co_cellvars")
    value = {name: getattr(code, name) for name in fields}
    value.update(co_code=code.co_code.hex(),
                 co_consts=[constant(item) for item in code.co_consts],
                 co_linetable=code.co_linetable.hex(),
                 co_exceptiontable=code.co_exceptiontable.hex())
    return value


def live_code(module, path):
    """Compare every physical top-level function and every declared class method."""
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes()
    tree = ast.parse(raw, filename=str(path))
    root = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    constants = {c.co_name: c for c in root.co_consts if isinstance(c, types.CodeType)}
    facts = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            current = getattr(module, node.name)
            need(isinstance(current, types.FunctionType), "physical original function remains callable")
            expected, actual = code_record(constants[node.name]), code_record(current.__code__)
            need(actual == expected, "entire live function CodeType equals complete physical producer: " + node.name)
            facts[node.name] = identity(json.dumps(actual, sort_keys=True, separators=(",", ":")).encode())
        elif isinstance(node, ast.ClassDef):
            compiled = {c.co_name: c for c in constants[node.name].co_consts
                        if isinstance(c, types.CodeType)}
            current = getattr(module, node.name)
            for item in node.body:
                if not isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                method = getattr(current, item.name)
                if isinstance(method, types.MethodType):
                    method = method.__func__
                need(isinstance(method, types.FunctionType), "physical original class method remains callable")
                expected, actual = code_record(compiled[item.name]), code_record(method.__code__)
                name = node.name + "." + item.name
                need(actual == expected, "entire live method CodeType equals complete physical producer: " + name)
                facts[name] = identity(json.dumps(actual, sort_keys=True, separators=(",", ":")).encode())
    need(facts, "complete live numerical and observer callable census")
    return dict(source=identity(raw), callables=facts, entire_callable_CodeTypes_equal=True)


def check(inputs=None):
    need(__debug__, "unoptimized whole-source admission")
    records = {}
    def read(path, expected=None):
        path = Path(path)
        need(not path.is_symlink(), "ordinary immutable producer path")
        path = path.resolve(strict=True)
        need(path.is_relative_to(ROOT), "all producers belong to the selected complete repository")
        raw = path.read_bytes()
        fact = identity(raw)
        if expected is not None:
            need(all(fact[key] == value for key, value in expected.items()),
                 "exact producer identity: " + str(path.relative_to(ROOT)))
        if path.suffix == ".py":
            ast.parse(raw, filename=str(path))
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        previous = records.setdefault(str(path), fact)
        need(previous == fact, "same complete producer bytes at each access")
        if inputs is not None:
            inputs.read(path, fact)
        return raw
    ledger_raw = read(HERE / "source-edits.json", dict(sha256=LEDGER_SHA))
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.int32-unary.complete-numerical-producer-derivations.v1"
         and ledger["original_I64_active_producers_unchanged"]
         and ledger["source_wire_words_remain64bit"]
         and ledger["source_singleton_and_empty_maximum_geometry_stride_remains_I64_MAX"]
         and not ledger["old_I64_numerical_qualification_transferred"],
         "explicit whole-source numerical extension scope")
    expected = set(ledger["required_python"])
    actual = {p.name for p in HERE.glob("*.py")}
    need(len(expected) == 14 and len(ledger["required_python"]) == 14
         and actual == expected, "exact fourteen complete Python sources, without an omitted entry")
    for name in sorted(expected):
        read(HERE / name)
    derivations = {}
    for name, item in ledger["files"].items():
        need(name in expected, "every physical derived source is in the complete census")
        original = read(ROOT / item["path"], item["original"])
        derived = read(HERE / name, item["derived"])
        derivations[name] = verify_derivation(original, derived, item)
    need(len(derivations) == 9, "all nine complete original source inverses")
    originals = {}
    for path, expected_fact in ledger["original_I64_sources"].items():
        originals[path] = identity(read(ROOT / path, expected_fact))
    need(len(originals) == 8, "entire original I64 producer and entry population")
    observer = ledger["observer"]
    observed = verify_derivation(
        read(ROOT / observer["original_path"], observer["original"]),
        read(ROOT / observer["path"], observer["derived"]), observer)
    for path, expected_fact in ledger["fixed_dependencies"].items():
        read(ROOT / path, expected_fact)
    binder = ledger["receiving_binding"]
    need(binder["functions"] == 2371 and binder["profile"] == "nestedint32unary_2371",
         "only the complete explicit2371 receiving profile")
    read(ROOT / binder["path"], {key:binder[key] for key in ("bytes", "sha256")})
    for path, expected_fact in tuple(records.items()):
        need(identity(Path(path).read_bytes()) == expected_fact,
             "all complete producers stable across source admission")
    return dict(schema="heptatorch.int32-unary.complete-source-proof.v1",
        complete_python_sources=14, complete_original_inverse_count=9,
        complete_original_I64_sources=originals, Int32_derivations=derivations,
        complete_observer_inverse=observed, receiving_binding=binder,
        complete_inputs=records, original_I64_numerical_bodies_unchanged=True,
        original_protocol_Owner_resource_reader_controls_preserved=True,
        numerical_qualification_transferred=False, native_executed=False,
        actual_Torch_executed=False)


def source_check(inputs=None):
    return check(inputs)
