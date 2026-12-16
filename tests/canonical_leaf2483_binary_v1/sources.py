"""Admit every complete original binary producer and its canonical-leaf2483 source/cold receiver."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "052f931bfb584b0f995241ac36cc1ce4f4587d8c0faf47c23eb3bcd899babb3e"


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
    current, positions = original, []
    for edit in edits:
        a, b, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(a != b and type(count) is int and count > 0 and current.count(a) == count,
             "every complete-source context has its exact positive multiplicity")
        cursor = 0
        for _ in range(count):
            at = current.index(a,cursor)
            positions.append((at,a,b))
            current = current[:at]+b+current[at+len(a):]
            cursor = at+len(b)
    inverse = current
    for at,a,b in reversed(positions):
        need(inverse[at:at+len(b)] == b,"every literal whole-source inverse offset")
        inverse = inverse[:at]+a+inverse[at+len(b):]
    need(inverse == original,"the entire original producer is restored byte for byte")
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
    need(__debug__, "unoptimized whole-source canonical-leaf2483 binary admission")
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
                 "exact complete producer identity: " + str(path.relative_to(ROOT)))
        if path.suffix == ".py":
            ast.parse(raw, filename=str(path))
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        need(records.setdefault(str(path), fact) == fact, "same complete producer bytes on every access")
        if inputs is not None:
            inputs.read(path, fact)
        return raw
    parent_path = ROOT / "tests/typed_triangle_int32_binary_v1/sources.py"
    parent_raw = read(parent_path, dict(bytes=27780,
        sha256="88f02ebb1bdb1c54475c28a838d11f4c348bac78bbf59583c96363b9216fec0b"))
    parent = load(parent_path, "canonical2483_complete_original2440_binary_sources")
    original = parent.check(inputs)
    need(parent_path.read_bytes() == parent_raw
         and original["complete_python_sources"] == 20
         and original["complete_receiving_inverse_count"] == 21
         and original["numerical_qualification_transferred"] is False
         and original["native_executed"] is False and original["actual_Torch_executed"] is False,
         "the complete immutable original2440 source reader executes all its historical and original predicates")
    for path, fact in original["complete_inputs"].items():
        read(path, fact)
    ledger_raw = read(HERE / "source-edits.json", dict(sha256=LEDGER_SHA))
    ledger = json.loads(ledger_raw)
    required = set(ledger["required_python"])
    need(len(required) == len(ledger["required_python"]) == 21
         and required == {p.name for p in HERE.glob("*.py")},
         "all twenty original complete numerical producers plus one complete current build admission")
    for name in sorted(required):
        read(HERE / name)
    need(ledger["current_constructor_policy"] == original["current_constructor_policy"]
         and ledger["empty_layout_contract_migration"] == original["empty_layout_contract_migration"]
         and ledger["frozen2440_receiving_scope"] == original["receiving_scope"],
         "all original input recipes, expected geometry boundaries and historical source contracts are unchanged")
    derivations = {}
    for name, item in ledger["files"].items():
        need(name in required, "every complete mathematical producer belongs to the census")
        derivations[name] = verify_derivation(read(ROOT / item["path"], item["original"]),
                                              read(HERE / name, item["derived"]), item)
    need(len(derivations) == 15,
         "all fifteen original complete mathematical producer bodies preserve their full inverse")
    observer = ledger["observer"]
    observed = verify_derivation(read(ROOT / observer["original_path"], observer["original"]),
                                 read(ROOT / observer["path"], observer["derived"]), observer)
    receiver_raw = read(HERE / "receiver-edits.json")
    receiver = json.loads(receiver_raw)
    need(receiver["schema"] == "heptatorch.canonical-leaf2483.binary-receiving-source-inverses.v1"
         and set(receiver["files"]) == required | {"source-edits.json"}
         and receiver["all_original_numerical_resource_and_Owner_predicates_preserved"]
         and not receiver["original_fixtures_or_expected_values_changed"]
         and not receiver["old_qualification_transferred"],
         "all complete actual receiving producers and the entire source ledger have exact whole-source inverses")
    receiving = {}
    for name, item in receiver["files"].items():
        old, current = read(ROOT / item["path"], item["original"]), read(HERE / name, item["derived"])
        receiving[name] = verify_derivation(old, current, item)
        inverse = current
        for edit in reversed(item["edits"]):
            a, b = edit["before"].encode(), edit["after"].encode()
            need(inverse.count(b) == edit["count"], "every full receiving global inverse multiplicity")
            inverse = inverse.replace(b, a)
        need(inverse == old, "every complete original receiving source globally restored")
    need(len(receiving) == 22, "all twenty-one whole Python producers and their entire source ledger")
    binding = ledger["receiving_binding"]
    need(binding["functions"] == 2483 and binding["profile"] == "public-leaf-canonical-handle2483-v1"
         and binding["path"] == HERE.relative_to(ROOT).as_posix() + "/binding.py",
         "only the actual canonical-leaf2483 full source and fresh two-cold receiver")
    read(ROOT / binding["path"], {key: binding[key] for key in ("bytes", "sha256")})
    read(HERE / "README.md")
    for path, fact in records.items():
        need(identity(Path(path).read_bytes()) == fact, "every entire original and receiving source remains stable")
    result = dict(original)
    result.update(schema="heptatorch.canonical-leaf2483.binary-complete-source-proof.v1",
        complete_python_sources=21, complete_original_inverse_count=15,
        complete_producer_derivations=derivations, complete_observer_inverse=observed,
        receiving_binding=binding, receiving_scope=ledger["receiving_scope"],
        complete_inputs=records, complete_receiving_source_inverses=receiving,
        complete_receiving_inverse_count=22,
        complete_frozen2440_source_proof=original,
        all_original2440_numeric_resource_private_and_pure_predicates_preserved=True,
        original_fixtures_or_expected_values_changed=False,
        old2440_numerical_qualification_transferred=False)
    return result


def source_check(inputs=None):
    return check(inputs)
