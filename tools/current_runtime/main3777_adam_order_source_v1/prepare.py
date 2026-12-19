"""Compose and admit the fixed two-body Adam/AMSGrad successor of main3777.
The original ancestor producer, focused patch checker, and portable checker remain
unchanged. This module executes source checks only; it starts no native process.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT_NS = "tools/current_runtime/main3777_streamed_linker_source_v1"
PARENT_PREPARE = {"bytes":18924,"sha256":"38f8b7cd3323f17aa2b563ae6b02d479c74256076b29b13f7ee4aa75130e1e7c"}
PARENT_LOCK = {"bytes":27255,"sha256":"171e4ed0ff5b2995ac8d07f2ea987d8ddde135ccf42138c7275d8182fd99ff94"}
CONTRACT = {"bytes":78962,"sha256":"28d398cd68f14fd7072acc6cd6cd5a0787746084f51038ce7293c7fa1ed22d54"}
INDEX = {"bytes":2384,"sha256":"b7911264c19b85c72bf5f82d587370eda34216a2352fa6e8cbd2a4d944d3ad40"}
SOURCE = {"bytes":12195074,"sha256":"c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53"}
PARENT_SOURCE = {"bytes":12194906,"sha256":"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"}
NAMES = ("owned_adam_element", "owned_amsgrad_element4")


def need(value, message):
    if not value:
        raise ValueError("main3777 Adam order source preparation: " + message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def stable(path):
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical nonsymlink input " + str(path))
    before = path.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "regular single-link input " + str(path))
    raw = path.read_bytes()
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and len(raw) == before.st_size, "whole stable input " + str(path))
    return raw


def bootstrap():
    path = ROOT / PARENT_NS / "prepare.py"
    raw = stable(path)
    need(identity(raw) == PARENT_PREPARE, "complete immutable ancestor producer")
    parent = types.ModuleType("main3777_adam_order_original_prepare")
    parent.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), parent.__dict__)
    need(stable(path) == raw, "original producer unchanged during import")
    return parent


def checked_parent(ancestor, parent, contract):
    raw = stable(ancestor / "aggregate.hepta")
    owner = stable(ancestor / "owners.hepta")
    admission_raw = stable(ancestor / "source-admission.json")
    composition_raw = stable(ancestor / "composition.json")
    admission, composition = parent.decode(admission_raw), parent.decode(composition_raw)
    need(identity(raw) == PARENT_SOURCE and identity(owner) == contract["Owner_source"],
         "complete fresh ancestor source and Owner")
    need(admission["status"] == "PASS_COMPLETE_MAIN3777_LITERAL_SOURCE_ADMISSION_ONLY"
         and admission["source"] == PARENT_SOURCE and admission["Owner_source"] == contract["Owner_source"]
         and (admission["functions"], admission["blocks"], admission["instructions"]) == (3777, 40065, 171456)
         and admission["complete_composition_report"] == identity(composition_raw),
         "complete original ancestor admission and composition binding")
    for key in ("actual_two_parent_composition_executed", "all348_main_added_bodies_unchanged",
                "all3727_main_ABIs_unchanged", "published_literal_parts_equal",
                "complete_original_body_facts_equal", "original_block_checker_executed",
                "original_ssa_slot_checker_executed", "original_call_DAG_and_arity_checked",
                "all_inputs_unchanged", "Python_executed"):
        need(admission[key] is True, "unchanged original ancestor predicate " + key)
    for key in ("HIA_VM_executed", "native_executed", "Torch_executed", "runtime_qualified"):
        need(admission[key] is False, "ancestor remains source-only: " + key)
    need(admission["original_ssa_slot_limit"] == 2047
         and admission["old_global_prediction_accepted"] is False and admission["qualification"] == "HOLD",
         "all original ancestor limits and qualification retained")
    need(composition["status"] == "PASS_EXACT_LITERAL_HIA_SOURCE_COMPOSITION_ONLY"
         and composition["source"] == PARENT_SOURCE and composition["Owner_source"] == contract["Owner_source"]
         and composition["original_functions"] == 3727 and composition["functions"] == 3777
         and len(composition["complete_body_checks"]) == 3727
         and len(composition["added"]) == 50 and len(composition["changed"]) == 8
         and all(composition[key] is True for key in
                 ("whole_global_forward", "whole_global_inverse", "whole_coordinate_inverse",
                  "all348_main_added_bodies_unchanged", "all3727_main_ABIs_unchanged")),
         "complete executed original two-parent composition")
    return raw, owner, admission_raw, composition_raw


def check_patch_report(raw, parent, inputs, contract):
    report = parent.decode(raw)
    patch_contract = parent.decode(inputs.read(HERE / "patch" / "contract.json"))
    need(report["schema"] == "heptatorch.adam-addcdiv-order3700.patch-source.v1"
         and report["status"] == "PASS_FOCUSED_REVERSIBLE_PATCH_ONLY"
         and report["parent"] == patch_contract["parent"] and report["functions"] == 3700
         and report["changed_functions"] == list(NAMES) and report["added_functions"] == [],
         "original focused patch CLI report retains its historical3700 scope")
    patch_pins = {row["path"].split("/patch/", 1)[1]:
                  {"bytes": row["bytes"], "sha256": row["sha256"]}
                  for row in contract["original_patch_inputs"]}
    need(report["source_inputs"] == patch_pins and len(patch_pins) == 9
         and report["all_inputs_unchanged"] is True, "all original nine complete patch inputs")
    controls = report["negative_controls"]
    need(len(controls) == 4
         and [row["name"] for row in controls] ==
             [name + "/" + label for name in NAMES
              for label in ("restored_old_tail", "changed_denominator")]
         and all(row["status"] == "REJECTED" and isinstance(row["error"], str) and row["error"]
                 for row in controls),
         "all four actual original rejection controls, in original order")
    need(report["complete_common3700_source_producer_executed"] is False
         and report["complete_common3700_inverse_required"] is True
         and report["original_all17_ancestor_gates_required"] is True
         and report["original_global_patch_capacity"] == 32768
         and report["expected_external_call_delta"] == 2
         and report["original_powuf_moment_denominator_bodies_preserved_by_complete_inverse"] is True,
         "historical patch prerequisites remain explicit")
    for key in ("Torch_executed", "native_compilation_executed", "numerical_qualification_granted",
                "full_PyTorch_rewrite_complete"):
        need(report[key] is False, "no inherited numerical or native qualification: " + key)
    return report


def exact_rewrite(raw, pairs, label):
    value, ledger = raw, []
    for name, before, after in pairs:
        need(value.count(before) == 1 and before.split(b"\n", 1)[0] == after.split(b"\n", 1)[0],
             "unique complete old function and identical ABI " + label + "/" + name)
        offset = value.index(before)
        current = value[:offset] + after + value[offset + len(before):]
        need(current == value.replace(before, after, 1), "whole coordinate and global forward " + name)
        ledger.append(dict(name=name, offset=offset, before=identity(before), after=identity(after),
                           whole_before=identity(value), whole_after=identity(current)))
        value = current
    inverse = value
    for name, before, after in reversed(pairs):
        need(inverse.count(after) == 1, "unique complete global inverse " + label + "/" + name)
        inverse = inverse.replace(after, before, 1)
    need(inverse == raw, "entire original restored by global inverse " + label)
    inverse = value
    for row, (_, before, after) in zip(reversed(ledger), reversed(pairs)):
        offset = row["offset"]
        need(inverse[offset:offset + len(after)] == after
             and identity(inverse) == row["whole_after"], "complete coordinate inverse premise " + label)
        inverse = inverse[:offset] + before + inverse[offset + len(after):]
        need(identity(inverse) == row["whole_before"], "complete coordinate inverse result " + label)
    need(inverse == raw, "entire original restored by coordinate inverse " + label)
    return value, ledger


def checked_parts(inputs, parent, contract):
    raw = inputs.read(HERE / "source-index.json", INDEX)
    index = parent.decode(raw)
    need(index["schema"] == "heptatorch.main3777-adam-order.complete-source-index.v1"
         and index["source"] == SOURCE and index["parent_source"] == PARENT_SOURCE
         and index["functions"] == 3777 and index["changed_functions"] == list(NAMES)
         and index["unchanged_functions"] == 3775 and index["Owner_source"] == contract["Owner_source"]
         and index["whole_runtime_inverse"] is True and index["whole_unit_inverse"] is True,
         "complete published successor index")
    need(len(index["parts"]) == len(contract["complete_expected_source_parts"]) == 5,
         "all five complete source parts")
    pieces, offset = [], 0
    for ordinal, (row, expected) in enumerate(zip(index["parts"], contract["complete_expected_source_parts"])):
        need(row == expected and row["ordinal"] == ordinal and row["offset"] == offset,
             "exact source part identity, path, order and range")
        piece = inputs.relative(row["path"], row)
        piece.decode("ascii", "strict")
        pieces.append(piece)
        offset += len(piece)
    joined = b"".join(pieces)
    need(offset == len(joined) and identity(joined) == SOURCE, "whole published source and complete EOF")
    return joined, raw


def topology(definitions, external, builder):
    graph = {name: sorted({target.decode("ascii") for target in builder.CALL.findall(body)})
             for name, body in definitions.items()}
    visited, active, order = set(), set(), []
    for root in definitions:
        if root in visited:
            continue
        stack = [(root, False)]
        while stack:
            name, leaving = stack.pop()
            if name in external:
                continue
            need(name in graph, "declared current call target " + name)
            if leaving:
                need(name in active and name not in visited, "single postorder completion " + name)
                active.remove(name)
                visited.add(name)
                order.append(name)
                continue
            if name in visited:
                continue
            need(name not in active, "complete acyclic current call graph " + name)
            active.add(name)
            stack.append((name, True))
            stack.extend((target, False) for target in reversed(graph[name]))
    return order


def prepare_complete(producer_root, ancestor, patch_report_path, output):
    parent = bootstrap()
    builder = parent.bootstrap_builder()
    inputs = parent.Inputs(producer_root, builder)
    inputs.read(ROOT / PARENT_NS / "prepare.py", PARENT_PREPARE)
    inputs.read(Path(__file__))
    contract_raw = inputs.read(HERE / "source-contract.json", CONTRACT)
    contract = parent.decode(contract_raw)
    need(contract["schema"] == "heptatorch.main3777-adam-order.source-contract.v1"
         and contract["namespace"] == HERE.relative_to(ROOT).as_posix()
         and contract["source"] == SOURCE and contract["parent_source"] == PARENT_SOURCE
         and contract["changed_functions"] == list(NAMES) and contract["unchanged_functions"] == 3775
         and (contract["functions"], contract["blocks"], contract["instructions"],
              contract["units"], contract["core_groups"]) == (3777, 40065, 171458, 63, 61)
         and contract["old_strict_global_prediction_accepted"] is False
         and contract["actual_new_native_image"] is None
         and contract["whole_rewrite_qualification"] == "HOLD",
         "immutable composing contract, exact successor and unpromoted qualification")
    lock = parent.decode(inputs.relative(PARENT_NS + "/source-lock.json", PARENT_LOCK))
    need(builder.LIMITS == lock["original_builder_limits"] == contract["original_builder_limits"]
         and lock["original_packing_limits"] == contract["original_packing_limits"]
         and builder.SUPPORT == {"rng03": lock["RNG_source"]["sha256"],
                                 "owners": contract["Owner_source"]["sha256"]},
         "unchanged complete portable limits and support source pins")
    for row in contract["original_patch_inputs"]:
        inputs.relative(row["path"], row)
    patch_raw = stable(patch_report_path)
    patch_report = check_patch_report(patch_raw, parent, inputs, contract)
    parent_raw, owner_raw, ancestor_admission, ancestor_composition = checked_parent(ancestor, parent, contract)
    published_parent, _ = parent.join_source(inputs, lock["source_parts"])
    need(parent_raw == published_parent, "executed ancestor equals every original frozen source part")
    del published_parent
    composer = inputs.module(lock["core_composer"]["path"], "adam_order_original_report_writer",
                             lock["core_composer"])
    plan_raw = inputs.relative(lock["source_plan_path"], contract["baseline_plan"])
    plan = parent.decode(plan_raw)
    old_facts_raw = inputs.relative(lock["facts_path"], contract["baseline_facts"])
    old_facts = parent.decode(old_facts_raw)
    need(plan["source"] == PARENT_SOURCE and plan["units_planned"] == 63
         and plan["total_native_defined_functions"] == 3805 and plan["global_exports"] == 3788
         and plan["complete_import_declarations_checked"] == 5513
         and plan["unchanged_original_builder_limits"] == builder.LIMITS
         and plan["unchanged_original_packing_limits"] == contract["original_packing_limits"]
         and plan["source_call_prediction"]["all_calls"] == 42250
         and plan["source_call_prediction"]["external_calls"] == 38026
         and plan["source_call_prediction"]["original_strict_threshold"] == 32768
         and plan["source_call_prediction"]["original_global_prediction_accepted"] is False,
         "complete unchanged original63 plan and refused historical prediction")
    pairs = [(name, inputs.read(HERE / "patch" / "original" / (name + ".hepta")),
              inputs.read(HERE / "patch" / "changed" / (name + ".hepta"))) for name in NAMES]
    for (name, before, after), row in zip(pairs, patch_report["whole_function_inverses"]):
        need(row == dict(name=name, original=identity(before), candidate=identity(after),
                         complete_original_file_inverse=True, added_call_sites=1),
             "full actual original patch result " + name)
    need(len(patch_report["whole_function_inverses"]) == 2, "exact focused patch result population")
    before_parsed = builder.parse_source(parent_raw)
    for name, before, _ in pairs:
        need(before_parsed["definitions"][name] == before, "whole current prerequisite " + name)
    source, source_ledger = exact_rewrite(parent_raw, pairs, "runtime")
    need(identity(source) == SOURCE, "whole two-body source successor identity")
    published, index_raw = checked_parts(inputs, parent, contract)
    need(published == source, "computed whole successor equals all five literal published parts")
    del published
    parsed = builder.parse_source(source)
    need(list(parsed["definitions"]) == list(before_parsed["definitions"])
         and parsed["signatures"] == before_parsed["signatures"]
         and {key: parsed[key] for key in ("functions", "blocks", "instructions")} ==
             {"functions": 3777, "blocks": 40065, "instructions": 171458},
         "all3777 order and ABIs; complete new source census")
    body_rows, core, slots = [], [], {}
    checker_paths = lock["basis_checker_paths"]
    structure = inputs.module(checker_paths["structure"], "adam_order_original_structure_checker",
                              lock["core_component_files"][checker_paths["structure"]])
    calls = inputs.module(checker_paths["calls"], "adam_order_original_call_checker",
                          lock["core_component_files"][checker_paths["calls"]])
    ssa = inputs.module(checker_paths["ssa"], "adam_order_original_ssa_checker",
                        lock["core_component_files"][checker_paths["ssa"]])
    need(ssa.LIMIT == 2047, "unchanged original2047 SSA slot limit")
    for ordinal, (name, body) in enumerate(parsed["definitions"].items()):
        original = before_parsed["definitions"][name]
        changed = name in NAMES
        need((body == dict((n, b) for n, _, b in pairs)[name]) if changed else body == original,
             "exact two changed or3775 unchanged complete bodies " + name)
        need(old_facts["core"][ordinal]["name"] == name
             and old_facts["core"][ordinal]["ordinal"] == ordinal
             and old_facts["core"][ordinal]["body"] == identity(original),
             "complete original normalized fact binding " + name)
        structure.check_function(name, body)
        slots[name] = ssa.highest_slot(body)
        need(slots[name] <= ssa.LIMIT, "original per-function SSA capacity " + name)
        fact = parent.function_fact(name, body, parsed["signatures"][name], ordinal, builder)
        if not changed:
            need(fact == old_facts["core"][ordinal], "entire unchanged original fact " + name)
        core.append(fact)
        body_rows.append(dict(name=name, ordinal=ordinal, original=identity(original),
                              candidate=identity(body), changed=changed, complete_equal=not changed))
    text = {name: body.decode("ascii") for name, body in parsed["definitions"].items()}
    external = calls.check_calls(text, text)
    need(external == parent.EXPECTED_EXTERNAL, "all current call arities, DAG and exact nine external APIs")
    current_topology = topology(parsed["definitions"], set(external), builder)
    need(current_topology == plan["whole_original_topological_function_order"],
         "entire original topological function order")
    support, support_slots = [], {}
    for name, path, pin in (("rng03", lock["rng_path"], lock["RNG_source"]),
                            ("owners", lock["owners_path"], contract["Owner_source"])):
        raw = inputs.relative(path, pin)
        unit = builder.parse_source(raw, unit=True)
        defs, current_slots = [], {}
        for ordinal, (fn, body) in enumerate(unit["definitions"].items()):
            structure.check_function(fn, body)
            current_slots[fn] = ssa.highest_slot(body)
            need(current_slots[fn] <= ssa.LIMIT, "unchanged support SSA capacity " + name + "/" + fn)
            defs.append(parent.function_fact(fn, body, unit["signatures"][fn], ordinal, builder))
        support.append(dict(name=name, source=identity(raw), functions=unit["functions"],
                            blocks=unit["blocks"], instructions=unit["instructions"],
                            complete_defined_function_order=list(unit["definitions"]),
                            exports=unit["exports"], imports={fn: parent.abi(sig) for fn, sig in unit["imports"].items()},
                            definitions=defs))
        support_slots[name] = current_slots
        if name == "owners":
            need(raw == owner_raw and unit["functions"] == 10 and len(unit["imports"]) == 21
                 and unit["exports"] == ["step", "close"], "entire original26483 Owner and21 interfaces")
    facts_raw = inputs.relative(contract["complete_expected_facts"]["path"], contract["complete_expected_facts"])
    facts = parent.decode(facts_raw)
    rebuilt = dict(schema="heptatorch.complete-module-qualified-call-cost-facts.v1", source=SOURCE,
                   core=core, aggregate={key: parsed[key] for key in ("functions", "blocks", "instructions")},
                   support=support, exact_original_scoped_parser=lock["original_scoped_parser"],
                   complete_body_bytes_preserved=True, native_executed=False, actual_ELF_relocation_rows_received=False)
    need(rebuilt == facts and support == old_facts["support"] and len(core) == 3777
         and sum(row["functions"] for row in support) == 28,
         "all current actual full body, header, ABI, instruction, block and multiplicity facts")
    manifest_raw = inputs.relative(contract["complete_expected_manifest"]["path"], contract["complete_expected_manifest"])
    manifest = parent.decode(manifest_raw)
    expected_manifest = parent.decode(plan["manifest_raw"].encode("ascii", "strict"))
    expected_manifest["name"] = "main3777-adam-order-v1"
    expected_manifest["runtime"]["sha256"] = SOURCE["sha256"]
    expected_manifest["runtime"]["instructions"] = 171458
    expected_manifest["units"][39]["sha256"] = contract["current_unit_group38"]["source"]["sha256"]
    need(manifest == expected_manifest and len(manifest["units"]) == 63,
         "entire fixed manifest has only name, runtime identity/count and unit38 pin changes")
    (output / "aggregate.hepta").write_bytes(source)
    (output / manifest["runtime"]["path"]).write_bytes(source)
    (output / "owners.hepta").write_bytes(owner_raw)
    (output / "manifest.json").write_bytes(manifest_raw)
    (output / "facts.json").write_bytes(facts_raw)
    expected_units, unit_ledger = [], None
    for ordinal, (entry, old) in enumerate(zip(manifest["units"], plan["unit_roster"])):
        need(entry["name"] == old["name"] and entry["path"] == old["path"],
             "entire original ordered unit roster " + str(ordinal))
        current = inputs.read(HERE / entry["path"])
        previous = inputs.relative(PARENT_NS + "/" + old["path"], old["source"])
        expected = contract["current_unit_group38"]["source"] if ordinal == 39 else old["source"]
        need(identity(current) == expected and entry["sha256"] == expected["sha256"],
             "complete frozen unit identity " + entry["name"])
        if ordinal == 39:
            need(old == contract["original_unit_group38"], "original affected unit record")
            recomposed, unit_ledger = exact_rewrite(previous, pairs, "group38")
            need(current == recomposed, "entire affected unit has only the same two body replacements")
        else:
            need(current == previous, "every byte of all62 unmodified complete units " + entry["name"])
        target = output / entry["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(current)
        need(stable(target) == current, "whole written unit readback " + entry["name"])
        expected_units.append(dict(name=entry["name"], path=entry["path"], source=expected, changed=ordinal == 39))
    bound = {}
    def bind(path, expected):
        raw = stable(path)
        need(identity(raw)["sha256"] == expected and (path not in bound or bound[path] == identity(raw)),
             "complete original portable checker input")
        bound[path] = identity(raw)
        return raw
    checked_source, units, summary = builder.check_sources(manifest, output, bind)
    need(checked_source == source and summary["functions"] == 3777
         and summary["blocks"] == 40065 and summary["instructions"] == 171458
         and summary["units_planned"] == 63 and summary["complete_core_bodies_matched"] == 3777
         and summary["global_exports"] == 3788
         and summary["module_dependencies"] == plan["module_dependencies"],
         "original full63 checker, every whole core body, all ABIs and identical module DAG")
    all_calls = external_calls = import_count = 0
    unit_rows, call_rows = [], []
    for ordinal, (entry, raw, unit) in enumerate(units):
        actual = dict(name=entry["name"], path=entry["path"], source=identity(raw),
                      functions=unit["functions"], signatures=len(unit["signatures"]),
                      blocks=unit["blocks"], instructions=unit["instructions"], exports=unit["exports"],
                      imports={fn: parent.abi(sig) for fn, sig in unit["imports"].items()},
                      complete_defined_function_order=list(unit["definitions"]))
        wanted = contract["current_unit_group38"] if ordinal == 39 else plan["unit_roster"][ordinal]
        need(actual == wanted, "all full original unit ABI and cost fields " + entry["name"])
        if entry["name"] not in builder.SUPPORT:
            for metric in ("functions", "blocks", "instructions"):
                need(actual[metric] <= contract["original_packing_limits"][metric],
                     "unchanged original whole-function packing bound " + entry["name"] + "/" + metric)
        local_calls = local_external = 0
        for body in unit["definitions"].values():
            targets = builder.CALL.findall(body)
            local_calls += len(targets)
            local_external += sum(target.decode("ascii") not in unit["definitions"] for target in targets)
        all_calls += local_calls
        external_calls += local_external
        import_count += len(unit["imports"])
        unit_rows.append(actual)
        call_rows.append(dict(name=entry["name"], all_calls=local_calls, external_calls=local_external))
    need(all_calls == 42252 and external_calls == contract["predicted_external_calls"] == 38028
         and import_count == 5513 and not (external_calls < 32768),
         "full actual source call multiplicity and unchanged strict32768 prediction refusal")
    complete_original_report = inputs.relative(contract["complete_composition_report"]["path"],
                                               contract["complete_composition_report"])
    original_report = parent.decode(complete_original_report)
    need(original_report["complete_body_checks"] == body_rows
         and original_report["complete_unit_roster"] == expected_units
         and original_report["source"] == SOURCE and original_report["parent"] == PARENT_SOURCE
         and original_report["complete_module_call_sites"] == all_calls
         and original_report["predicted_external_call_sites"] == external_calls
         and original_report["whole_runtime_inverse"] is True
         and original_report["whole_unit_inverse"] is True,
         "all hosted composition body and unit rows independently recomputed in CPython")
    (output / "reference-composition.json").write_bytes(complete_original_report)
    composition = dict(schema="heptatorch.main3777-adam-order.python-composition.v1",
        status="PASS_EXACT_TWO_BODY_CPYTHON_COMPOSITION_ONLY", source=SOURCE, parent_source=PARENT_SOURCE,
        functions=3777, changed_functions=list(NAMES), unchanged_functions=3775,
        complete_body_checks=body_rows, complete_runtime_edits=source_ledger, complete_unit38_edits=unit_ledger,
        whole_runtime_global_inverse=True, whole_runtime_coordinate_inverse=True,
        whole_unit_global_inverse=True, whole_unit_coordinate_inverse=True,
        complete_original_ABIs_unchanged=True, complete_original_order_unchanged=True,
        complete_original_topological_order_unchanged=True,
        complete_topological_function_order=current_topology, complete_unit_roster=expected_units,
        complete_hosted_composition_report=identity(complete_original_report),
        Python_executed=True, native_executed=False, Torch_executed=False, qualification="HOLD")
    composition_index = composer.write_report(output / "composition.json", composition)
    partition = dict(summary, schema="heptatorch.main3777-adam-order.complete-source-partition-check.v1",
        status="SOURCE_CHECKED_NATIVE_NOT_RUN", complete_unit_roster=unit_rows,
        all_frozen_unit_identities_and_ABIs_reparsed=True, unchanged_unit_count=62, changed_unit_count=1,
        original_fixed_groups_unchanged=True, complete_source_call_sites=all_calls,
        predicted_external_source_call_sites=external_calls, complete_unit_call_counts=call_rows,
        original_global_prediction_accepted=False, original_strict_threshold=32768,
        compiler_executed=False, runtime_executed=False, actual_ELF_relocation_rows_received=False,
        actual_native_image=None, qualification="HOLD")
    partition_index = composer.write_report(output / "partition.json", partition)
    for path, expected in bound.items():
        need(identity(stable(path)) == expected, "complete original checked output unchanged " + str(path))
    need(stable(output / "aggregate.hepta") == source
         and stable(output / "owners.hepta") == owner_raw
         and stable(output / "manifest.json") == manifest_raw
         and stable(output / "facts.json") == facts_raw
         and stable(output / "reference-composition.json") == complete_original_report,
         "all complete generated and preserved output readbacks")
    need(stable(ancestor / "aggregate.hepta") == parent_raw
         and stable(ancestor / "owners.hepta") == owner_raw
         and stable(ancestor / "source-admission.json") == ancestor_admission
         and stable(ancestor / "composition.json") == ancestor_composition
         and stable(patch_report_path) == patch_raw, "all original executed ancestor and patch results unchanged")
    report = dict(schema="heptatorch.main3777-adam-order.complete-source-admission.v1",
        status="PASS_COMPLETE_MAIN3777_ADAM_ORDER_SOURCE_ADMISSION_ONLY",
        source=SOURCE, parent_source=PARENT_SOURCE, functions=3777, blocks=40065, instructions=171458,
        source_contract=CONTRACT, source_index=identity(index_raw), Owner_source=contract["Owner_source"],
        RNG_source=lock["RNG_source"], complete_original_plan=identity(plan_raw),
        complete_ancestor_admission=identity(ancestor_admission),
        complete_ancestor_composition=identity(ancestor_composition),
        complete_focused_patch_report=identity(patch_raw), actual_original_patch_controls=4,
        complete_composition_report=composition_index["whole"], complete_composition_parts=composition_index,
        complete_partition_report=partition_index["whole"], complete_partition_parts=partition_index,
        complete_frozen_facts=identity(facts_raw), complete_rebuilt_facts=identity(builder.json_bytes(rebuilt)),
        complete_hosted_composition_report=identity(complete_original_report),
        original_ancestor_prepare_executed=True, original_patch_checker_executed=True,
        all3775_unmodified_bodies_equal=True, all3777_ABIs_unchanged=True, published_literal_parts_equal=True,
        complete_original_body_facts_equal=True, original_block_checker_executed=True,
        original_ssa_slot_checker_executed=True, original_ssa_slot_limit=ssa.LIMIT,
        original_call_DAG_and_arity_checked=True, exact_external_interfaces=external,
        complete_core_highest_ssa_slots=slots, complete_support_highest_ssa_slots=support_slots,
        all63_original_source_checks_executed=True, unchanged_complete_unit_count=62,
        complete_support_import_ABIs={row["name"]: row["imports"] for row in support},
        independent_support_definitions=28, unique_global_exports=3788,
        original_builder_limits=builder.LIMITS, original_packing_limits=contract["original_packing_limits"],
        complete_source_call_sites=all_calls, predicted_external_source_call_sites=external_calls,
        old_global_prediction_accepted=False, actual_ELF_relocation_rows_received=False, actual_new_native_image=None,
        complete_inputs=inputs.finish(), all_inputs_unchanged=True, Python_executed=True,
        HIA_VM_executed=False, compiler_executed=False, linker_executed=False,
        native_executed=False, Torch_executed=False, runtime_qualified=False, qualification="HOLD")
    composer.write_report(output / "source-admission.json", report)
    return report


def prepare(output, producer_root, ancestor, patch_report_path):
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "CPython3.12 -I -S -B with assertions")
    need(producer_root == ROOT and ROOT.is_dir(), "exact current producer checkout root")
    need(output.is_absolute() and not output.exists() and not output.is_symlink()
         and output.parent.resolve(strict=True) == output.parent,
         "fresh canonical output directory")
    need(ancestor.is_dir() and ancestor.resolve(strict=True) == ancestor
         and ancestor.parent == output.parent and ancestor.name == "ancestor"
         and patch_report_path.parent == output.parent and patch_report_path.name == "focused-patch.json"
         and output.name == "source" and output != ancestor,
         "separate fixed executed ancestor, patch report and successor outputs")
    need(not (output == ROOT or ROOT in output.parents), "generated source outside producer checkout")
    output.mkdir()
    try:
        return prepare_complete(producer_root, ancestor, patch_report_path, output)
    except BaseException as error:
        failure = dict(schema="heptatorch.main3777-adam-order.source-failure.v1",
                       status="FAIL", error_type=type(error).__name__, error=str(error),
                       source=SOURCE, parent_source=PARENT_SOURCE, qualification="HOLD",
                       native_executed=False, Torch_executed=False)
        raw = (json.dumps(failure, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("ascii")
        with (output / "failure.json").open("xb") as stream:
            stream.write(raw)
        need(stable(output / "failure.json") == raw, "whole original failure readback")
        raise


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--producer-root", type=Path, required=True)
    parser.add_argument("--ancestor-output", type=Path, required=True)
    parser.add_argument("--focused-patch-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = prepare(args.output.absolute(), args.producer_root.resolve(strict=True),
                     args.ancestor_output.absolute(), args.focused_patch_report.absolute())
    print(json.dumps({key: result[key] for key in
                     ("status", "source", "functions", "Owner_source", "native_executed", "qualification")},
                     sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
