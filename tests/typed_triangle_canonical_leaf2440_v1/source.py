#!/usr/bin/env python3
"""Replay every original typed3104 source gate and admit its complete canonical2440 receiver."""
import argparse
import ast
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = HERE.parent / "typed_triangle_initial_page_v1"
ORIGINAL = {
    "base_observer.py": {
        "path": "tests/typed_triangle_initial_page_v1/base_observer.py",
        "bytes": 13535,
        "sha256": "012a92edd3a8ef9b3a0b020bbe468707235b724162101e769f0ff57d7a08ff17"
    },
    "launch.py": {
        "path": "tests/typed_triangle_initial_page_v1/launch.py",
        "bytes": 7618,
        "sha256": "68b5f5e838fbd4521af7e007a464fdf8c76129c1f6ba1a939380fe496d07a143"
    },
    "native_admission.py": {
        "path": "tests/typed_triangle_initial_page_v1/native_admission.py",
        "bytes": 18922,
        "sha256": "a34380d820e4dfe72783bc89aafc9db4d9a820a58d1b3a14e03245dd37d5e56d"
    },
    "native-source-edits.json": {
        "path": "tests/typed_triangle_initial_page_v1/native-source-edits.json",
        "bytes": 224072,
        "sha256": "b16227597750b130ca3ed0fb8e939ad631f1103ec09aad004dfe7ea4df070b3c"
    },
    "native.py": {
        "path": "tests/typed_triangle_initial_page_v1/native.py",
        "bytes": 11399,
        "sha256": "ae27451387ec7c0cb5741a83e06b787ca57e1381fdeba3ce3a59dc1fe7bbda54"
    },
    "negative.py": {
        "path": "tests/typed_triangle_initial_page_v1/negative.py",
        "bytes": 19182,
        "sha256": "d4c62b5ccc8ec90aa165c6f76319a9017a7aaf0a0dd2325476b56c5e05305cf4"
    },
    "observer.py": {
        "path": "tests/typed_triangle_initial_page_v1/observer.py",
        "bytes": 24104,
        "sha256": "9eb4df3f74d9eb38e237d8af7e1ad5dbc8d44d66fee45a46624177abb839ec13"
    },
    "predicates.py": {
        "path": "tests/typed_triangle_initial_page_v1/predicates.py",
        "bytes": 10041,
        "sha256": "61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2"
    },
    "program.py": {
        "path": "tests/typed_triangle_initial_page_v1/program.py",
        "bytes": 35912,
        "sha256": "3e95215ece434328934d840359f3326f03ce1e7a7f83f2cf8c4eeeee0db2f3c5"
    },
    "qualify.py": {
        "path": "tests/typed_triangle_initial_page_v1/qualify.py",
        "bytes": 21762,
        "sha256": "2425124c1414df636e2f8251dd04ee8ae461fb997ded117f39d6a20e41a5b813"
    },
    "README.md": {
        "path": "tests/typed_triangle_initial_page_v1/README.md",
        "bytes": 11372,
        "sha256": "d025cfae95b3ba29b16e79776d59d58d83fd842a9ae47a20f8c0d41bb079455b"
    },
    "replay.py": {
        "path": "tests/typed_triangle_initial_page_v1/replay.py",
        "bytes": 11360,
        "sha256": "bb6acf4717bb576f697afa098f0f540b5e854999a543a4c5ab3eff99a4b6e48f"
    },
    "resources.py": {
        "path": "tests/typed_triangle_initial_page_v1/resources.py",
        "bytes": 21917,
        "sha256": "ebe461d886040369d7ed2e0df4d02924d58de351b237f34acf12e00487b48845"
    },
    "source.py": {
        "path": "tests/typed_triangle_initial_page_v1/source.py",
        "bytes": 38555,
        "sha256": "1c0342407cc6bcee764a76c724d0ad9c2ddf58d3f8451f778488d6f070c314f0"
    },
    "workflow-edits.json": {
        "path": "tests/typed_triangle_initial_page_v1/workflow-edits.json",
        "bytes": 8424,
        "sha256": "e4a6af8c95f877e94b5a5f1f1384b37d9e97d30ec59765c65f8623158d3ab31a"
    }
}
FILES = {*ORIGINAL, "receiving-edits.json"}
DERIVED = set(ORIGINAL) - {"source.py", "workflow-edits.json", "README.md"}
CHANGED_FUNCTIONS = {
    "native_admission.py": {"producer_paths", "source_inventory", "source_abi", "bind", "binding_census"},
    "launch.py": {"main"},
    "qualify.py": {"main"},
}
ADDED_FUNCTIONS = {"native_admission.py": {"source_abi.parse"}}
WORKFLOW = ".github/workflows/hia-typed-triangle-canonical-leaf2440.yml"
OLD_WORKFLOW = {
    "path": ".github/workflows/hia-typed-triangle-initial-page.yml",
    "bytes": 230247,
    "sha256": "83a8b3e1471de4120fc11e747650dc85dcfaa5ec218e33b44e2af77575ac5c32"
}
OLD_TEMP = "hia-nested-options-int32-public-ad-acquire"
TEMP = "hia-typed-triangle-canonical-leaf2440"
PRESERVED_STEPS = [
    "Check out the pinned HIA compiler source",
    "Preserve all original1025 source predicates and check the complete typed triangle union",
    "Preserve all1284 original source predicates and bind explicit public acquisition",
    "Bind every complete typed3104 producer and execute source Payload and actual CodeType controls before bootstrap",
    "Prove the whole original collector inverse and exact host deadline before private preparation",
    "Admit the exact unused-first-page reader and every complete original typed3104 gate",
    "Rebuild the fixed compiler, input32 linker and independent image16 linker",
    "Prepare and verify every private Python support file, locked dependency and original wheel member",
    "Observe all3104 public graphs and24832 backwards in a fresh supervised private process",
    "Recheck the complete private interpreter and dependencies after all3104 actual public-graph observations",
    "Reproduce every actual snapshot and bind full process and private-installation custody",
    "Bind the actual7200 receipt and all unchanged original numerical and private custody evidence",
]
STAGE_NAMES = ["native", "replay", "negative-native", "negative-replay", "resources-native", "resources-replay"]
STAGE_DEADLINES = [7200, 7200, 600, 600, 1800, 1800]
_path = OLD / "source.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != ORIGINAL["source.py"]["sha256"]:
    raise ValueError("whole original initial-page source guard")
_spec = importlib.util.spec_from_file_location("canonical_leaf2440_original_initial_page_source", _path)
original = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), original.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("original source guard changed during load")
need, identity, canonical = original.need, original.identity, original.canonical


def fixed_fact(value):
    return {key: value[key] for key in ("bytes", "sha256")}


def receiver_sources(audit, ledger):
    need(ledger["schema"] == "heptatorch.typed3104.canonical-leaf2440.receiving-edits.v1"
         and ledger["original_head"] == "6ab21f1f335e43ba27e36dd1dc3d230d1fc77d45"
         and ledger["original_directory"] == OLD.relative_to(ROOT).as_posix()
         and ledger["current_directory"] == HERE.relative_to(ROOT).as_posix()
         and set(ledger["sources"]) == DERIVED
         and set(ledger["authored"]) == {"source.py", "README.md"}
         and ledger["native_HIA_changed"] is True
         and ledger["original_failed_run"] == 49804650246
         and ledger["original_failure_reclassified"] is False
         and ledger["numeric_and_Owner_predicates_changed"] is False,
         "entire declared receiver, frozen parent and unchanged numerical scope")
    result = {}
    for name in sorted(DERIVED):
        record, fact = ledger["sources"][name], ORIGINAL[name]
        need(record["original_path"] == fact["path"]
             and record["current_path"] == (HERE / name).relative_to(ROOT).as_posix()
             and record["original"] == fixed_fact(fact), "complete original/current receiving paths")
        before = audit.read(ROOT / fact["path"], fixed_fact(fact))
        after = audit.read(HERE / name, record["current"])
        need(record["original_text"].encode("ascii") == before,
             "complete original source retained in its receiving inverse")
        if record["edits"]:
            need(original.transform(before, record["edits"]) == after,
                 "whole receiver forward, positioned inverse and global inverse")
        else:
            need(before == after, "entire immutable original source copied without any change")
        if name.endswith(".py"):
            old_functions, old_classes = original.definitions(before)
            new_functions, new_classes = original.definitions(after)
            need(set(old_functions) <= set(new_functions)
                 and set(new_functions) - set(old_functions) == ADDED_FUNCTIONS.get(name, set())
                 and set(old_classes) == set(new_classes),
                 "every complete original callable retained and only the explicit source parser added")
            changed = {key for key in old_functions if old_functions[key] != new_functions[key]}
            need(changed == CHANGED_FUNCTIONS.get(name, set()),
                 "only receiving/custody metadata definitions change: " + name)
            need(all(new_classes[key] == value for key, value in old_classes.items()),
                 "every complete original class remains byte-identical")
            compile(after, str(HERE / name), "exec", dont_inherit=True, optimize=0)
            preserved = {key: identity(value) for key, value in old_functions.items() if key not in changed}
        else:
            need(name == "native-source-edits.json" and before == after,
                 "the copied historical ledger remains a frozen original, not the receiving derivation")
            changed, preserved = set(), {}
        result[name] = dict(original=fact, current=dict(path=record["current_path"], **identity(after)),
            explicit_edits=len(record["edits"]), whole_forward=True, whole_position_inverse=True,
            whole_global_inverse=True, changed_definitions=sorted(changed),
            preserved_complete_definitions=preserved)
    for name, fact in ledger["authored"].items():
        audit.read(HERE / name, fact)
    return result


def actual_guard(predicates, audit):
    path = Path(__file__).resolve(strict=True)
    raw = audit.read(path)
    tree = ast.parse(raw)
    compiled = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    expected = {value.co_name: value for value in compiled.co_consts if type(value) is predicates.types.CodeType}
    declared = {node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    need(set(expected) == declared and not any(isinstance(node, ast.ClassDef) for node in tree.body),
         "the complete receiving guard has exactly its declared top-level functions")
    checked = {}
    for name in sorted(declared):
        actual = globals()[name]
        need(inspect.isfunction(actual) and actual.__globals__ is globals()
             and predicates.code_value(actual.__code__) == predicates.code_value(expected[name]),
             "all nineteen actual receiving-guard CodeType fields and complete nested constants")
        checked[name] = predicates.code_identity(actual.__code__)
    need(audit.read(path) == raw, "whole actual guard source unchanged")
    return dict(path=path.relative_to(ROOT).as_posix(), source=identity(raw),
        code_identity_schema="heptatorch.complete-code-type-value-identity.v1", callables=checked)


def current_code_controls(old_check, program, audit):
    path = Path(old_check.__file__).resolve(strict=True)
    raw = audit.read(path, original.OLD_CHECK)
    functions, _ = original.definitions(raw)
    before = functions["changed_code_controls"]
    edits = [
        dict(before="binder.admit_application", after="binder.admit", count=3),
        dict(before='name="admit_application"', after='name="admit"', count=1),
    ]
    after = original.transform(before, edits)
    filename = str(HERE / "source.py") + ":whole-original-CodeType-controls-with-current-paired-admit"
    namespace = dict(old_check.__dict__)
    code = compile(after, filename, "exec", dont_inherit=True, optimize=0)
    exec(code, namespace)
    actual = namespace["changed_code_controls"]
    expected = next(value for value in code.co_consts if type(value) is program.predicates.types.CodeType)
    need(program.predicates.code_value(actual.__code__) == program.predicates.code_value(expected),
         "all19 fields of the complete explicitly derived current admission control")
    rows = actual(program)
    need(len(rows) == 6 and rows[-1]["name"] == "admit"
         and all(row["real_actual_CodeType_replacement_rejected"] for row in rows),
         "all five original numerical/physical controls plus the actual paired admission control reject")
    return dict(original_path=path.relative_to(ROOT).as_posix(),
        complete_original_function=before.decode("ascii"), original=identity(before),
        complete_current_function=after.decode("ascii"), current=identity(after),
        edits=edits, whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
        actual_CodeType=program.predicates.code_identity(actual.__code__), complete_controls=rows)


def temp_step(raw):
    for prefix in (b"$RUNNER_TEMP/", b"runner-temp/", b"\x24{{ runner.temp }}/"):
        raw = raw.replace(prefix + OLD_TEMP.encode("ascii"), prefix + TEMP.encode("ascii"))
    return raw


def whole_workflow(audit, pins):
    ledger = audit.json(HERE / "workflow-edits.json")
    need(ledger["schema"] == "heptatorch.typed3104.canonical-leaf2440.workflow-edits.v1"
         and ledger["original"] == OLD_WORKFLOW and ledger["current"]["path"] == WORKFLOW
         and ledger["complete_preserved_steps"] == PRESERVED_STEPS
         and ledger["native_HIA_changed"] is True
         and ledger["original_failure_reclassified"] is False
         and ledger["original_stage_deadlines"] == STAGE_DEADLINES
         and ledger["job_timeout_minutes"] == 360
         and ledger["complete_source_pins"] == pins,
         "whole original workflow and exact receiving source, deadline and scope contract")
    before = audit.read(ROOT / OLD_WORKFLOW["path"], fixed_fact(OLD_WORKFLOW))
    after = audit.read(ROOT / WORKFLOW, fixed_fact(ledger["current"]))
    need(original.transform(before, ledger["edits"]) == after,
         "complete workflow forward, positioned inverse and global inverse")
    old_steps, new_steps = original.workflow_steps(before), original.workflow_steps(after)
    need(len(old_steps) == 21 and len(new_steps) == 23,
         "all original steps retained by inverse plus the explicit receiving guard and paired cold side")
    preserved = {}
    for name in PRESERVED_STEPS:
        need(temp_step(old_steps[name]) == new_steps[name],
             "entire original source/reference/private/bootstrap gate retained with only its temporary root changed")
        preserved[name] = identity(new_steps[name])
    marker = b"canonical_receiving_pins = json.loads(r'''"
    need(after.count(marker) == 1, "one complete actual workflow receiving pin map")
    start = after.index(marker) + len(marker)
    end = after.index(b"''')", start)
    need(json.loads(after[start:end]) == pins, "every actual workflow source byte/hash pin matches the live guard")
    return dict(original=ledger["original"], current=ledger["current"],
        whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
        complete_preserved_steps=preserved, complete_source_pins=pins,
        original_steps=21, current_steps=23, six_original_stage_deadlines=STAGE_DEADLINES,
        four_actual_cold_images_required=True, job_timeout_minutes=360)


def source_and_builder(audit, admission, predicates):
    paired = admission.current_binding()
    fixed = dict(paired.BUILDER.PINS)
    fixed.update({
        "tests/public_leaf_canonical_handle_v1/admission.py": dict(
            bytes=21402, sha256="3279294f6c4dc2f0850ffc8b6ac4053f2afe30df73fa234638eb9faaef735af7"),
        "tests/public_leaf_canonical_handle_v1/common.py": dict(
            bytes=6961, sha256="88a50503bdc7c8e224d932347b695557f57d982c33a0c9d02e83205903ba7777"),
        "tools/current_runtime/public_leaf_canonical_handle_v1/build.py": dict(
            bytes=18237, sha256="0802d0b58b2e85844a570bd727c8cb3900f32bc4e58c203f1994be5cc9ed154a"),
        "tools/current_runtime/public_leaf_canonical_handle_v1/build-edits.json": dict(
            bytes=75206, sha256="4e4e891345906c6c57a7ddc039a9ae619b29244d8278b6fb0d3b984b2c196253"),
        "tools/current_runtime/f32_factory_mode_transport_v1/build.py": dict(
            bytes=18269, sha256="0456ddba2cc56aaef71527f5fd422372520fa83137fd465b44e24bf426cbfd7a"),
        "reports/f32_factory_explicit_modes_v1/original2440.hepta": admission.PARENT_SOURCE,
        "reports/public_leaf_canonical_handle_v1/candidate2440.hepta": admission.CANONICAL_SOURCE,
    })
    for path, fact in fixed.items():
        audit.read(ROOT / path, fact)
    parent = audit.read(ROOT / "reports/f32_factory_explicit_modes_v1/original2440.hepta", admission.PARENT_SOURCE)
    candidate = audit.read(ROOT / "reports/public_leaf_canonical_handle_v1/candidate2440.hepta", admission.CANONICAL_SOURCE)
    complete, proof = paired.COMPOSER.compose(parent, "2440")
    need(complete == candidate and proof["source"] == admission.CANONICAL_SOURCE
         and proof["original_source"] == admission.PARENT_SOURCE
         and proof["functions"] == 2440 and proof["unchanged_function_count"] == 2439
         and proof["status"] == "SOURCE_ONLY_CANONICAL_LEAF_HANDLE_DERIVED"
         and len(proof["complete_leaf_dependencies"]) == 28
         and list(proof["complete_direct_callers"]) == ["u1524_rankn_leaf_command"]
         and proof["source_only"] is True and proof["native_executed"] is False
         and proof["runtime_qualified"] is False,
         "the entire sealed canonical2440 source and its original parent are reconstructed without qualification transfer")
    ledger = audit.json(ROOT / "tools/current_runtime/public_leaf_canonical_handle_v1/build-edits.json")
    old_build = audit.read(ROOT / ledger["original_path"], ledger["original"])
    new_build = audit.read(ROOT / ledger["current_path"], ledger["derived"])
    need(ledger["schema"] == "heptatorch.public-leaf-canonical-handle.cold-builder-source-inverse.v1"
         and ledger["original_text"].encode("ascii") == old_build
         and original.transform(old_build, ledger["edits"]) == new_build
         and ledger["cold_builds_per_side"] == 2
         and ledger["complete_objects_per_build"] == 44
         and ledger["native_compile_link_children_per_side"] == 90
         and ledger["compiler_or_linker_limits_changed"] is False,
         "all complete original cold-builder gates retained by whole source inverses")
    old_functions, _ = original.definitions(old_build)
    new_functions, _ = original.definitions(new_build)
    helper_names = dict(need="need", identity="identity", read="read", write_json="write_json",
                        save="main.save", bind="main.bind", execute="main.execute")
    need(set(ledger["complete_preserved_helpers"]) == set(helper_names),
         "all seven complete original top-level and nested cold helpers are present")
    for name, fact in ledger["complete_preserved_helpers"].items():
        qualified = helper_names[name]
        need(old_functions[qualified] == new_functions[qualified]
             and identity(new_functions[qualified]) == fact, "every complete original cold helper retained")
    return dict(complete_source_proof=proof, complete_cold_builder_inverse=ledger,
        actual_binding_CodeTypes=admission.binding_census(predicates),
        all_parent_and_candidate_source_bytes_read=True,
        native_compiler_or_application_executed=False), fixed


def check(inputs=None):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize, "unoptimized isolated host source guard")
    audit = original.Inputs(inputs)
    need({path.name for path in HERE.iterdir() if path.is_file()} == FILES,
         "all sixteen complete receiving-package files without an omitted source")
    for fact in ORIGINAL.values():
        audit.read(ROOT / fact["path"], fixed_fact(fact))
    parent = original.check(audit)
    need(parent["status"] == "PASS_COMPLETE_TYPED3104_INITIAL_PAGE_SOURCE_CONTROLS"
         and parent["cases"] == 3104 and parent["native_sessions_required"] == 194
         and parent["committed_backwards_required"] == 24832
         and parent["lifetime_phases_required"] == 49664
         and parent["unsupported_direct_sessions_required"] == 4
         and parent["unsupported_direct_refusals_required"] == 24
         and parent["resource_sessions_required"] == 12
         and parent["resource_allocation_failures_required"] == 96
         and parent["resource_backward_recoveries_required"] == 96
         and parent["six_original_stage_deadlines"] == STAGE_DEADLINES
         and parent["native_executed"] is parent["Torch_executed"] is False
         and parent["failure_reclassified"] is False,
         "the whole original initial-page source guard and every original numerical/control obligation rerun")
    ledger = audit.json(HERE / "receiving-edits.json")
    source_inverses = receiver_sources(audit, ledger)
    entries = {name: original.module(HERE / (name + ".py"),
                    "canonical_leaf2440_actual_" + name, audit,
                    ledger["sources"][name + ".py"]["current"])
               for name in ("native", "replay", "negative", "resources", "launch", "qualify")}
    program, predicates = entries["native"].program, entries["native"].program.predicates
    need(len(predicates.CODE_FIELDS) == 19
         and sorted(predicates.CODE_FIELDS) == parent["complete_CodeType_fields"],
         "all nineteen original immutable CodeType fields, lines and nested values remain explicit")
    census = program.predicate_census(program)
    entry_census = {name: predicates.assert_actual_module(value) for name, value in entries.items()}
    for name in ("replay", "negative", "resources", "qualify"):
        other = entries[name].program
        need(other.predicate_census(other) == census, "all actual receiving entries share the same full source/code graph")
    guard = actual_guard(predicates, audit)
    old_check = original.module(original.OLD_NATIVE / "native_check.py",
        "canonical_leaf2440_complete_original_native_control_source", audit, original.OLD_CHECK)
    controls = current_code_controls(old_check, program, audit)
    constants, stability = predicates.code_constant_controls(), predicates.code_reference_stability()
    need(constants == parent["complete_CodeType_constant_controls"]
         and stability == parent["complete_CodeType_reference_stability"],
         "all original typed constants and retained-reference CodeType controls remain exact")

    original_owner = original.module(ROOT / original.ORIGINAL["base_observer.py"]["path"],
        "canonical_leaf2440_original_owner_reader", audit,
        fixed_fact(original.ORIGINAL["base_observer.py"]))
    current_owner = program.observer.old
    need(Path(current_owner.__file__).resolve(strict=True) == HERE / "base_observer.py"
         and program.observer.Memory.descriptor_pages is current_owner.Memory.descriptor_pages,
         "the actual numeric graph inherits the exact whole corrected initial-page reader")
    page_controls = original.method_controls(original_owner, current_owner, predicates)
    need(page_controls["controls"] == 25
         and page_controls["only_changed_outcomes"] == ["next1-absent-pair"],
         "all original25 ordinary method controls are rerun against the actual receiving reader")

    source_proof, fixed = source_and_builder(audit, program.admission, predicates)
    paths = [Path("/ordinary-source-plan") / name for name in ("binary", "candidate", "reference", "output")]
    plan = entries["launch"].stages(*paths)
    need([row[0] for row in plan] == STAGE_NAMES
         and [row[3] for row in plan] == STAGE_DEADLINES
         and json.loads(canonical(plan)) == parent["whole_stage_plan"],
         "all six original stage argv functions and deadlines remain exactly unchanged")
    entries["launch"].fix_source.directory_contract(audit.read(HERE / "launch.py"))
    recipes = program.fixtures.cases()
    negative, resources = entries["negative"], entries["resources"]
    refusals, limited = negative.population(), resources.resource_population()
    execute, resource_derivation = resources.execution_derivation()
    memory, refusal_derivation = negative.refusal_memory()
    need(len(recipes) == 3104 and program.fixtures.digest(recipes) == parent["population_sha256"]
         and program.fixtures.coverage(recipes) == parent["coverage"]
         and refusals == parent["complete_refusal_population"]
         and limited == parent["complete_resource_population"]
         and [resources.LOW, resources.HIGH] == parent["original_resource_limits"] == [20 << 20, 128 << 20]
         and resources.giant_operand() == parent["original_allocation_failure_operand"],
         "every original recipe, both raw16 dtypes, refusal case, resource operand and limit retained")
    need(resource_derivation["explicit_call_replacements"] == 4
         and resource_derivation["complete_original_function_inverse"] is True
         and resource_derivation["all_original_math_Owner_lifecycle_refusal_predicates_unchanged"] is True
         and refusal_derivation["explicit_domain_replacements"] == 1
         and refusal_derivation["complete_original_inverse"] is True
         and predicates.code_identity(execute.__code__) == resource_derivation["entire_actual_CodeType"]
         and predicates.code_identity(memory.validate_descriptor.__code__) == refusal_derivation["actual_CodeType"],
         "both whole original derived auxiliary functions retain every actual numerical and physical predicate")
    wire_source = program.admission.leaf_wire_abi(audit)
    wire = old_check.wire_abi(program, wire_source)
    need(wire == parent["actual_wire"] and wire_source == parent["actual_leaf_wire_source"],
         "all original current request bytes and literal leaf202 ABI remain unchanged")
    producers = program.admission.source_inventory(audit)
    need(set(parent["complete_producers"]) <= set(producers)
         and {(HERE / name).relative_to(ROOT).as_posix() for name in FILES} <= set(producers),
         "every original producer remains in the complete expanded receiving source inventory")
    pins = {(HERE / name).relative_to(ROOT).as_posix(): identity(audit.read(HERE / name))
            for name in sorted(FILES - {"workflow-edits.json"})}
    pins.update(fixed)
    workflow = whole_workflow(audit, dict(sorted(pins.items())))
    need(program.predicate_census(program) == census
         and {name: predicates.assert_actual_module(value) for name, value in entries.items()} == entry_census
         and actual_guard(predicates, audit) == guard
         and program.admission.source_inventory(audit) == producers,
         "every actual source, complete CodeType and producer remains unchanged after all controls")
    complete = audit.recheck()
    result = dict(schema="heptatorch.typed3104.canonical-leaf2440.source.v1",
        status="PASS_COMPLETE_TYPED3104_CANONICAL_LEAF2440_RECEIVING_SOURCE_CONTROLS",
        original_failed_run=49804650246, original_diagnostic_run=49854344872,
        original_failure_reclassified=False, saved_diagnostic_replayed_here=False,
        native_HIA_changed=True, sole_changed_native_function="u1524_rankn_leaf_enable",
        complete_original_initial_page_source=parent,
        complete_original_initial_page_guard_CodeTypes=predicates.assert_actual_module(original),
        source_inverses=source_inverses, complete_canonical_source_and_builder=source_proof,
        actual_predicates=census, actual_entry_predicates=entry_census,
        actual_receiving_guard_CodeTypes=guard, complete_CodeType_fields=sorted(predicates.CODE_FIELDS),
        complete_current_CodeType_controls=controls,
        complete_CodeType_constant_controls=constants, complete_CodeType_reference_stability=stability,
        ordinary_method_input_controls=page_controls,
        whole_workflow_inverse=workflow, whole_stage_plan=plan,
        six_original_stage_deadlines=STAGE_DEADLINES,
        cases=3104, population_sha256=program.fixtures.digest(recipes), coverage=program.fixtures.coverage(recipes),
        native_sessions_required=194, committed_backwards_required=24832, lifetime_phases_required=49664,
        original_root_requires_grad_return_equality_unchanged=True,
        complete_refusal_population=refusals, unsupported_direct_sessions_required=4,
        unsupported_direct_refusals_required=24, complete_resource_population=limited,
        resource_sessions_required=12, original_resource_limits=[resources.LOW, resources.HIGH],
        resource_allocation_failures_required=96, resource_backward_recoveries_required=96,
        complete_resource_execute_derivation=resource_derivation,
        complete_unsupported_refusal_decoder=refusal_derivation,
        original_allocation_failure_operand=resources.giant_operand(),
        actual_wire=wire, actual_leaf_wire_source=wire_source,
        complete_producers=producers, complete_inputs=complete,
        native_executed=False, Torch_executed=False, native_qualification_transferred=False,
        full_pytorch_rewrite_complete=False, public_qualification="HOLD")
    return json.loads(canonical(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(canonical({name: result[name] for name in
        ("status", "cases", "native_sessions_required", "committed_backwards_required",
         "lifetime_phases_required", "native_HIA_changed", "native_executed", "Torch_executed")}))


if __name__ == "__main__":
    main()
