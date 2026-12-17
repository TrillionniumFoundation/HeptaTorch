#!/usr/bin/env python3
"""Replay both complete original typed3104 guards and admit the explicit positive-depth64 receiver."""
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
OLD = HERE.parent / "typed_triangle_canonical_leaf2440_v1"
ORIGINAL = {
    "base_observer.py": {
        "path": "tests/typed_triangle_canonical_leaf2440_v1/base_observer.py",
        "bytes": 13535,
        "sha256": "012a92edd3a8ef9b3a0b020bbe468707235b724162101e769f0ff57d7a08ff17"
    },
    "launch.py": {
        "path": "tests/typed_triangle_canonical_leaf2440_v1/launch.py",
        "bytes": 7992,
        "sha256": "8337514fe994ffad27d2def4766c01287097a07d48ba44cd95259313c8c375c7"
    },
    "native_admission.py": {
        "path": "tests/typed_triangle_canonical_leaf2440_v1/native_admission.py",
        "bytes": 21124,
        "sha256": "c4aa615b77dcdb12194ed2ff47b306cf4f607798cb1e416672404a03b117bf72"
    },
    "native-source-edits.json": {
        "path": "tests/typed_triangle_canonical_leaf2440_v1/native-source-edits.json",
        "bytes": 224072,
        "sha256": "b16227597750b130ca3ed0fb8e939ad631f1103ec09aad004dfe7ea4df070b3c"
    },
    "native.py": {
        "path": "tests/typed_triangle_canonical_leaf2440_v1/native.py",
        "bytes": 11399,
        "sha256": "3db3665c5c5437944ef6cb76758adae560cc187ce44af77e42fa29c1a6bedc1e"
    },
    "negative.py": {
        "path": "tests/typed_triangle_canonical_leaf2440_v1/negative.py",
        "bytes": 19182,
        "sha256": "00ac865a1f70f251589a278a18bb2436c92b82ed181b2aad8052c29e10dda494"
    },
    "observer.py": {
        "path": "tests/typed_triangle_canonical_leaf2440_v1/observer.py",
        "bytes": 24104,
        "sha256": "9eb4df3f74d9eb38e237d8af7e1ad5dbc8d44d66fee45a46624177abb839ec13"
    },
    "predicates.py": {
        "path": "tests/typed_triangle_canonical_leaf2440_v1/predicates.py",
        "bytes": 10041,
        "sha256": "61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2"
    },
    "program.py": {
        "path": "tests/typed_triangle_canonical_leaf2440_v1/program.py",
        "bytes": 35912,
        "sha256": "531930918b4f48091d3eb7a9d194b6ba772e2914e3da039ceaeaba46cf633e25"
    },
    "qualify.py": {
        "path": "tests/typed_triangle_canonical_leaf2440_v1/qualify.py",
        "bytes": 22560,
        "sha256": "abd2e163294e7fe415269a8dc463f4032bb119b7d8b4187ac054584ae6b3dccd"
    },
    "README.md": {
        "path": "tests/typed_triangle_canonical_leaf2440_v1/README.md",
        "bytes": 10088,
        "sha256": "8049d3ebc2321631d6dae1cef60c941d05c9799dbf568baf84cfb5030e6cf171"
    },
    "replay.py": {
        "path": "tests/typed_triangle_canonical_leaf2440_v1/replay.py",
        "bytes": 11360,
        "sha256": "efdd86e3672ca6613e2897caa7b99da2d64cbefb38e7d1288bfc6346cbbc548a"
    },
    "resources.py": {
        "path": "tests/typed_triangle_canonical_leaf2440_v1/resources.py",
        "bytes": 21917,
        "sha256": "d9d174ba9e894707a98e6cb91887142312fd399487587e59ba02f6103744c984"
    },
    "source.py": {
        "path": "tests/typed_triangle_canonical_leaf2440_v1/source.py",
        "bytes": 29886,
        "sha256": "e1d866806d5e967abf196561abd70571f2255a692a83aff617fd66c5f3c1fc26"
    },
    "workflow-edits.json": {
        "path": "tests/typed_triangle_canonical_leaf2440_v1/workflow-edits.json",
        "bytes": 269476,
        "sha256": "5c7fc2e071983e6b2a34c5595c1f5f7c5c2f7c5b60a22b487e38cfa06c4a03ea"
    },
    "receiving-edits.json": {
        "path": "tests/typed_triangle_canonical_leaf2440_v1/receiving-edits.json",
        "bytes": 506924,
        "sha256": "86fcf107fa162d7de7541992190f794050099d6be7058376cc43813c5642d2e7"
    }
}
FILES = {*ORIGINAL, "scope-receiving-edits.json"}
DERIVED = set(ORIGINAL) - {"source.py", "workflow-edits.json", "README.md"}
CHANGED_FUNCTIONS = {
    "native_admission.py": {"producer_paths", "source_inventory", "source_abi", "bind", "binding_census"},
    "launch.py": {"main"},
    "qualify.py": {"main"},
}
ADDED_FUNCTIONS = {"native_admission.py": {"original_canonical_admission"}}
WORKFLOW = ".github/workflows/hia-typed-triangle-scoped-positive64.yml"
OLD_WORKFLOW = {
    "path": ".github/workflows/hia-typed-triangle-canonical-leaf2440.yml",
    "bytes": 80896,
    "sha256": "4bad335793072513fe48a3b609c40269c485e2a8fa28f6bf0965213ce539fa2d"
}
OLD_TEMP = "hia-typed-triangle-canonical-leaf2440"
TEMP = "hia-typed-triangle-scoped-positive64"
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
    raise ValueError("whole original canonical2440 source guard")
_spec = importlib.util.spec_from_file_location("scope64_original_canonical2440_source", _path)
parent_guard = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), parent_guard.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("original canonical source guard changed during load")
original = parent_guard.original
need, identity, canonical = original.need, original.identity, original.canonical


def fixed_fact(value):
    return {key: value[key] for key in ("bytes", "sha256")}


def receiver_sources(audit, ledger):
    need(ledger["schema"] == "heptatorch.typed3104.scoped-positive64.receiving-edits.v1"
         and ledger["original_head"] == "21f1ed9f97875f143e8fb907e6ae5ebcd0b4657d"
         and ledger["original_directory"] == OLD.relative_to(ROOT).as_posix()
         and ledger["current_directory"] == HERE.relative_to(ROOT).as_posix()
         and set(ledger["sources"]) == DERIVED
         and set(ledger["authored"]) == {"source.py", "README.md"}
         and ledger["native_HIA_changed"] is True
         and ledger["original_failed_run"] == 49912204253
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
                 "every complete original callable retained and only the explicit parent admission added")
            changed = {key for key in old_functions if old_functions[key] != new_functions[key]}
            need(changed == CHANGED_FUNCTIONS.get(name, set()),
                 "only receiving/custody metadata definitions change: " + name)
            need(all(new_classes[key] == value for key, value in old_classes.items()),
                 "every complete original class remains byte-identical")
            compile(after, str(HERE / name), "exec", dont_inherit=True, optimize=0)
            preserved = {key: identity(value) for key, value in old_functions.items() if key not in changed}
        else:
            need(name in {"native-source-edits.json", "receiving-edits.json"} and before == after,
                 "the copied historical ledger remains a frozen original, not the receiving derivation")
            changed, preserved = set(), {}
        result[name] = dict(original=fact, current=dict(path=record["current_path"], **identity(after)),
            explicit_edits=len(record["edits"]), whole_forward=True, whole_position_inverse=True,
            whole_global_inverse=True, changed_definitions=sorted(changed),
            preserved_complete_definitions=preserved)
    for name, fact in ledger["authored"].items():
        audit.read(HERE / name, fact)
    guard_record = ledger["guard_source_derivation"]
    before = audit.read(OLD / "source.py", fixed_fact(ORIGINAL["source.py"]))
    after = audit.read(HERE / "source.py", ledger["authored"]["source.py"])
    need(guard_record["original_text"].encode("ascii") == before
         and guard_record["original"] == identity(before) and guard_record["current"] == identity(after)
         and original.transform(before, guard_record["edits"]) == after,
         "whole current source guard forward and both complete inverses")
    before_functions, _ = original.definitions(before)
    after_functions, _ = original.definitions(after)
    for name, fact in guard_record["preserved_complete_definitions"].items():
        need(before_functions[name] == after_functions[name]
             and identity(before_functions[name]) == fact,
             "entire original current-guard helper remains unchanged")
    result["source.py"] = dict(original=guard_record["original"], current=guard_record["current"],
        explicit_edits=len(guard_record["edits"]), whole_forward=True, whole_position_inverse=True,
        whole_global_inverse=True, preserved_complete_definitions=guard_record["preserved_complete_definitions"])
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
    need(ledger["schema"] == "heptatorch.typed3104.scoped-positive64.workflow-edits.v1"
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
    need(len(old_steps) == len(new_steps) == 23,
         "all complete original23 stages retained with the current receiving guard and four cold images")
    preserved = {}
    for name in PRESERVED_STEPS:
        need(temp_step(old_steps[name]) == new_steps[name],
             "entire original source/reference/private/bootstrap gate retained with only its temporary root changed")
        preserved[name] = identity(new_steps[name])
    marker = b"scope_receiving_pins = json.loads(r'''"
    need(after.count(marker) == 1, "one complete actual workflow receiving pin map")
    start = after.index(marker) + len(marker)
    end = after.index(b"''')", start)
    need(json.loads(after[start:end]) == pins, "every actual workflow source byte/hash pin matches the live guard")
    return dict(original=ledger["original"], current=ledger["current"],
        whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
        complete_preserved_steps=preserved, complete_source_pins=pins,
        original_steps=23, current_steps=23, six_original_stage_deadlines=STAGE_DEADLINES,
        four_actual_cold_images_required=True, job_timeout_minutes=360)


def source_and_builder(audit, admission, predicates):
    original_source, fixed = parent_guard.source_and_builder(
        audit, admission.original_canonical_admission(), predicates)
    paired = admission.current_binding()
    fixed = dict(fixed)
    fixed.update(paired.BUILDER.PINS)
    fixed.update({
        "tests/scoped_view_positive_depth64_v1/admission.py": {
            "bytes": 24397,
            "sha256": "f12336ea6f2883832e45b6647f3d96455e1730aad306d7ceb3290d3d6e36d6e0"
        },
        "tests/scoped_view_positive_depth64_v1/admission-edits.json": {
            "bytes": 31072,
            "sha256": "fe34f1023f4da772000487f127d9669b212ead503874cd338afdfd5829c8f888"
        },
        "tools/current_runtime/scoped_view_positive_depth64_v1/build.py": {
            "bytes": 19046,
            "sha256": "fe58a2b8afbed525657788e2533de43081c6c3a00c0748446ddacaf7cee72ac8"
        },
        "tools/current_runtime/scoped_view_positive_depth64_v1/build-edits.json": {
            "bytes": 35550,
            "sha256": "5ded7b537ca8ea99fbf0f65c546dce7ce76397a5d9f043cc29f3777db9a8f404"
        },
        "tools/current_runtime/scoped_view_positive_depth64_v1/constructor-edits.json": {
            "bytes": 26448,
            "sha256": "cc54aee6c063dc94d048c47e62cf502cb5731054a093ab47c6e284c2d083b355"
        }
    })
    for path, fact in fixed.items():
        audit.read(ROOT / path, fact)
    canonical_parent = paired.canonical_parent_source(audit)
    parent = audit.read(ROOT / "reports/public_leaf_canonical_handle_v1/candidate2440.hepta", admission.PARENT_SOURCE)
    candidate = audit.read(ROOT / "reports/scoped_view_positive_depth64_v1/candidate2440.hepta", admission.CANDIDATE_SOURCE)
    complete, proof = paired.COMPOSER.compose(parent, "2440")
    need(complete == candidate and proof["source"] == admission.CANDIDATE_SOURCE
         and proof["original_source"] == admission.PARENT_SOURCE
         and proof["functions"] == 2440 and proof["unchanged_function_count"] == 2435
         and proof["schema"] == "heptatorch.scoped-view-positive-depth64.source-admission.v1"
         and proof["status"] == "SOURCE_ONLY_SCOPED_POSITIVE_DEPTH64_DERIVED"
         and len(proof["local_edits"]) == len(proof["whole_source_edits"]) == 5
         and len(proof["complete_scope_dependencies"]) == 225
         and len(proof["complete_reverse_callers"]) == 500
         and proof["source_only"] is True and proof["native_executed"] is False
         and proof["runtime_qualified"] is False
         and proof["legacy218_depth8_unchanged"] is True
         and proof["original_empty_scoped_view_refusal_preserved"] is True
         and proof["complete_original3104_inputs_unchanged"] is True
         and proof["old88_parent_depth9_refusals_preserved"] is True
         and proof["old88_depth9_refusals_apply_to_successor"] is False,
         "entire explicit scope64 source follows five full native inverses without transferring any old qualification")
    inverses = {}
    for name, schema, expected_definitions in (
            ("tools/current_runtime/scoped_view_positive_depth64_v1/build-edits.json",
             "heptatorch.scoped-view-positive-depth64.cold-builder-inverse.v1", 7),
            ("tests/scoped_view_positive_depth64_v1/admission-edits.json",
             "heptatorch.scoped-view-positive-depth64.paired-admission-inverse.v1", 3),
            ("tools/current_runtime/scoped_view_positive_depth64_v1/constructor-edits.json",
             "heptatorch.scoped-view-positive-depth64.constructor-inverse.v1", 8)):
        ledger = json.loads(audit.read(ROOT / name, fixed[name]))
        before = audit.read(ROOT / ledger["original_path"], ledger["original"])
        after = audit.read(ROOT / ledger["path"], ledger["current"])
        need(ledger["schema"] == schema and ledger["original_text"].encode("ascii") == before
             and original.transform(before, ledger["edits"]) == after,
             "entire original constructor, native cold process and pure reader inverses")
        old_functions, _ = original.definitions(before)
        new_functions, _ = original.definitions(after)
        retained = ledger["preserved_complete_definitions"]
        need(len(retained) == expected_definitions, "all declared complete original helper definitions")
        for function, fact in retained.items():
            need(old_functions[function] == new_functions[function]
                 and identity(new_functions[function]) == fact,
                 "entire original native/cold/reader helper body is unchanged")
        inverses[name] = ledger
    return dict(complete_original_canonical_source_and_builder=original_source,
        complete_canonical_parent_source=canonical_parent, complete_source_proof=proof,
        complete_constructor_build_and_admission_inverses=inverses,
        actual_binding_CodeTypes=admission.binding_census(predicates),
        all_parent_and_candidate_source_bytes_read=True,
        original_parent88_scope_not_reclassified=True,
        native_compiler_or_application_executed=False), fixed


def check(inputs=None):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize, "unoptimized isolated host source guard")
    audit = original.Inputs(inputs)
    need({path.name for path in HERE.iterdir() if path.is_file()} == FILES,
         "all seventeen complete receiving-package files without an omitted source")
    for fact in ORIGINAL.values():
        audit.read(ROOT / fact["path"], fixed_fact(fact))
    parent = parent_guard.check(audit)
    need(parent["status"] == "PASS_COMPLETE_TYPED3104_CANONICAL_LEAF2440_RECEIVING_SOURCE_CONTROLS"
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
         and parent["original_failure_reclassified"] is False,
         "both whole original canonical and initial-page source guards and every numerical/control obligation rerun")
    ledger = audit.json(HERE / "scope-receiving-edits.json")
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
    result = dict(schema="heptatorch.typed3104.scoped-positive64.source.v1",
        status="PASS_COMPLETE_TYPED3104_SCOPED_POSITIVE64_RECEIVING_SOURCE_CONTROLS",
        original_failed_run=49804650246, original_diagnostic_run=49854344872,
        original_failure_reclassified=False, saved_diagnostic_replayed_here=False,
        native_HIA_changed=True,
        changed_native_functions=["cross217220_canonical", "cross217220_view_meta",
            "cross217220_attach217", "cross217220_create220", "cross217220_gradient_canonical"],
        complete_original_canonical_source=parent,
        complete_original_canonical_guard_CodeTypes=predicates.assert_actual_module(parent_guard),
        complete_original_initial_page_source=parent["complete_original_initial_page_source"],
        complete_original_initial_page_guard_CodeTypes=predicates.assert_actual_module(original),
        scope_failed_run=49912204253, scope_failure_reclassified=False,
        original_canonical_leaf_return_and_legacy218_unchanged=True,
        scoped_positive_depth64_boundary_qualification_transferred=False,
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
