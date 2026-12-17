"""Derive complete family sources and bind every actual callable to all19 CodeType fields."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "845b6fc30c22ced3f13a85ba7b2acb9c868f01c8c5de06102bfd45b136bfddd4"
PARENT_DERIVE = "tests/legacy_autograd_session_reduction_family_v1/sources.py"
PARENT_DERIVE_SHA = "f5b03c2f53bb6d5dcf8dd1207e07581b0403fcd69e61df38aafaab10418ef88e"
PARENT_SOURCE = "tests/scoped_complete2487_reduction_v1/sources.py"
PARENT_SOURCE_SHA = "4bfe16d29b3f787ae329ce2255413b21e221eb6795aff95b0fd60ad11d557b87"


def need(ok, reason):
    if not ok:
        raise AssertionError("complete reduction-family source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, pin=None):
    raw = path.read_bytes()
    need(pin is None or identity(raw)["sha256"] == pin, "entire physical source admission")
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    need(path.read_bytes() == raw, "whole physical source unchanged during import")
    return module


def definitions(raw):
    lines, result = raw.splitlines(keepends=True), {}
    def visit(node, prefix):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            name = ".".join((*prefix, node.name))
            need(name not in result, "unique complete function")
            result[name] = b"".join(lines[node.lineno - 1:node.end_lineno])
            prefix = (*prefix, node.name)
        elif isinstance(node, ast.ClassDef):
            prefix = (*prefix, node.name)
        for child in ast.iter_child_nodes(node):
            visit(child, prefix)
    visit(ast.parse(raw), ())
    return result

def global_inverse(original, current, edits):
    restored = current
    for edit in reversed(edits):
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(before and after and type(count) is int and count > 0 and restored.count(after) == count,
             "whole global inverse has every complete replacement at its declared multiplicity")
        restored = restored.replace(after, before)
    need(restored == original, "whole global literal inverse restores every original byte")
    return True


def apply(original, item):
    need(identity(original) == item["original"], "the entire original producer identity")
    current, positions = original, []
    for edit in item["edits"]:
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(before != after and type(count) is int and count > 0 and current.count(before) == count,
             "each explicit complete source context and positive multiplicity")
        cursor = 0
        for _ in range(count):
            offset = current.index(before, cursor)
            positions.append((offset, before, after))
            current = current[:offset] + after + current[offset + len(before):]
            cursor = offset + len(after)
    restored = current
    for offset, before, after in reversed(positions):
        need(restored[offset:offset + len(after)] == after, "whole positional inverse context")
        restored = restored[:offset] + before + restored[offset + len(after):]
    need(restored == original and identity(current) == item["derived"],
         "the complete original source is restored and exact target reached")
    global_inverse(original, current, item["edits"])
    before_definitions, after_definitions = definitions(original), definitions(current)
    retained = {}
    for name in item["preserved_complete_functions"]:
        need(name in before_definitions and before_definitions[name] == after_definitions[name],
             "entire original callable source preserved: " + name)
        retained[name] = identity(before_definitions[name])
    compile(current, "<complete-reduction-family-derived-source>", "exec", dont_inherit=True, optimize=0)
    return current, retained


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


def live_code(module, raw, filename):
    tree = ast.parse(raw, filename=str(filename))
    root = compile(raw, str(filename), "exec", dont_inherit=True, optimize=0)
    constants = {item.co_name: item for item in root.co_consts if isinstance(item, types.CodeType)}
    facts = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            actual = getattr(module, node.name)
            need(isinstance(actual, types.FunctionType), "actual declared function exists")
            expected = code_record(constants[node.name])
            need(code_record(actual.__code__) == expected,
                 "all19 live function fields and typed constants equal the complete producer: " + node.name)
            facts[node.name] = identity(json.dumps(expected, sort_keys=True,
                separators=(",", ":"), allow_nan=False).encode())
        elif isinstance(node, ast.ClassDef):
            current = getattr(module, node.name)
            compiled = {item.co_name: item for item in constants[node.name].co_consts
                        if isinstance(item, types.CodeType)}
            for method in node.body:
                if not isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                actual = getattr(current, method.name)
                if isinstance(actual, types.MethodType):
                    actual = actual.__func__
                need(isinstance(actual, types.FunctionType), "actual declared method exists")
                expected = code_record(compiled[method.name])
                need(code_record(actual.__code__) == expected,
                     "all19 live method fields and typed constants equal the complete source")
                facts[node.name + "." + method.name] = identity(json.dumps(expected, sort_keys=True,
                    separators=(",", ":"), allow_nan=False).encode())
    need(facts, "nonempty complete live callable census")
    return dict(source=identity(raw), filename=str(filename), callables=facts,
        all19_CodeType_fields_equal=True, all_typed_constant_bits_preserved=True,
        complete_nested_CodeTypes_recursively_compared=True, no_numeric_execution=True)


def population_execute(raw):
    functions = [node for node in ast.parse(raw).body
                 if isinstance(node, ast.FunctionDef) and node.name == "execute"]
    need(len(functions) == 1, "one complete original reduction population entry")
    return functions[0]


def loop_body(raw, current):
    function = population_execute(raw)
    found = [node for node in function.body if isinstance(node, ast.For)
             and isinstance(node.target, ast.Tuple) and len(node.target.elts) == 11
             and isinstance(node.target.elts[0], ast.Name) and node.target.elts[0].id == "family"]
    need(len(found) == 1 and not found[0].orelse, "one whole original I64 reduction population loop")
    node = found[0]
    expected = "(row for row in specs if row[0] == selected_family)" if current else "specs"
    need(ast.dump(node.iter) == ast.dump(ast.parse(expected, mode="eval").body),
         "only the original complete I64 family selection changes")
    lines = raw.splitlines(keepends=True)
    need(lines[node.end_lineno] == b"\n", "complete original I64 body retains its separator byte")
    return b"".join(lines[node.body[0].lineno - 1:node.end_lineno + 1])


def int32_body(raw, current):
    function = population_execute(raw)
    lines = raw.splitlines(keepends=True)
    if current:
        expected = ast.dump(ast.parse('selected_family == "int32"', mode="eval").body)
        guards = [node for node in function.body if isinstance(node, ast.If)
                  and ast.dump(node.test) == expected]
        need(len(guards) == 1 and not guards[0].orelse,
             "one explicit guard owns the complete original Int32 block")
        node = guards[0]
        body = lines[node.body[0].lineno - 1:node.end_lineno]
        need(all(not line.strip() or line.startswith(b"    ") for line in body),
             "only four leading guard spaces are removed from each complete original line")
        return b"".join(line[4:] if line.strip() else line for line in body)
    starts = [node for node in function.body if isinstance(node, ast.Assign)
              and len(node.targets) == 1 and isinstance(node.targets[0], ast.Tuple)
              and [part.id if isinstance(part, ast.Name) else None for part in node.targets[0].elts]
                  == ["ref", "target", "readback"]]
    ends = [node for node in function.body if isinstance(node, ast.Assign)
            and len(node.targets) == 1 and isinstance(node.targets[0], ast.Subscript)
            and isinstance(node.targets[0].value, ast.Name) and node.targets[0].value.id == "populations"
            and isinstance(node.targets[0].slice, ast.Constant) and node.targets[0].slice.value == "int32"]
    need(len(starts) == len(ends) == 1 and starts[0].lineno <= ends[0].end_lineno,
         "the entire original Int32 block has exact first and last statements")
    return b"".join(lines[starts[0].lineno - 1:ends[0].end_lineno])

def derive():
    ledger_path = HERE / "source-edits.json"
    raw = ledger_path.read_bytes()
    need(identity(raw)["sha256"] == LEDGER_SHA, "whole fixed family source ledger")
    ledger = json.loads(raw)
    expected_counts = {
        "all": dict(cases=1263,calls=5052,processes=41,allocation_failures=0,recovery_outputs=0,semantic_controls=0),
        "dim": dict(cases=1334,calls=108368,processes=44,allocation_failures=16,recovery_outputs=64,semantic_controls=0),
        "multi": dict(cases=489,calls=47694,processes=491,allocation_failures=2,recovery_outputs=1,semantic_controls=0),
        "int32": dict(cases=3086,calls=325275,processes=100,allocation_failures=56,recovery_outputs=256,semantic_controls=24),
    }
    need(ledger["schema"] == "heptatorch.reduction-scoped-complete2487.family-complete-source-inverses.v1"
         and set(ledger["files"]) == {"population", "driver", "verify"}
         and ledger["whole_original_numerical_Owner_resource_and_supervisor_predicates_preserved"]
         and ledger["explicit_single_family_jobs"]
         and ledger["original_family_stage_counts"] == {"all":3,"dim":5,"multi":5,"int32":5}
         and ledger["original_complete_stage_count"] == 18
         and ledger["original_per_family_counts"] == expected_counts
         and ledger["original_default_host_budget_seconds"] == 5400
         and ledger["original_int32_native_host_budget_seconds"] == 14400
         and ledger["all_original_native_request_timeouts_and_resource_limits_unchanged"]
         and not ledger["old_numerical_qualification_transferred"],
         "four disjoint complete original families retain every numerical, resource and host-budget predicate")
    constructor_path = ROOT / PARENT_DERIVE
    constructor_raw = constructor_path.read_bytes()
    constructor = load(constructor_path, "canonical2483_complete_frozen2440_family_source", PARENT_DERIVE_SHA)
    frozen_originals, frozen_sources, frozen_proof = constructor.derive()
    parent_code = live_code(constructor, constructor_raw, constructor_path)
    need(frozen_proof["schema"] == "heptatorch.reduction-legacy-session2487.family-entire-source-inverses.v1"
         and frozen_proof["complete_forward_positional_and_global_inverses"]
         and frozen_proof["complete_original_stage_count"] == 18
         and frozen_proof["original_per_family_counts"] == expected_counts
         and frozen_proof["complete_original_I64_numerical_loop"] == ledger["complete_frozen_legacy2487_I64_population_loop"]
         and frozen_proof["complete_original_Int32_numerical_block"] == ledger["complete_frozen_legacy2487_Int32_population_block"]
         and frozen_proof["entire_original_I64_numerical_loop_byte_identical"]
         and frozen_proof["entire_original_Int32_block_only_four_space_guard"]
         and not frozen_proof["old_qualification_transferred"],
         "the complete immutable original family constructor executes every historical whole-source and numerical-loop predicate")
    originals = {"driver": frozen_sources["driver"]}
    complete_inputs = dict(frozen_proof["complete_inputs"])
    complete_inputs.update({str(ledger_path): identity(raw), str(constructor_path): identity(constructor_raw)})
    parent_ledger = constructor_path.with_name("source-edits.json")
    need(identity(constructor_raw) == {key: ledger["complete_frozen_family_source"][key] for key in ("bytes", "sha256")}
         and identity(parent_ledger.read_bytes()) ==
             {key: ledger["complete_frozen_family_ledger"][key] for key in ("bytes", "sha256")},
         "both complete immutable family source and ledger identities remain fixed")
    complete_inputs[str(parent_ledger)] = identity(parent_ledger.read_bytes())
    numerical_path = ROOT / PARENT_SOURCE
    numerical_source = load(numerical_path, "canonical2483_current_complete_reduction_source", PARENT_SOURCE_SHA)
    numerical_proof = numerical_source.check()
    need(numerical_proof["complete_python_sources"] == 22
         and numerical_proof["complete_original_inverse_count"] == 11
         and numerical_proof["complete_receiving_inverse_count"] == 24
         and numerical_proof["receiving_binding"]["functions"] == 2487
         and numerical_proof["receiving_binding"]["profile"] == "scoped-complete2487-v1"
         and numerical_proof["schema"] == "heptatorch.scoped-complete2487.reduction-complete-source-proof.v1"
         and numerical_proof["complete_guarded_native_infrastructure_inverse_count"] == 5
         and numerical_proof["complete_local_physical_admissions_required"] is True
         and numerical_proof["exact_cross_host_projection_field"] ==
             "complete_input_bindings.<absolute-path>.stat"
         and numerical_proof["old_legacy2487_numerical_qualification_transferred"] is False
         and numerical_proof["complete_frozen_legacy2487_source_proof"] ==
             frozen_proof["complete_current_numerical_source_proof"]
         and numerical_proof["numerical_qualification_transferred"] is False,
         "the whole current numerical source receiver retains every original predicate and the exact canonical image")
    for path, fact in numerical_proof["complete_inputs"].items():
        need(identity(Path(path).read_bytes()) == fact, "each complete current reduction input remains exact")
        need(complete_inputs.setdefault(path, fact) == fact, "one full source identity across both complete branches")
    need(len(ledger["complete_current_receiving_sources"]) == 25
         and ledger["complete_guarded_parent_and_candidate_four_cold_pairs_required"]
         and ledger["actual_native_identity_must_be_read_from_complete_four_cold_admission"]
         and not ledger["original_successful_image_qualification_transferred"],
         "all complete current receiver sources require fresh original and current two-cold pairs")
    for relative, expected in ledger["complete_current_receiving_sources"].items():
        path = ROOT / relative
        actual = identity(path.read_bytes())
        need(actual == expected and complete_inputs.setdefault(str(path), actual) == actual,
             "entire current numerical receiver remains fixed")
    for key in ("population", "verify"):
        path = ROOT / ledger["files"][key]["original_path"]
        originals[key] = path.read_bytes()
        complete_inputs[str(path)] = identity(originals[key])
    expected_edits_and_helpers = {"population": (10, 5), "driver": (8, 10), "verify": (15, 5)}
    sources, proofs = {}, {}
    for name, item in ledger["files"].items():
        need((len(item["edits"]), len(item["preserved_complete_functions"])) == expected_edits_and_helpers[name],
             "every original producer edit and retained-helper census: " + name)
        derived, retained = apply(originals[name], item)
        sources[name] = derived
        proofs[name] = dict(original=item["original"], derived=item["derived"],
            original_source_location=item.get("original_path", item.get("virtual_original_constructor")),
            edits=item["edits"], preserved_complete_functions=retained,
            complete_original_source_inverse=True, complete_global_literal_inverse=True)
    receiving = {}
    need(set(ledger["complete_frozen_legacy2487_family_receiving_inverses"]) == set(sources),
         "all three complete frozen family producers have exact current receiving inverses")
    for name, item in ledger["complete_frozen_legacy2487_family_receiving_inverses"].items():
        received, retained = apply(frozen_sources[name], item)
        need(received == sources[name], "both complete source paths produce the same entire current family program")
        receiving[name] = dict(original=item["original"], derived=item["derived"], edits=item["edits"],
            preserved_complete_functions=retained, whole_forward_position_and_global_inverses=True)
    old_loop, new_loop = loop_body(originals["population"], False), loop_body(sources["population"], True)
    old_int32, new_int32 = int32_body(originals["population"], False), int32_body(sources["population"], True)
    need(old_loop == new_loop and identity(old_loop) == ledger["whole_original_I64_population_loop_body"],
         "every byte of the complete original I64 numeric, reference, replay and resource loop remains unchanged")
    need(old_int32 == new_int32 and identity(old_int32) == ledger["whole_original_Int32_population_block"],
         "the complete original Int32 block differs only by its four-space selection guard")
    need((HERE / "verify.py").read_bytes() == sources["verify"],
         "the actual final-reader physical source is the complete admitted derived producer")
    need(constructor.derive() == (frozen_originals, frozen_sources, frozen_proof)
         and numerical_source.check() == numerical_proof
         and constructor_path.read_bytes() == constructor_raw and ledger_path.read_bytes() == raw,
         "both entire original and family source derivations remain stable")
    proof = dict(schema="heptatorch.reduction-scoped-complete2487.family-entire-source-inverses.v1",
        complete_original_driver_derivation=frozen_proof["complete_original_driver_derivation"],
        complete_frozen2440_family_source_inverse=frozen_proof["complete_frozen2440_family_source_inverse"],
        complete_frozen2440_family_receiving_inverses=frozen_proof["complete_frozen2440_family_receiving_inverses"],
        complete_frozen2483_family_source_inverse=frozen_proof["complete_frozen2483_family_source_inverse"],
        complete_frozen2483_family_receiving_inverses=frozen_proof["complete_frozen2483_family_receiving_inverses"],
        complete_frozen_legacy2487_family_source_inverse=frozen_proof,
        complete_frozen_legacy2487_family_receiving_inverses=receiving,
        complete_current_numerical_source_proof=numerical_proof,
        current_population_selection_matches_frozen_family_receiving_path=True,
        complete_actual_original_driver_constructor_code=parent_code,
        source_ledger=identity(raw), complete_derivations=proofs,
        complete_original_I64_numerical_loop=identity(old_loop),
        complete_original_Int32_numerical_block=identity(old_int32),
        entire_original_I64_numerical_loop_byte_identical=True,
        entire_original_Int32_block_only_four_space_guard=True,
        complete_inputs=complete_inputs, all_original_native_request_timeouts_and_resource_limits_unchanged=True,
        all_original_private_and_supervisor_bodies_preserved=True,
        original_family_stage_counts={"all":3,"dim":5,"multi":5,"int32":5},
        complete_original_stage_count=18, original_per_family_counts=expected_counts,
        original_host_budgets_seconds=[5400,14400], all19_live_CodeType_fields_required=True,
        complete_forward_positional_and_global_inverses=True, source_only=True,
        original_canonical_and_legacy_source_ancestry_preserved=True,
        actual_native_identity_must_be_read_from_complete_four_cold_admission=True,
        complete_guarded_parent_and_candidate_four_cold_pairs_required=True,
        every_complete_local_physical_admission_retained=True,
        exact_cross_host_projection_field="complete_input_bindings.<absolute-path>.stat",
        old_legacy2487_numerical_qualification_transferred=False,
        actual_Torch_executed=False, native_executed=False, old_qualification_transferred=False)
    return originals, sources, proof
