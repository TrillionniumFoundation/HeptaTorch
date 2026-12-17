"""Admit every complete original binary producer and the original/repaired four-cold receiver."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "50aae5aedab4baf6ee7de1e71c88fbf9294e255328b633554ad59099f254dd40"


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
            return dict(type="code", value=code_record(value))
        if value is None:
            return dict(type="None")
        if value is Ellipsis:
            return dict(type="Ellipsis")
        if type(value) is bool:
            return dict(type="bool", value=value)
        if type(value) is int:
            return dict(type="int", decimal=str(value))
        if type(value) is float:
            return dict(type="float", IEEE754_binary64=struct.pack(">d", value).hex())
        if type(value) is complex:
            return dict(type="complex", real=struct.pack(">d", value.real).hex(),
                        imaginary=struct.pack(">d", value.imag).hex())
        if type(value) is str:
            return dict(type="str", value=value)
        if type(value) is bytes:
            return dict(type="bytes", value=value.hex())
        if type(value) is tuple:
            return dict(type="tuple", values=[constant(item) for item in value])
        if type(value) is frozenset:
            values = [constant(item) for item in value]
            return dict(type="frozenset", values=sorted(values, key=lambda item:
                json.dumps(item, sort_keys=True, separators=(",", ":"), allow_nan=False)))
        raise AssertionError(("unknown immutable source constant", type(value).__name__))
    fields = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
        "co_stacksize", "co_flags", "co_name", "co_qualname", "co_firstlineno", "co_filename",
        "co_names", "co_varnames", "co_freevars", "co_cellvars")
    result = {name: getattr(code, name) for name in fields}
    for name in ("co_code", "co_lnotab", "co_linetable", "co_exceptiontable"):
        result[name] = getattr(code, name).hex()
    result["co_consts"] = [constant(item) for item in code.co_consts]
    need(len(result) == 19, "every declared immutable CodeType field is represented")
    return result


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


def definitions(raw):
    lines = raw.splitlines(keepends=True)
    found = {}
    def visit(node, scope):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            name = ".".join((*scope, node.name))
            need(name not in found, "one complete lexical source definition: " + name)
            found[name] = b"".join(lines[node.lineno - 1:node.end_lineno])
            for child in node.body:
                visit(child, (*scope, node.name))
        else:
            for child in ast.iter_child_nodes(node):
                visit(child, scope)
    visit(ast.parse(raw), ())
    return found



def complete_inverse(before, current, item):
    proof = verify_derivation(before, current, item)
    journal, rebuilt = [], before
    for change in item["edits"]:
        left, right = change["before"].encode(), change["after"].encode()
        need(rebuilt.count(left) == change["count"], "whole forward source occurrence count")
        cursor = 0
        for _ in range(change["count"]):
            at = rebuilt.index(left, cursor)
            journal.append([at, change["before"], change["after"]])
            rebuilt = rebuilt[:at] + right + rebuilt[at + len(left):]
            cursor = at + len(right)
    need(rebuilt == current and journal == item["positions"],
         "complete sequential after-replacement source position journal")
    restored = current
    for change in reversed(item["edits"]):
        left, right = change["before"].encode(), change["after"].encode()
        need(restored.count(right) == change["count"], "whole global source inverse occurrence count")
        restored = restored.replace(right, left)
    need(restored == before, "every original source byte restored globally")
    protected = {}
    if item["path"].endswith(".py"):
        a, b = definitions(before), definitions(current)
        declared = dict(item.get("protected_definitions", {}),
                        **item.get("nested_protected_definitions", {}))
        for name in item.get("preserved_complete_functions", []) + item.get("preserved_complete_classes", []):
            declared[name] = identity(a[name])
        for name, fact in declared.items():
            need(name in a and name in b and a[name] == b[name] and identity(a[name]) == fact,
                 "whole original function/class and its complete lexical body: " + name)
            protected[name] = fact
    proof.update(complete_recorded_positions=journal, complete_global_inverse=True,
                 complete_unchanged_definitions=protected)
    return proof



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
    frozen_path = ROOT / "tests/canonical_leaf2483_binary_v1/sources.py"
    frozen_raw = read(frozen_path, dict(bytes=11577,
        sha256="2a58d879b81675e39c04abf0c8756d42433e22bd6da631894a3f29dfb5f320ed"))
    frozen_module = load(frozen_path, "legacy_session_complete_frozen2483_binary_sources")
    frozen = frozen_module.check(inputs)
    need(frozen_path.read_bytes() == frozen_raw
         and frozen["complete_frozen2440_source_proof"] == original
         and frozen["complete_python_sources"] == 21
         and frozen["complete_receiving_inverse_count"] == 22
         and frozen["complete_original_inverse_count"] == 15
         and frozen["receiving_binding"]["functions"] == 2483
         and frozen["original_fixtures_or_expected_values_changed"] is False
         and frozen["old2440_numerical_qualification_transferred"] is False
         and frozen["native_executed"] is False and frozen["actual_Torch_executed"] is False,
         "the whole immutable successful2483 binary source guard and every older original guard execute")
    for path, fact in frozen["complete_inputs"].items():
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
    need(receiver["schema"] == "heptatorch.legacy-session2487.binary-receiving-source-inverses.v1"
         and set(receiver["files"]) == required | {"source-edits.json"}
         and receiver["all_original_numerical_resource_and_Owner_predicates_preserved"]
         and not receiver["original_fixtures_or_expected_values_changed"]
         and not receiver["old_qualification_transferred"],
         "all complete actual receiving producers and the entire source ledger have exact whole-source inverses")
    receiving = {}
    for name, item in receiver["files"].items():
        old, current = read(ROOT / item["path"], item["original"]), read(HERE / name, item["derived"])
        receiving[name] = complete_inverse(old, current, item)
        inverse = current
        for edit in reversed(item["edits"]):
            a, b = edit["before"].encode(), edit["after"].encode()
            need(inverse.count(b) == edit["count"], "every full receiving global inverse multiplicity")
            inverse = inverse.replace(b, a)
        need(inverse == old, "every complete original receiving source globally restored")
    need(len(receiving) == 22, "all twenty-one whole Python producers and their entire source ledger")
    binding = ledger["receiving_binding"]
    need(binding["functions"] == 2487 and binding["profile"] == "legacy-autograd-session2487-v1"
         and binding["path"] == HERE.relative_to(ROOT).as_posix() + "/binding.py",
         "only the actual canonical-leaf2483 full source and fresh two-cold receiver")
    read(ROOT / binding["path"], {key: binding[key] for key in ("bytes", "sha256")})
    need(ledger["schema"] == "heptatorch.legacy-session2487.binary-complete-numerical-source-inverses.v1"
         and ledger["frozen2483_receiving_binding"] == frozen["receiving_binding"]
         and ledger["frozen2483_receiving_scope"] == frozen["receiving_scope"]
         and ledger["complete_original2483_source_guard_required"]
         and ledger["complete_original_binary_binding_required"]
         and ledger["current_binding_is_whole_published_four_cold_reader"]
         and ledger["original_full5118_pairs15354_calls166_native_children_preserved"]
         and ledger["original_56MiB_allocation_failure_and_same_process_recovery_retained"]
         and not ledger["new_native_identity_predicted"]
         and not ledger["original_failure_reclassified"]
         and not ledger["old2483_numerical_qualification_transferred"],
         "every complete original binary matrix and the explicit fresh four-cold receiver boundary")
    for path, fact in ledger["complete_four_cold_source_inputs"].items():
        read(ROOT / path, fact)
    shared_binding = ROOT / "tests/legacy_autograd_session_backward422_v1/native_binding.py"
    need(read(HERE / "binding.py") == read(shared_binding),
         "the complete actual local binder is a byte-identical copy of the published four-cold reader")
    infrastructure = {}
    for path, item in ledger["native_infrastructure_inverses"].items():
        need(path == item["current_path"], "exact whole original/native infrastructure path")
        before = read(ROOT / item["path"], item["original"])
        current = read(ROOT / path, item["derived"])
        need(before == item["original_source"].encode(), "entire original infrastructure source retained")
        infrastructure[path] = complete_inverse(before, current, item)
    need(len(infrastructure) == 2, "both complete cold-builder and four-cold reader source inverses")
    composer = load(ROOT / "tools/current_runtime/legacy_autograd_session_v1/compose.py",
                    "legacy_session_complete_binary_native_source")
    original_source = read(ROOT / "reports/legacy_autograd_session_v1/original2483.hepta")
    candidate_source, legacy = composer.compose(original_source)
    need(candidate_source == read(ROOT / "reports/legacy_autograd_session_v1/candidate2487.hepta")
         and legacy["status"] == "PASS_COMPLETE_LEGACY_SESSION_SOURCE_ONLY"
         and legacy["functions"] == 2487 and legacy["unchanged_function_count"] == 2480
         and legacy["full_forward"] and legacy["full_position_inverse"] and legacy["full_global_inverse"]
         and legacy["new_version_and_explicit_mixed_routes_excluded"]
         and not legacy["numeric_and_current_dispatch_bodies_changed"]
         and not legacy["allocator_and_Owner_transaction_bodies_changed"]
         and not legacy["old_tests_or_expected_errors_changed"]
         and not legacy["original_failure_reclassified"]
         and not legacy["native_executed"] and not legacy["Torch_executed"],
         "all four exact HIA gateway changes and every unchanged arithmetic/Owner body are source-admitted")
    need(set(receiver["support_files"]) == {"README.md"}, "one complete receiving scope document")
    support = {}
    for name, item in receiver["support_files"].items():
        need(item["current_path"] == (HERE / name).relative_to(ROOT).as_posix(),
             "exact whole current support path")
        support[name] = complete_inverse(read(ROOT / item["path"], item["original"]),
                                        read(HERE / name, item["derived"]), item)
    read(HERE / "README.md")
    for path, fact in records.items():
        need(identity(Path(path).read_bytes()) == fact, "every entire original and receiving source remains stable")
    result = dict(original)
    result.update(schema="heptatorch.legacy-session2487.binary-complete-source-proof.v1",
        complete_python_sources=21, complete_original_inverse_count=15,
        complete_producer_derivations=derivations, complete_observer_inverse=observed,
        receiving_binding=binding, receiving_scope=ledger["receiving_scope"],
        complete_inputs=records, complete_receiving_source_inverses=receiving,
        complete_receiving_inverse_count=22,
        complete_frozen2440_source_proof=original,
        all_original2440_numeric_resource_private_and_pure_predicates_preserved=True,
        original_fixtures_or_expected_values_changed=False,
        old2440_numerical_qualification_transferred=False,
        complete_frozen2483_source_proof=frozen, complete_legacy_session_source=legacy,
        complete_native_infrastructure_inverses=infrastructure, complete_receiving_support_inverses=support,
        original_cold_images_required=2, repaired_cold_images_required=2,
        all_twelve_original_binary_build_fields_preserved=True,
        complete_original_binary_binding_required=True, old2483_numerical_qualification_transferred=False,
        new_native_identity_predicted=False, original_failure_reclassified=False)
    return result


def source_check(inputs=None):
    return check(inputs)
