"""Admit all complete binary producers, original I64 bodies and explicit Int32 width changes."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "64f8699e1f60f8096545eec5990495fa3abb08aae45af4f0855e78a18fc3a7f3"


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
    need(__debug__, "unoptimized whole-source binary admission")
    records = {}
    def read(path, expected=None):
        path = Path(path)
        need(not path.is_symlink(), "ordinary immutable producer path")
        path = path.resolve(strict=True)
        need(path.is_relative_to(ROOT), "all producers belong to the selected complete repository")
        raw = path.read_bytes()
        fact = identity(raw)
        if expected is not None:
            need(all(fact[key] == value for key,value in expected.items()),
                 "exact complete producer identity: "+str(path.relative_to(ROOT)))
        if path.suffix == ".py":
            ast.parse(raw,filename=str(path))
            compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
        need(records.setdefault(str(path),fact) == fact,"same complete producer bytes on every access")
        if inputs is not None:
            inputs.read(path,fact)
        return raw
    ledger_raw = read(HERE / "source-edits.json",dict(sha256=LEDGER_SHA))
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.int32-binary.complete-numerical-producer-derivations.v1"
         and ledger["original_I64_repository_sources_unchanged"]
         and ledger["original_I64_matrix_and_nonmain_Owner_bodies_preserved"]
         and ledger["original_I64_admission_explicitly_migrated"]
         and ledger["source_wire_words_remain64bit"]
         and ledger["source_singleton_and_empty_maximum_geometry_stride_remains_I64_MAX"]
         and not ledger["old_I64_numerical_qualification_transferred"],
         "explicit complete original and Int32 numerical scope")
    need(ledger["current_constructor_policy"] == {
        "rule": "u64-prefix-overflow-before-trailing-zero",
        "migrated_fixture": "trailing-zero-representable-C-strides",
        "original_expected_operation_status": 0,
        "expected_input_construction_status": 2,
        "fixtures_per_dtype": 7,
        "operator_actions_per_dtype": 18,
        "input_construction_refusals_per_dtype": 1,
        "current_Int32_successful_empty_outputs": 9,
        "current_I64_successful_empty_outputs": 6,
        "native_helpers": {
            "rankn_wire_geometry_count": {
                "path": "tools/current_runtime/rankn_empty_tensor_v1/after/rankn_wire_geometry_count.hepta",
                "bytes": 8865,
                "sha256": "227e4875734acccd002bfeaaa5bb5ce18e051aded79ebfa6e88cb1ea5f9b11e0"
            },
            "rankn_geometry_count": {
                "path": "tools/current_runtime/rankn_empty_tensor_v1/after/rankn_geometry_count.hepta",
                "bytes": 8843,
                "sha256": "9332b01baeb2b0c07f2b3b925342bfd2e48cf22fc254727cac2d2e1282375d7c"
            }
        }
    },
         "exact current input-construction migration and unchanged original fixture population")
    expected = set(ledger["required_python"])
    need(len(expected) == len(ledger["required_python"]) == 20
         and {p.name for p in HERE.glob("*.py")} == expected,"all twenty complete Python producers")
    for name in sorted(expected):
        read(HERE / name)
    derivations = {}
    for name,item in ledger["files"].items():
        need(name in expected,"derived source belongs to the complete census")
        original = read(ROOT / item["path"],item["original"])
        derived = read(HERE / name,item["derived"])
        derivations[name] = verify_derivation(original,derived,item)
    need(len(derivations) == 15,"all fifteen complete source inverses or unchanged whole copies")
    originals = {path:identity(read(ROOT / path,fact))
                 for path,fact in ledger["original_I64_sources"].items()}
    need(len(originals) == 14,"all fourteen original I64 numerical package files remain unchanged")
    observer = ledger["observer"]
    observed = verify_derivation(read(ROOT / observer["original_path"],observer["original"]),
        read(ROOT / observer["path"],observer["derived"]),observer)
    for path,fact in ledger["fixed_dependencies"].items():
        read(ROOT / path,fact)
    prior = load(ROOT / "tests/rankn_int32_unary_v1/sources.py","binary_complete_inherited_observer_admission")
    inherited = prior.check(inputs)
    for path,fact in inherited["complete_inputs"].items():
        read(path,fact)
    binder = ledger["receiving_binding"]
    need(binder["functions"] == 2375 and binder["profile"] == "nestedint32binary_2375",
         "only the entire explicit2375 receiving source and cold pair")
    read(ROOT / binder["path"],{key:binder[key] for key in ("bytes","sha256")})
    for path,fact in tuple(records.items()):
        need(identity(Path(path).read_bytes()) == fact,"every original and derived producer remains byte-identical")
    return dict(schema="heptatorch.int32-binary.complete-source-proof.v1",
        complete_python_sources=20,complete_original_inverse_count=15,
        complete_original_I64_sources=originals,complete_producer_derivations=derivations,
        complete_observer_inverse=observed,inherited_complete_observer_and_wire_source_proof=inherited,
        receiving_binding=binder,complete_inputs=records,
        current_constructor_policy=ledger["current_constructor_policy"],
        original_geometry_fixture_bodies_preserved=True,
        input_constructor_refusal_and_complete_Owner_rollback_required=True,
        original_I64_matrix_and_nonmain_Owner_bodies_preserved=True,
        original_protocol_Owner_resource_and_nonmigrated_geometry_predicates_preserved=True,
        numerical_qualification_transferred=False,native_executed=False,actual_Torch_executed=False)


def source_check(inputs=None):
    return check(inputs)
