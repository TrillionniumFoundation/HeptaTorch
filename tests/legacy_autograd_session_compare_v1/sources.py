"""Admit both whole comparison populations and the exact original/repaired four-cold source chain."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
I64 = ROOT / "tests/legacy_autograd_session_compare_i64_v1"
LEDGER_SHA = "106d657a146aeb389a35b8d65c86008f90fa1a8d286866d6c3419a785dcd81c3"
PREDICATES = ROOT / "tests/typed_triangle60011_native_v1/predicates.py"
PREDICATES_SHA = "61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def transform(original, edits):
    """Record every exact replacement position, then restore the entire original."""
    current, positions = original, []
    for edit in edits:
        a, b, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(a != b and type(count) is int and count > 0 and current.count(a) == count,
             "exact whole-source forward context and multiplicity")
        cursor = 0
        for _ in range(count):
            at = current.index(a, cursor)
            current = current[:at] + b + current[at+len(a):]
            positions.append((at, a, b))
            cursor = at + len(b)
    inverse = current
    for at, before, after in reversed(positions):
        need(inverse[at:at+len(after)] == after, "exact positional source inverse")
        inverse = inverse[:at] + before + inverse[at+len(after):]
    need(inverse == original, "every byte of the complete original producer restored")
    return current


def verify_derivation(original, derived, item):
    need(identity(original) == item["original"] and identity(derived) == item["derived"],
         "both complete original and receiving source identities")
    need(transform(original, item["edits"]) == derived, "all and only declared complete-source edits")
    return dict(original=item["original"], derived=item["derived"], edits=item["edits"],
                complete_original_source_inverse=True)


def live_code(module, path=None):
    need(identity(PREDICATES.read_bytes())["sha256"] == PREDICATES_SHA,
         "the complete stable typed nineteen-field CodeType census")
    if path is not None:
        need(Path(module.__file__).resolve(strict=True) == Path(path).resolve(strict=True),
             "live module location is its actual complete physical source")
    predicates = load(PREDICATES, "complete_comparison_code_values")
    return predicates.assert_actual_module(module)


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
    need(__debug__, "unoptimized complete-source admission")
    records = {}
    def read(path, expected=None):
        path = Path(path)
        need(not path.is_symlink(), "ordinary immutable complete producer")
        path = path.resolve(strict=True)
        need(path.is_relative_to(ROOT), "complete producer remains within this checkout")
        raw = path.read_bytes()
        fact = identity(raw)
        if expected is not None:
            need(all(fact[key] == value for key, value in expected.items()),
                 "exact whole producer identity: " + str(path.relative_to(ROOT)))
        if path.suffix == ".py":
            ast.parse(raw, filename=str(path))
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        need(records.setdefault(str(path), fact) == fact, "consistent source bytes on every access")
        if inputs is not None:
            inputs.read(path, fact)
        return raw
    parent_path = ROOT / "tests/rankn_int32_compare_v1/sources.py"
    parent_raw = read(parent_path, dict(bytes=8411,
        sha256="789370ff614bd85ebb0122fa09bb47f6247f0c1254d0e7e3f01bc9090c5067b3"))
    parent = load(parent_path, "canonical2483_complete_original2444_comparison_sources")
    original = parent.check(inputs)
    need(parent_path.read_bytes() == parent_raw
         and original["complete_Int32_python_sources"] == 15
         and original["complete_I64_receiving_python_sources"] == 11
         and original["complete_original_inverse_count"] == 24
         and original["original_I64_cases"] == 2566 and original["Int32_cases"] == 2569
         and not original["numerical_qualification_transferred"]
         and not original["native_executed"] and not original["actual_Torch_executed"],
         "all complete original2444 mathematical sources, Owner, resources and original source inverses")
    for path, fact in original["complete_inputs"].items():
        read(path, fact)
    frozen_path = ROOT / "tests/canonical_leaf2483_compare_v1/sources.py"
    frozen_raw = read(frozen_path, dict(bytes=12211,
        sha256="400672fb62201b43480a27929d749c1d21727b3f80d03b14fa766947a286393b"))
    frozen_module = load(frozen_path, "legacy_session_whole_frozen2483_comparison_sources")
    frozen = frozen_module.check(inputs)
    need(frozen_path.read_bytes() == frozen_raw
         and frozen["complete_frozen2444_source_proof"] == original
         and frozen["complete_receiving_inverse_count"] == 27
         and frozen["complete_original_inverse_count"] == 24
         and frozen["receiving_binding"]["functions"] == 2483
         and not frozen["numerical_qualification_transferred"]
         and not frozen["native_executed"] and not frozen["actual_Torch_executed"],
         "the entire immutable canonical2483 comparison source guard executes before the receiver")
    for path, fact in frozen["complete_inputs"].items():
        read(path, fact)
    ledger = json.loads(read(HERE / "source-edits.json", dict(sha256=LEDGER_SHA)))
    need(ledger["schema"] == "heptatorch.legacy-session2487.compare-complete-numerical-producer-derivations.v1"
         and ledger["old_I64_numerical_Owner_resource_reader_bodies_unchanged"]
         and ledger["I64_active_main_image_count_only_changed"]
         and ledger["original_I64_fixed1421_admission_explicitly_replaced"]
         and ledger["all_ten_original_build_fields_preserved"]
         and ledger["source_wire_words_remain64bit"]
         and ledger["original_recipe_order_and_all_64bit_geometry_preserved"]
         and ledger["all_original24MiB_resource_limits_and6_allocation_failures_and6_recoveries_per_dtype_retained"]
         and ledger["all_original8_raw_reader_controls_per_dtype_retained"]
         and not ledger["mixed_dtype_promotion_implemented"]
         and not ledger["old_I64_numerical_qualification_transferred"],
         "explicit complete I64 preservation and signed32-only extension")
    for folder, key, count in ((HERE, "required_python", 15), (I64, "required_I64_python", 11)):
        expected = ledger[key]
        need(len(expected) == len(set(expected)) == count
             and {path.name for path in folder.glob("*.py")} == set(expected),
             "every complete receiving Python file, with no omitted CLI")
        for name in sorted(expected):
            read(folder / name)
    derivations = {}
    for folder, key in ((HERE, "Int32_files"), (I64, "original_I64_receivers")):
        current = {}
        for name, item in ledger[key].items():
            current[name] = verify_derivation(
                read(ROOT / item["original_path"], item["original"]),
                read(folder / name, item["derived"]), item)
        need(len(current) == 11, "all eleven complete producer and build-binding source inverses")
        derivations[key] = current
    originals = {path:identity(read(ROOT / path, fact))
                 for path, fact in ledger["original_I64_sources"].items()}
    need(len(originals) == 11, "all complete frozen original I64 sources")
    decoders = []
    for item in ledger["complete_decoder_inverses"]:
        decoders.append(verify_derivation(
            read(ROOT / item["original_path"], item["original"]),
            read(ROOT / item["path"], item["derived"]), item))
    need(len(decoders) == 2, "complete physical Owner and wire decoder inverses")
    for path, fact in ledger["fixed_dependencies"].items():
        read(ROOT / path, fact)
    receiving = ledger["receiving_binding"]
    need(receiving["functions"] == 2487 and receiving["profile"] == "legacy-autograd-session2487-v1"
         and receiving["prefix"] == "hialegacysession"
         and receiving["path"] == "tests/legacy_autograd_session_backward422_v1/native_binding.py"
         and ledger["frozen2444_receiving_binding"] == original["receiving_binding"]
         and ledger["frozen2483_receiving_binding"] == frozen["receiving_binding"]
         and ledger["complete_original2483_source_guard_required"]
         and ledger["complete_original_comparison_binding_required"]
         and not ledger["new_native_identity_predicted"]
         and not ledger["original_failure_reclassified"],
         "one explicit full original/repaired four-cold receiving profile")
    for path, fact in ledger["complete_four_cold_source_inputs"].items():
        read(ROOT / path, fact)
    infrastructure = {}
    for path, item in ledger["native_infrastructure_inverses"].items():
        need(path == item["current_path"], "exact unchanged shared four-cold implementation")
        before = read(ROOT / item["path"], item["original"])
        current = read(ROOT / path, item["derived"])
        need(before == item["original_source"].encode(), "whole original infrastructure body retained")
        infrastructure[path] = complete_inverse(before, current, item)
    need(len(infrastructure) == 2, "complete original/native builder and four-cold reader inverses")
    composer = load(ROOT / "tools/current_runtime/legacy_autograd_session_v1/compose.py",
                    "legacy_session_complete_comparison_native_source")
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
         "all four exact HIA gateways and all 2480 other whole bodies admitted without native qualification")
    read(ROOT / receiving["path"], {key:receiving[key] for key in ("bytes", "sha256")})
    need((HERE / "build_binding.py").read_bytes() == (I64 / "build_binding.py").read_bytes(),
         "both populations execute the same complete current binding source")
    receiver_raw = read(HERE / "receiver-edits.json")
    receiver = json.loads(receiver_raw)
    expected_paths, original_paths = {}, {}
    for kind, folder, previous, names in (
            ("int32", HERE, ROOT / "tests/canonical_leaf2483_compare_v1", ledger["required_python"]),
            ("i64", I64, ROOT / "tests/canonical_leaf2483_compare_i64_v1", ledger["required_I64_python"])):
        for name in names:
            expected_paths[kind + "/" + name] = (folder / name).relative_to(ROOT).as_posix()
            original_paths[kind + "/" + name] = (previous / name).relative_to(ROOT).as_posix()
    expected_paths["int32/source-edits.json"] = (HERE / "source-edits.json").relative_to(ROOT).as_posix()
    original_paths["int32/source-edits.json"] = "tests/canonical_leaf2483_compare_v1/source-edits.json"
    need(receiver["schema"] == "heptatorch.legacy-session2487.compare-receiving-source-inverses.v1"
         and set(receiver["files"]) == set(expected_paths) and len(expected_paths) == 27
         and receiver["all_original_numerical_resource_and_Owner_predicates_preserved"]
         and not receiver["original_fixtures_or_expected_values_changed"]
         and not receiver["old_qualification_transferred"],
         "all twenty-six complete current comparison sources and their entire source ledger")
    receiving_inverses = {}
    for name, item in receiver["files"].items():
        need(item["current_path"] == expected_paths[name] and item["path"] == original_paths[name],
             "the exact current and original physical producer locations")
        before = read(ROOT / item["path"], item["original"])
        current = read(ROOT / item["current_path"], item["derived"])
        receiving_inverses[name] = complete_inverse(before, current, item)
        restored = current
        for change in reversed(item["edits"]):
            a, b = change["before"].encode(), change["after"].encode()
            need(restored.count(b) == change["count"], "all complete receiving global inverse occurrences")
            restored = restored.replace(b, a)
        need(restored == before, "the complete original physical comparison producer is restored globally")
    need(set(receiver["support_files"]) == {"README.md"}, "one complete receiving scope document")
    support_inverses = {}
    for name, item in receiver["support_files"].items():
        need(item["current_path"] == (HERE / name).relative_to(ROOT).as_posix(),
             "exact complete receiving support path")
        support_inverses[name] = complete_inverse(
            read(ROOT / item["path"], item["original"]), read(HERE / name, item["derived"]), item)
    for path, fact in tuple(records.items()):
        need(identity(Path(path).read_bytes()) == fact,
             "all complete inputs unchanged throughout source admission")
    result = dict(schema="heptatorch.legacy-session2487.compare-complete-source-proof.v1",
        complete_Int32_python_sources=15, complete_I64_receiving_python_sources=11,
        complete_original_inverse_count=24, complete_original_I64_sources=originals,
        complete_Int32_derivations=derivations["Int32_files"],
        complete_I64_receiving_derivations=derivations["original_I64_receivers"],
        complete_decoder_inverses=decoders, receiving_binding=receiving,
        complete_inputs=records, original_I64_numerical_Owner_resource_reader_bodies_unchanged=True,
        original_I64_main_image_count_only_changed=True,
        old_fixed1421_admission_explicitly_replaced_by_complete2487=True,
        all_ten_original_build_fields_preserved=True,
        all_original_I64_geometry_and_recipe_order_preserved=True,
        original_I64_cases=2566, original_I64_calls=15396,
        Int32_cases=2569, Int32_calls=15414, Int32_extra_I64_refusal_transactions=36,
        original24MiB_memory_limit_per_dtype=True,
        original8_raw_controls_per_dtype=True,
        source_wire_words_remain64bit=True,
        mixed_dtype_promotion_implemented=False,
        numerical_qualification_transferred=False, native_executed=False, actual_Torch_executed=False)
    result.update(complete_receiving_source_inverses=receiving_inverses,
        complete_receiving_inverse_count=27, complete_frozen2444_source_proof=original,
        complete_frozen2483_source_proof=frozen, complete_legacy_session_source=legacy,
        complete_native_infrastructure_inverses=infrastructure,
        complete_receiving_support_inverses=support_inverses,
        original_cold_images_required=2, repaired_cold_images_required=2,
        new_native_identity_predicted=False, original2483_numerical_qualification_transferred=False,
        all_original2444_numeric_resource_private_and_pure_predicates_preserved=True,
        original_fixtures_or_expected_values_changed=False,
        old2444_numerical_qualification_transferred=False)
    return result


def source_check(inputs=None):
    return check(inputs)
