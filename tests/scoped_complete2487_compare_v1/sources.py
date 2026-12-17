"""Admit both whole comparison populations and the complete guarded2487 four-cold source chain."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
I64 = ROOT / "tests/scoped_complete2487_compare_i64_v1"
LEDGER_SHA = "63356b8c7e48fff2f98be8c95d8aa4451b2a5985dd51d61b024a9c1e6cb441b2"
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


def guarded_source(read, ledger, previous_legacy):
    CURRENT_SOURCE = dict(bytes=7744000, sha256="b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304")
    PARENT_SOURCE = dict(bytes=7743997, sha256="a1ecae31e33faca0edbc76ae2b54387c36ba1f007e372f7ab8aabd20e299cffc")
    BASE_SOURCE = dict(bytes=7743169, sha256="2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552")
    for path, fact in ledger["complete_guarded_source_inputs"].items():
        read(ROOT / path, fact)
    paired_path = ROOT / "tests/scoped_complete2487_v1/admission.py"
    read(paired_path, ledger["complete_guarded_source_inputs"][paired_path.relative_to(ROOT).as_posix()])
    paired = load(paired_path, "comparison_complete_guarded_paired_source_reader")
    canonical_inputs, legacy_inputs = paired.common.Inputs(), paired.common.Inputs()
    canonical = paired.canonical_parent_source(canonical_inputs)
    legacy = paired.complete_legacy_parent_source(legacy_inputs)
    for facts in (canonical_inputs.finish(), legacy_inputs.finish()):
        for path, fact in facts.items():
            read(path, {key: fact[key] for key in ("bytes", "sha256")})
    base = read(ROOT / "reports/scoped_complete2487_v1/original2487.hepta", BASE_SOURCE)
    parent, candidate, core = paired.COMPOSER.compose(base, "2487")
    need(parent == read(ROOT / "reports/scoped_complete2487_v1/parent2487.hepta", PARENT_SOURCE)
         and candidate == read(ROOT / "reports/scoped_complete2487_v1/candidate2487.hepta", CURRENT_SOURCE)
         and core["schema"] == "heptatorch.scoped-complete2487.paired-source.v1"
         and core["status"] == "SOURCE_ONLY_COMPLETE2487_SCOPED_SESSION_FAMILIES_AND_POSITIVE64_DERIVED"
         and core["functions"] == core["original_parent_functions"] == 2487
         and core["base_parent"] == BASE_SOURCE
         and core["original_source"] == PARENT_SOURCE and core["source"] == CURRENT_SOURCE
         and core["unchanged_function_count"] == 2482
         and len(core["changed_scope_functions"]) == 5 and len(core["changed_gateway_functions"]) == 3
         and core["complete_prior_legacy_source_admission"] == previous_legacy
         and core["complete_prior_legacy_source_admission"] == legacy["complete_original_constructor_proof"]
         and core["complete_original_canonical2440_source_admission"] == canonical["complete_original_constructor_proof"],
         "every complete base, guarded parent and candidate source and both full historical source admissions")
    paired.BUILDER.historical_scoped_source_proof(core["complete_prior_scoped2444_source_admission"])
    paired.BUILDER.historical_legacy_source_proof(core["complete_prior_legacy_source_admission"])
    need(all(core[key] is True for key in (
             "complete_gateway_source_inverse", "complete_historical_gateway_derivation",
             "legacy_version1_only", "explicit_v2_v3_routes_unchanged", "original_call_graph_unchanged",
             "existing_entry_unchanged", "complete_original3104_inputs_unchanged",
             "old88_parent_depth9_refusals_preserved", "successor_depth65_refusals_require_actual_qualification",
             "original_empty_scoped_view_refusal_preserved", "legacy218_depth8_unchanged",
             "whole_forward", "whole_position_inverse", "whole_global_inverse"))
         and all(core[key] is False for key in (
             "nested_wrapper_added", "Owner_layout_changed", "Owner_header_fields_added",
             "function_arity_changed", "command_format_or_version_changed",
             "expected_status_or_raw_response_rewritten", "compiler_executed", "native_executed",
             "Torch_executed", "old_qualification_transferred", "runtime_qualified",
             "full_pytorch_rewrite_complete")),
         "every current ABI, original numerical routing, complete whole-source inverse and honest source-only predicate")
    for label, expected, unchanged, changed in (
            ("parent", PARENT_SOURCE, 2484, 3), ("candidate", CURRENT_SOURCE, 2479, 8)):
        row = core["complete_profiles"][label]
        need(row["functions"] == row["complete_original_functions"] == 2487
             and row["original"] == BASE_SOURCE and row["current"] == expected
             and row["complete_unchanged_functions"] == unchanged and len(row["changed_functions"]) == changed
             and row["appended_functions"] == [] and len(row["complete_original_aliases"]) == 3
             and row["complete_typed_SSA"] == core["complete_typed_SSA"][label]
             and len(row["complete_typed_SSA"]) == 9
             and all(row[key] is True for key in (
                 "whole_forward", "whole_position_inverse", "whole_global_inverse",
                 "complete_original_call_sequence_unchanged", "existing_entry_unchanged"))
             and row["undeclared_native_dependencies_added"] is row["nested_wrapper_added"] is False,
             "whole current profiles and all nine complete typed native bodies")
    graph = core["complete_current_scope_graph"]
    partition = core["complete_partition"]
    need(len(graph["dependencies"]) == graph["dependencies_count"] == 235
         and len(graph["reverse_callers"]) == graph["reverse_callers_count"] == 512
         and graph["complete_original_call_sequence_unchanged"] is graph["legacy218_depth8_unchanged"] is True
         and partition["base_to_parent_changed_groups"] == [0, 35, 40]
         and partition["parent_to_candidate_changed_groups"] == [2, 13]
         and partition["pair_unchanged_units"] == 42
         and partition["complete_partition_membership_unchanged"] is True
         and partition["grouping_limits"] == dict(assignments=3600, blocks=1000, functions=65),
         "complete current source dependency graph and exact changed partitions")
    for label in ("base", "parent", "candidate"):
        row = partition[label]
        need(row["total_units"] == len(row["units"]) == 44
             and [row[key] for key in (
                 "maximum_group_assignments", "maximum_group_blocks", "maximum_group_functions")] == [3597, 995, 65]
             and row["compiler_executed"] is row["objects_produced"] is row["runtime_qualified"] is False,
             "entire original portable source admission and all44 whole unit partitions")
    for path, fact in paired.BUILDER.PINS.items():
        read(ROOT / path, fact)
    infrastructure = {}
    for path, item in ledger["guarded_native_infrastructure_inverses"].items():
        need(path == item["current_path"], "exact complete current guarded infrastructure path")
        infrastructure[path] = complete_inverse(
            read(ROOT / item["path"], item["original"]), read(ROOT / path, item["derived"]), item)
    need(len(infrastructure) == 5, "four complete shared guarded sources and one exact original-artifact adapter")
    return core, canonical, legacy, infrastructure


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
    legacy_path = ROOT / "tests/legacy_autograd_session_compare_v1/sources.py"
    legacy_raw = read(legacy_path, dict(bytes=18873,
        sha256="ca4d0a5f4eccbc41e1067e3133ec050ac341de76cee251185d24fbe60d4f5a59"))
    legacy_module = load(legacy_path, "guarded2487_whole_frozen_legacy_comparison_sources")
    legacy_frozen = legacy_module.check(inputs)
    need(legacy_path.read_bytes() == legacy_raw
         and legacy_frozen["complete_frozen2444_source_proof"] == original
         and legacy_frozen["complete_frozen2483_source_proof"] == frozen
         and legacy_frozen["complete_receiving_inverse_count"] == 27
         and legacy_frozen["complete_original_inverse_count"] == 24
         and legacy_frozen["receiving_binding"]["functions"] == 2487
         and not legacy_frozen["numerical_qualification_transferred"]
         and not legacy_frozen["native_executed"] and not legacy_frozen["actual_Torch_executed"],
         "the entire immutable legacy2487 comparison source guard executes before the guarded receiver")
    for path, fact in legacy_frozen["complete_inputs"].items():
        read(path, fact)
    ledger = json.loads(read(HERE / "source-edits.json", dict(sha256=LEDGER_SHA)))
    need(ledger["schema"] == "heptatorch.scoped-complete2487.compare-complete-numerical-producer-derivations.v1"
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
    need(receiving["functions"] == 2487 and receiving["profile"] == "scoped-complete2487-v1"
         and receiving["prefix"] == "scope_complete2487"
         and receiving["path"] == "tests/scoped_complete2487_compare_family_v1/native_binding.py"
         and ledger["frozen2444_receiving_binding"] == original["receiving_binding"]
         and ledger["frozen2483_receiving_binding"] == frozen["receiving_binding"]
         and ledger["frozen_legacy2487_receiving_binding"] == legacy_frozen["receiving_binding"]
         and ledger["complete_original2483_source_guard_required"]
         and ledger["complete_original_legacy2487_source_guard_required"]
         and ledger["complete_original_artifact_reader_required"]
         and ledger["every_physical_admission_retained_with_content_and_mode_projection"]
         and not ledger["new_native_identity_predicted"]
         and not ledger["original_failure_reclassified"],
         "one explicit complete guarded parent/candidate four-cold receiving profile")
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
    guarded, canonical2440, legacy_parent, guarded_infrastructure = guarded_source(read, ledger, legacy)
    read(ROOT / receiving["path"], {key:receiving[key] for key in ("bytes", "sha256")})
    need((HERE / "build_binding.py").read_bytes() == (I64 / "build_binding.py").read_bytes(),
         "both populations execute the same complete current binding source")
    receiver_raw = read(HERE / "receiver-edits.json")
    receiver = json.loads(receiver_raw)
    expected_paths, original_paths = {}, {}
    for kind, folder, previous, names in (
            ("int32", HERE, ROOT / "tests/legacy_autograd_session_compare_v1", ledger["required_python"]),
            ("i64", I64, ROOT / "tests/legacy_autograd_session_compare_i64_v1", ledger["required_I64_python"])):
        for name in names:
            expected_paths[kind + "/" + name] = (folder / name).relative_to(ROOT).as_posix()
            original_paths[kind + "/" + name] = (previous / name).relative_to(ROOT).as_posix()
    expected_paths["int32/source-edits.json"] = (HERE / "source-edits.json").relative_to(ROOT).as_posix()
    original_paths["int32/source-edits.json"] = "tests/legacy_autograd_session_compare_v1/source-edits.json"
    need(receiver["schema"] == "heptatorch.scoped-complete2487.compare-receiving-source-inverses.v1"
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
    result = dict(schema="heptatorch.scoped-complete2487.compare-complete-source-proof.v1",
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
        complete_frozen_legacy2487_source_proof=legacy_frozen,
        complete_guarded2487_source=guarded,
        complete_guarded_original_canonical2440_derivation=canonical2440,
        complete_guarded_original_legacy2487_derivation=legacy_parent,
        complete_guarded_native_infrastructure_inverses=guarded_infrastructure,
        complete_guarded_native_infrastructure_inverse_count=5,
        physical_admission_content_projection_required=True,
        complete_local_physical_admissions_required=True,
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
