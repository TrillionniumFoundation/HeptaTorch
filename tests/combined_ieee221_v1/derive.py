#!/usr/bin/env python3
"""Reconstruct exact current-domain148 sources and every immutable original source."""
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
SUPPORT_SHA = "dc49dcdd092f1a749c9f7a31ebb3bd6fd5f58295415432df792b220210d567c0"
LEDGER_SHA = "26d91edbaa7f3fa64116785685656854b64279ce57b2b47bec2aed11162eba88"


def helper():
    path = HERE / "support.py"
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SUPPORT_SHA, "complete current source authority"
    spec = importlib.util.spec_from_file_location("ieee221_whole_source_support", path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def function(raw, name):
    tree = ast.parse(raw)
    matches = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
               and node.name == name]
    assert len(matches) == 1 and not matches[0].decorator_list, "one entire undecorated original function"
    node = matches[0]
    return b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])


def source_module(raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(HERE / (name + ".py"))
    exec(compile(raw, result.__file__, "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def code_identity(code):
    def constant(value):
        return ("code", code_identity(value)) if isinstance(value, types.CodeType) else ("value", value)
    return (code.co_code, tuple(constant(x) for x in code.co_consts), code.co_names,
            code.co_varnames, code.co_argcount, code.co_posonlyargcount, code.co_kwonlyargcount,
            code.co_nlocals, code.co_stacksize, code.co_flags, code.co_freevars, code.co_cellvars,
            code.co_exceptiontable)


def inspect_population(originals, derived, ieee_raw):
    h = helper()
    frozen = source_module(originals["cases.py"], "frozen_ieee221_cases")
    current = source_module(derived["cases.py"], "current_ieee221_cases")
    ieee = source_module(ieee_raw, "frozen_ieee221_scenarios")
    old_rows, rows = frozen.rows(), current.rows()
    h.need(len(rows) == len(old_rows) == 148 and tuple(i for values in ieee.MIGRATIONS[221].values()
           for i in values) == h.MIGRATIONS, "complete historical221 migration mapping")
    changed = []
    details = []
    for old, new in zip(old_rows, rows):
        expected = copy.deepcopy(old)
        if old["index"] in h.MIGRATIONS:
            expected["implementation_domain"] = "supported"
            changed.append(old["index"])
            scenarios = [item for item in ieee.rows() if item["opcode"] == 221
                         and item.get("legacy_index") == old["index"]]
            h.need(len(scenarios) == 1, "one existing named IEEE migration")
            fixture = ieee.fixture(scenarios[0])
            def geometry(desc):
                return dict(shape=desc["shape"], strides=desc["strides"],
                            offset=desc["storage_offset_elements"])
            h.need(scenarios[0]["dtype"] == old["base"]["dtype"]
                and all(fixture["base"][k] == v for k, v in geometry(old["base"]).items())
                and ieee.packed(fixture["base"]["words"]).hex() == old["base"]["physical_hex"]
                and len(fixture["views"]) == len(old["views"])
                and all(all(a[k] == v for k, v in geometry(b).items())
                        for a, b in zip(fixture["views"], old["views"]))
                and all(fixture["seeds"][0][k] == v for k, v in geometry(old["seed"]).items())
                and ieee.packed(fixture["seeds"][0]["words"]).hex() == old["seed"]["physical_hex"],
                "entire original migration recipe equals its historical IEEE52 fixture")
            h.need(current.plan(new) == frozen.plan(expected)
                   and sum(action == "backward" for action, _ in current.plan(new)) == 5
                   and not new["clear_grad"] and not new["base_first"],
                   "each new successor uses the whole original five-backward lifecycle")
            details.append(dict(index=old["index"], name=old["name"], dtype=old["base"]["dtype"],
                original_domain=old["implementation_domain"], current_domain=new["implementation_domain"],
                original_refusal=old["refusal"], exact_frozen_ieee_fixture=scenarios[0]["name"],
                current_plan=current.plan(new), original_plan=frozen.plan(old)))
        else:
            h.need(new == old and current.plan(new) == frozen.plan(old),
                   "all144 unaffected complete recipes and ordered plans unchanged")
        h.need(new == expected, "only one explicit admission label changes at four exact indices")
    h.need(tuple(changed) == h.MIGRATIONS
           and sum(row["implementation_domain"] == "supported" for row in rows) == 136
           and sum(row["implementation_domain"] == "unsupported" for row in rows) == 12,
           "whole148 current denominator with136 admitted and12 unchanged refusals")
    h.need(originals["recipes.jsonl"] == b"".join(frozen.canonical(row)+b"\n" for row in old_rows)
           and derived["recipes.jsonl"] == b"".join(current.canonical(row)+b"\n" for row in rows),
           "complete raw original/current recipes, including all integer precision")
    h.need(sum(sum(action == "backward" for action, _ in current.plan(row))
               for row in rows) == h.EXPECTED_COUNTS["backwards"], "all726 planned real backward calls")
    return dict(cases=148, unchanged_complete_recipes_and_plans=144,
        original_admitted=132, current_admitted=136, current_domain_refusals=12,
        changed_admission_indices=changed, preserved_physical_geometry_and_input_bytes=True,
        migration_details=details)


def inspect_model(originals, derived, ieee_raw):
    h = helper()
    old, new = originals["model.py"], derived["model.py"]
    proofs = {}
    for name in ("decode", "encode", "add", "scatter", "input_images", "snapshot", "grad_snapshot",
                 "relation_map", "compare_images", "contiguous", "coordinates"):
        before, after = function(old, name), function(new, name)
        h.need(before == after, "whole original finite model and snapshot function unchanged: " + name)
        proofs[name] = dict(original=h.identity(before), current=h.identity(after), unchanged=True)
    legacy = function(new, "legacy_validate_record")
    before = function(old, "validate_record")
    h.need(legacy.replace(b"def legacy_validate_record(", b"def validate_record(", 1) == before,
           "whole original144 reference/IEEE/lifecycle validator has only its declaration renamed")
    successor, successor_inverse = h.derive(before, [
        ("def validate_record(", "def ieee221_validate_record(", 1),
        ("contribution=scatter(spec);", "contribution=ieee221_scatter(spec);", 1),
        ('words[active]=[add(a,b,dtype)for a,b in zip(words[active],contribution)]',
         'words[active]=[ieee221_add(a,b,dtype,i,len(words[active]))for i,(a,b)in enumerate(zip(words[active],contribution))]', 1)])
    h.need(function(new, "ieee221_validate_record") == successor,
           "all original full17, gradient, version, graph and weak-lifetime predicates in each successor")
    scatter, scatter_inverse = h.derive(function(old, "scatter"), [
        ("def scatter(", "def ieee221_scatter(", 1),
        ('for word in contribution:decode(word,base["dtype"])',
         'for word in contribution:need(type(word)is int and 0<=word<=65535,"one complete admitted IEEE raw16 seed word")', 1)])
    h.need(function(new, "ieee221_scatter") == scatter,
           "whole original parent-to-child interval/geometry scatter with explicit full raw16 domain")
    for old_name, new_name in (("is_nan", "ieee221_is_nan"), ("add", "ieee221_add")):
        original = function(ieee_raw, old_name)
        edits = [("def "+old_name+"(", "def "+new_name+"(", 1)]
        if old_name == "add":
            edits.append(("is_nan(", "ieee221_is_nan(", 3))
        candidate, inverse = h.derive(original, edits)
        h.need(function(new, new_name) == candidate,
               "entire frozen IEEE52 arithmetic including vector-prefix/scalar-tail NaN rules")
        proofs[new_name] = inverse
    saved = {name: sys.modules.get(name) for name in ("cases", "support")}
    try:
        old_cases = source_module(originals["cases.py"], "frozen_ieee221_cases_for_model")
        current_cases = source_module(derived["cases.py"], "current_ieee221_cases_for_model")
        support = source_module(originals["support.py"], "fixed_ieee221_support")
        sys.modules["support"] = support
        sys.modules["cases"] = old_cases
        old_model = source_module(old, "complete_old_ieee221_model")
        sys.modules["cases"] = current_cases
        current_model = source_module(new, "complete_current_ieee221_model")
        h.need(code_identity(old_model.validate_record.__code__) ==
               code_identity(current_model.legacy_validate_record.__code__),
               "complete nested CodeType identity of the unaffected original lifecycle validator")
        for row in old_cases.rows():
            if row["implementation_domain"] == "supported":
                h.need(old_model.scatter(row) == current_model.scatter(row),
                       "all132 original finite integer scatters unchanged")
        for index in h.MIGRATIONS:
            current = current_cases.rows()[index]
            result = current_model.ieee221_scatter(current)
            h.need(len(result) == current["base"]["storage_elements"],
                   "complete new IEEE scatter extent is the original leaf extent")
    finally:
        for name, value in saved.items():
            if value is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = value
    proofs.update(legacy_validate_record=dict(original=h.identity(before), current=h.identity(legacy),
        complete_declaration_only_inverse=True, complete_CodeType_except_name_and_location_identical=True),
        ieee221_validate_record=successor_inverse, ieee221_scatter=scatter_inverse)
    return proofs


def derive_sources(inputs=None):
    h = helper()
    lock, originals = h.original_sources(inputs)
    ledger_raw = h.read(HERE / "source-edits.json")
    h.need(h.identity(ledger_raw)["sha256"] == LEDGER_SHA, "complete explicit current-domain edit ledger")
    ledger = json.loads(ledger_raw)
    h.need(ledger["original_files"] == lock["files"] and ledger["original_commit"] == lock["source_commit"]
           and tuple(ledger["migration_indices"]) == h.MIGRATIONS
           and (ledger["current_cases"], ledger["current_supported"], ledger["current_refusals"]) == (148,136,12),
           "all original19 identities and explicit current-domain denominator")
    external = {}
    for key in ("historical_ieee_scenarios", "complete_current_bridge"):
        item = ledger[key]
        path = h.ROOT / item["path"]
        raw = inputs.read(path, dict(sha256=item["sha256"])) if inputs is not None else h.read(path)
        h.need(h.identity(raw)["sha256"] == item["sha256"], "whole unchanged external producer")
        external[key] = raw
    derived, inverses = {}, {}
    for name, raw in originals.items():
        edits = [(row["before"],row["after"],row["count"]) for row in ledger["edits"].get(name,[])]
        candidate, proof = h.derive(raw, edits)
        h.need(h.identity(candidate) == ledger["expected_derived"][name],
               "entire explicitly derived current producer: " + name)
        if name.endswith(".py"):
            compile(candidate, name, "exec", dont_inherit=True, optimize=0)
        derived[name] = candidate
        inverses[name] = proof
    h.need(set(derived) == set(originals) == set(ledger["expected_derived"]) and len(derived) == 19,
           "whole original and current producer population")
    h.need(derived["build_binding.py"] == external["complete_current_bridge"],
           "exact existing complete2345 source and both-cold build bridge")
    protected = ("gate.py", "gradient_observer.py", "observer221.py", "reference.py",
                 "snapshot.py", "collect.py", "support.py", "run_original136.py", "README.md")
    h.need(all(derived[name] == originals[name] for name in protected),
           "entire original physical native gate, reference, collector and Owner observers unchanged")
    population = inspect_population(originals, derived, external["historical_ieee_scenarios"])
    model = inspect_model(originals, derived, external["historical_ieee_scenarios"])
    additions = {"backwards":20,"late_rollbacks":20,"private_leaf_backwards":4,
                 "private_chain_backwards":4,"gradients_created":4,"domain_refusals":-4,"tensors_retired":4}
    h.need({name:value+additions.get(name,0) for name,value in lock["expected_static_counts"].items()}
           == h.EXPECTED_COUNTS, "exact current counts derived from the entire frozen original denominator")
    report = dict(schema="heptatorch.current-ieee221.complete-source-admission.v1",
        status="PASS_CURRENT_IEEE221_COMPLETE_SOURCE_INVERSES_ONLY",
        original_source_commit=lock["source_commit"], original_files=lock["files"],
        derived_files={name:h.identity(raw) for name,raw in sorted(derived.items())},
        whole_source_inverses=inverses, protected_complete_files=list(protected),
        population=population, model_function_inverses=model,
        current_expected_static_counts=h.EXPECTED_COUNTS, complete_original_refusal_history_preserved=True,
        original_all148_pass_inferred=False, native_executed=False, actual_Torch_executed=False,
        current_numerical_qualified=False, full_pytorch_rewrite_complete=False)
    staged = dict(derived)
    staged.update({"frozen/original-"+name:raw for name,raw in originals.items()})
    h.need(len(staged) == 38, "all19 current and all19 frozen original producers")
    return staged, report
