#!/usr/bin/env python3
"""Construct the exact private-gradient Version and F64 training source union; run no HIA code."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve(strict=True).parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical complete input")
    a = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1, "ordinary complete independent source")
    raw = path.read_bytes()
    b = path.lstat()
    need(len(raw) == a.st_size and all(getattr(a, k) == getattr(b, k) for k in fields),
         "whole stable source through EOF")
    return raw

def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    with path.open("xb") as stream:
        stream.write(raw)
    need(read(path) == raw, "complete source report readback")
    return pin(raw)

def module(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(read(path) == raw, "entire original source checker unchanged")
    return result

def replacement(source, name, before, after):
    need(before and after and before != after and source.count(before) == 1,
         "one complete original replacement: " + name)
    return dict(name=name, operation="replace", original_offset=source.index(before),
                before=before, after=after)

def whole_construct(source, records):
    ordered = sorted(records, key=lambda record: record["original_offset"])
    pieces, cursor, added = [], 0, 0
    exact = []
    for record in ordered:
        at, before, after = record["original_offset"], record["before"], record["after"]
        need(at >= cursor and source[at:at + len(before)] == before,
             "every complete original source coordinate, with no overlapping edits")
        if record["operation"] == "append":
            need(at == len(source) and before == b"" and after, "one exact complete terminal append")
        else:
            need(record["operation"] == "replace" and before and after,
                 "complete nonempty replacement record")
        pieces.extend((source[cursor:at], after))
        exact.append(dict(record, derived_offset=at + added))
        added += len(after) - len(before)
        cursor = at + len(before)
    candidate = b"".join(pieces) + source[cursor:]
    global_forward = source
    for record in exact:
        if record["operation"] == "append":
            need(global_forward.count(record["after"]) == 0, "fresh full terminal suffix")
            global_forward += record["after"]
        else:
            need(global_forward.count(record["before"]) == 1, "one full global forward body")
            global_forward = global_forward.replace(record["before"], record["after"], 1)
    need(global_forward == candidate, "independent entire global and coordinate forward sources agree")
    global_inverse, coordinate_inverse = candidate, candidate
    for record in reversed(exact):
        before, after, at = record["before"], record["after"], record["derived_offset"]
        need(coordinate_inverse[at:at + len(after)] == after, "entire coordinate inverse replacement")
        coordinate_inverse = coordinate_inverse[:at] + before + coordinate_inverse[at + len(after):]
        if record["operation"] == "append":
            need(global_inverse.endswith(after) and global_inverse.count(after) == 1,
                 "one entire terminal suffix at inverse EOF")
            global_inverse = global_inverse[:-len(after)]
        else:
            need(global_inverse.count(after) == 1, "one full global inverse body")
            global_inverse = global_inverse.replace(after, before, 1)
    need(global_inverse == coordinate_inverse == source, "both complete parent inverses reproduce every byte")
    return candidate, dict(original=pin(source), derived=pin(candidate),
        complete_global_forward=True, complete_coordinate_forward=True,
        complete_global_inverse=True, complete_coordinate_inverse=True,
        records=[dict(name=r["name"], operation=r["operation"],
            original_offset=r["original_offset"], derived_offset=r["derived_offset"],
            original_identity=pin(r["before"]), replacement_identity=pin(r["after"]),
            before=r["before"].decode("utf-8"), after=r["after"].decode("utf-8")) for r in exact])

def closure(roots, calls, definitions):
    seen, todo = set(), list(roots)
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        need(name in definitions, "complete transitive native callee is actually defined: " + name)
        seen.add(name)
        todo.extend(calls[name] - seen)
    return sorted(seen)

def transitive_sources(current, private, training, parsed, plan):
    roots = plan["private_changed"] + plan["private_added"]
    paths = {name: closure([name], parsed["calls"], current) for name in roots}
    all_names = sorted(set().union(*(set(names) for names in paths.values())))
    nodes = {}
    training_set = set(plan["training_changed"]) | set(plan["training_added"])
    for name in all_names:
        body = current[name]
        calls, noncalls = [], []
        for number, raw in enumerate(body.decode("ascii").splitlines(), 1):
            if " = call(" in raw:
                match = re.fullmatch(r'  ((?:[A-Za-z_][A-Za-z0-9_]*:[A-Za-z_][A-Za-z0-9_]*)(?:,[A-Za-z_][A-Za-z0-9_]*:[A-Za-z_][A-Za-z0-9_]*)*) = call\(([^)]*)\) \{"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"\}', raw)
                need(match is not None, "every complete transitive call instruction is retained")
                target = match[3]
                need(target in current, "no unreceived external body in private-gradient closure")
                result_types = tuple(item.split(":")[1].encode("ascii") for item in match[1].split(","))
                need(result_types == parsed["signatures"][target][1], "complete original transitive call result ABI")
                calls.append(dict(line=number, instruction=raw, target=target,
                    complete_callee_body=pin(current[target]),
                    callee_signature=[[part.decode("ascii") for part in fields]
                                      for fields in parsed["signatures"][target]]))
            elif raw.startswith("  ") and " = " in raw:
                # Retain every terminal intrinsic, including reads, writes, allocation, ownership,
                # traps and unknown operations. Do not infer harmlessness from effects declarations.
                noncalls.append(dict(line=number, instruction=raw))
        need({row["target"] for row in calls} == parsed["calls"][name]
             and len(calls) == body.count(b" = call("), "all source call sites represented without projection")
        nodes[name] = dict(whole_body=pin(body), complete_body=body.decode("ascii"),
            signature=[[part.decode("ascii") for part in fields] for fields in parsed["signatures"][name]],
            complete_direct_call_instructions=calls, complete_non_call_intrinsic_instructions=noncalls,
            same_complete_private3335_body=name in private and body == private[name],
            same_complete_training3368_body=name in training and body == training[name],
            is_original_training_delta=name in training_set)
    return dict(schema="heptatorch.private-training3379.complete-transitive-source-closure.v1",
        source_scope="All15 private changed/added roots through every internal callee and terminal intrinsic",
        complete_root_closures=paths, complete_nodes=nodes, node_count=len(nodes),
        complete_training_interactions={root: [name for name in names if name in training_set]
                                       for root, names in paths.items()},
        all_reachable_function_bodies_received=True,
        all_direct_calls_and_terminal_non_call_instructions_retained=True,
        buffer_writes_and_error_or_owner_side_effects_not_inferred_from_effects_declarations=True,
        no_external_body_omitted=True, native_executed=False, numerical_or_atomicity_qualification=False)

def compose(fixed, parent_paths, output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "unoptimized isolated source constructor")
    fixed = fixed.resolve(strict=True)
    plan_raw = read(HERE / "merge-plan.json")
    plan = json.loads(plan_raw)
    lock_raw = read(HERE / "inputs-lock.json")
    need(pin(lock_raw) == plan["complete_original_input_lock"], "whole960 fixed source input manifest")
    lock = json.loads(lock_raw)
    need(lock["fixed_commit"] == plan["fixed_original_commit"]
         and len(lock["files"]) == 960, "exact original955 union plus five complete root locks")
    need(all(lock["files"].get(name) == value for name, value in
             plan["complete_original_dependency_pins"].items()), "all direct source helpers belong to complete960 closure")
    dependencies = {}
    for relative, expected in lock["files"].items():
        path = fixed / relative
        raw = read(path)
        need(pin(raw) == expected, "entire fixed source dependency: " + relative)
        dependencies[str(path)] = expected
    parents = {}
    for name, expected in plan["parents"].items():
        parents[name] = read(parent_paths[name])
        need(pin(parents[name]) == expected, "entire fixed original parent source: " + name)
    S = module(fixed / "tools/current_runtime/joint3335_r136_v1/basis-source-checker.py",
               "private_training3379_original_SSA")
    C = module(fixed / "tools/current_runtime/joint3335_r136_v1/basis-call-checker.py",
               "private_training3379_original_call_checker")
    parser = module(fixed / "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py",
                    "private_training3379_original_strict_parser")
    original_graft = module(fixed / "tools/current_runtime/f64_training_joint3368_v2/graft.py",
                           "private_training3379_original_training_graft")
    maps, parsed_parents = {}, {}
    counts = dict(private3335=3335, training3368=3368, joint3324=3324, training3271=3271, common3227=3227)
    for name, raw in parents.items():
        parsed = parser.parse_source(raw)
        need(raw.startswith(HEADER) and not parsed["imports"] and not parsed["exports"]
             and len(parsed["definitions"]) == counts[name], "entire strict standalone original source: " + name)
        maps[name], parsed_parents[name] = parsed["definitions"], parsed
    private, training, joint = (maps[name] for name in ("private3335", "training3368", "joint3324"))
    recovered3368, original_training_proof = original_graft.generate(
        parents["common3227"], parents["training3271"], parents["joint3324"])
    need(recovered3368 == parents["training3368"], "unchanged entire original3368 source producer reproduced")
    delta_path = fixed / "tools/current_runtime/joint3335_r136_v1/component-delta.hepta"
    delta_raw = read(delta_path)
    delta = S.functions(delta_raw)
    inv = json.loads(read(fixed / "tools/current_runtime/joint3335_r136_v1/component-inverse.json"))
    admission = json.loads(read(fixed / "tools/current_runtime/joint3335_r136_v1/component-admission.json"))
    changed, added = plan["private_changed"], plan["private_added"]
    helper = plan["unchanged_diagnostic_helper"]
    need(len(changed) == 4 and len(added) == 11 and len(set(changed + added)) == 15
         and b"".join(delta.values()) == delta_raw and set(delta) == set(changed + added),
         "all fifteen exact complete original private delta bodies")
    need(set(private) == set(joint) | set(added) and not set(added) & set(joint)
         and {name for name in joint if private[name] != joint[name]} == set(changed),
         "entire actual3335 has exactly the admitted four replacements and eleven helpers")
    need(set(training) == set(joint) | set(plan["training_added"])
         and {name for name in joint if training[name] != joint[name]} == set(plan["training_changed"])
         and not set(changed + added) & set(plan["training_changed"] + plan["training_added"]),
         "entire actual3368 training delta is disjoint from the complete private delta")
    need(inv["append_order"] == added and set(inv["replacements"]) == set(changed)
         and inv["parent"] == plan["original_component_common3323"]
         and inv["source"] == plan["original_private_component3334"]
         and inv["restored_parent"] == inv["parent"] and inv["complete_parent_inverse"]
         and admission["source"] == inv["source"] and admission["parent"] == inv["parent"]
         and admission["whole_delta"] == pin(delta_raw), "complete original private component identity chain")
    need(private[helper] == joint[helper] == training[helper]
         and pin(private[helper]) == plan["diagnostic_helper"]
         and parents["joint3324"].endswith(joint[helper])
         and parents["private3335"].endswith(private[helper]), "complete unchanged final diagnostic helper")
    common3323 = parents["joint3324"][:-len(joint[helper])]
    component3334 = parents["private3335"][:-len(private[helper])]
    need(pin(common3323) == plan["original_component_common3323"]
         and pin(component3334) == plan["original_private_component3334"],
         "complete original common3323 and independent private3334 component reproduced")
    for name in changed:
        old = inv["replacements"][name]
        need(joint[name] == training[name] == old["original"].encode("utf-8")
             and private[name] == delta[name] == old["replacement"].encode("utf-8")
             and pin(joint[name]) == old["original_identity"]
             and pin(private[name]) == old["replacement_identity"],
             "each complete original/current private replacement body")
    private_suffix = b"".join(private[name] for name in added)
    need(pin(private_suffix) == inv["appended"] and all(private[name] == delta[name] for name in added),
         "all eleven exact original appended private bodies")
    from_training = [replacement(parents["training3368"], name, training[name], private[name]) for name in changed]
    from_training.append(replacement(parents["training3368"], "insert-private-before-diagnostic-helper",
                                     training[helper], private_suffix + training[helper]))
    candidate, training_inverse = whole_construct(parents["training3368"], from_training)
    training_added_order = [name for name in maps["training3271"] if name in set(plan["training_added"])]
    training_suffix = b"".join(training[name] for name in training_added_order)
    need(len(training_added_order) == 44 and set(training_added_order) == set(plan["training_added"])
         and parents["training3368"].endswith(training_suffix), "entire original training suffix in original order")
    from_private = [replacement(parents["private3335"], name, private[name], training[name])
                    for name in plan["training_changed"]]
    from_private.append(dict(name="original-complete44-training-suffix", operation="append",
        original_offset=len(parents["private3335"]), before=b"", after=training_suffix))
    independently_constructed, private_inverse = whole_construct(parents["private3335"], from_private)
    need(independently_constructed == candidate, "both independent whole-parent constructions produce identical source")
    parsed = parser.parse_source(candidate)
    current = parsed["definitions"]
    need(len(current) == plan["source_expectations_only"]["functions"] == 3379
         and len(candidate) == plan["source_expectations_only"]["bytes"]
         and not parsed["imports"] and not parsed["exports"]
         and set(current) == set(training) | set(added), "whole strict3379 production envelope and exact population")
    expected_order = []
    for name in training:
        if name == helper:
            expected_order.extend(added)
        expected_order.append(name)
    need(list(current) == expected_order, "all original function order and the precise private insertion point")
    need(all(current[name] == private[name] for name in changed + added), "all15 original private bodies preserved")
    need(all(current[name] == body for name, body in training.items() if name not in changed),
         "all other3364 current training bodies unchanged")
    training_names = list(maps["training3271"])
    need(not set(training_names) & set(changed + added)
         and all(current[name] == training[name] for name in training_names),
         "all3271 training-named actual3368 bodies unchanged, including their existing joint-side specializations")
    need(all(current[name] == private[name] for name in private if name not in plan["training_changed"]),
         "all3324 private3335 bodies outside the original eleven training replacements unchanged")
    for name, expected in plan["protected_original_function_pins"].items():
        need(pin(current[name]) == expected and current[name] == private[name] == training[name],
             "entire protected original Owner, Saved, dispatch or ordinary57 body: " + name)
    for parent_name in ("private3335", "training3368"):
        original_signatures = parsed_parents[parent_name]["signatures"]
        need(all(parsed["signatures"][name] == original_signatures[name] for name in maps[parent_name]),
             "every complete parameter/result/effect ABI signature unchanged: " + parent_name)
    for name, body in current.items():
        S.check_function(name, body)
    call_ABI = C.check_calls({name: body.decode("ascii") for name, body in training.items()},
                             {name: body.decode("ascii") for name, body in current.items()})
    need(S.external(current) == S.external(private) == S.external(training),
         "whole original external dependency sets unchanged")
    structure = module(fixed / "tools/current_runtime/f64_training_joint3368_v2/structure.py",
                       "private_training3379_original_complete_structure")
    complete_structure = structure.structural(parents["training3368"], candidate)
    transitive = transitive_sources(current, private, training, parsed, plan)
    output.mkdir(parents=True, exist_ok=False)
    with (output / "aggregate.hepta").open("xb") as stream:
        stream.write(candidate)
    need(read(output / "aggregate.hepta") == candidate, "entire new HIA source independently read through EOF")
    source = pin(candidate)
    inverse_pin = save(output / "complete-two-parent-source-inverses.json", dict(
        schema="heptatorch.private-training3379.complete-two-parent-inverse.v1",
        source=source, from_training3368=training_inverse, from_private3335=private_inverse,
        all_original_training_suffix_bytes=pin(training_suffix), all_original_private_suffix_bytes=pin(private_suffix),
        two_independent_complete_forward_sources_equal=True))
    closure_pin = save(output / "complete-transitive-source-closure.json", transitive)
    need(read(HERE / "merge-plan.json") == plan_raw and read(HERE / "inputs-lock.json") == lock_raw,
         "complete new merge plan and original960 input lock unchanged")
    for absolute, expected in dependencies.items():
        need(pin(read(Path(absolute))) == expected, "complete fixed original producer unchanged through EOF")
    for name, path in parent_paths.items():
        need(read(path) == parents[name], "entire fixed parent source unchanged through EOF: " + name)
    report = dict(schema="heptatorch.private-training3379.complete-source-admission.v1",
        status="PASS_COMPLETE_PRIVATE_VERSION_AND_TRAINING3379_SOURCE_ONLY",
        source=source, functions=3379, complete_original_parents=plan["parents"],
        exact_private_changed=changed, exact_private_added=added,
        all15_private_bodies_equal_exact3335=True, all3271_training_named3368_bodies_unchanged=True,
        all44_training_additions_unchanged=True, all11_training_replacements_unchanged=True,
        whole_source_reconstructed_independently_from_both_parents=True,
        whole_global_and_coordinate_inverses_to_both_parents=True, complete_source_inverses=inverse_pin,
        all3379_function_SSA_checks_completed=True,
        complete_original_call_arities_and_DAG_checked=True, complete_external_call_ABI=call_ABI,
        every_common_complete_signature_unchanged=True,
        original_complete_structural_gate=complete_structure,
        original_public_routes_and_readonly_closures_unchanged=True,
        strict_original_parser={key: parsed[key] for key in ("functions", "blocks", "instructions")},
        complete_original_training_graft_proof=original_training_proof,
        protected_whole_function_pins=plan["protected_original_function_pins"],
        complete_private_transitive_source_closure=closure_pin,
        transitive_private_nodes=transitive["node_count"],
        complete_transitive_training_interactions=transitive["complete_training_interactions"],
        all_original_fixed_dependency_bytes_unchanged=True, all_complete_parent_bytes_unchanged=True,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        previous_parent_numerical_or_atomicity_qualification_transferred=False,
        native_Owner_Version_behavior_of_this_new_union_verified=False,
        default_runtime_changed=False, full_pytorch_rewrite_complete=False, public_qualification="HOLD")
    save(output / "source-admission.json", report)
    print(json.dumps({key: report[key] for key in ("status", "source", "functions", "transitive_private_nodes")}), flush=True)
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--fixed-checkout", type=Path, required=True)
    for field in ("private3335", "training3368", "joint3324", "training3271", "common3227", "output"):
        parser.add_argument("--" + field, type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    need(not output.exists() and not output.is_symlink() and output.resolve() == output,
         "fresh exact source output")
    parents = {name: getattr(args, name).resolve(strict=True)
               for name in ("private3335", "training3368", "joint3324", "training3271", "common3227")}
    compose(args.fixed_checkout, parents, output)

if __name__ == "__main__":
    main()
