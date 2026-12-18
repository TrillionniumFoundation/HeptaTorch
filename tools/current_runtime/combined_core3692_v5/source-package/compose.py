#!/usr/bin/env python3
"""Compose the complete MSE graph with common3675 without changing donor bodies."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=11610531, sha256="44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15")
COMMON = dict(bytes=11825347, sha256="35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06")
L1 = dict(bytes=11625678, sha256="7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00")
MSE = dict(bytes=11677336, sha256="6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34")
COMMON_MANIFEST = dict(bytes=14333, sha256="8beb00eba97af3ec66fe53e45805027258f6f404d7e391fd26244bedb431a656")
MSE_LOCK = dict(bytes=19437, sha256="66ad1747a3dbbe83ec70d928a0711a002ed7ca8f7b26abbd293a406d4c796836")
CHANGED = {"command", "gradient_direct", "record_body", "incoming_describe", "partial_apply_node"}
TOP = {"compose.py", "composition.json", "mse-add.hepta", "mse-replace.hepta", "mse-original.hepta", "README.md"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in
         ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable whole input: " + str(path))
    return raw


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(raw)
    need(read(path) == raw, "complete output readback")


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    write(path, raw)
    return pin(raw)


def source_inputs():
    lock_raw = read(HERE / "source-lock.json")
    lock = json.loads(lock_raw)
    common_raw = read(HERE / "basis-core3675/native-source-manifest.json")
    mse_raw = read(HERE / "basis-mse3619/source-lock.json")
    need(pin(common_raw) == COMMON_MANIFEST and pin(mse_raw) == MSE_LOCK,
         "entire immutable common87 and MSE122 source manifests")
    common = json.loads(common_raw)
    mse = json.loads(mse_raw)
    common_names = set(common["files"]) | {"native-source-manifest.json"}
    mse_names = set(mse["files"]) | {"source-lock.json"}
    need(len(common_names) == 87 and len(mse_names) == 122, "complete donor source populations")
    expected = {"basis-core3675/" + n for n in common_names}
    expected |= {"basis-mse3619/" + n for n in mse_names}
    expected |= TOP
    actual = {str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file()}
    need(lock["schema"] == "heptatorch.combined-core3692.complete-source-lock.v5" and
         set(lock["files"]) == expected and actual == expected | {"source-lock.json"},
         "exact closed216-file complete source population")
    inputs = {"source-lock.json": lock_raw}
    for name in sorted(expected):
        part = Path(name)
        need(not part.is_absolute() and ".." not in part.parts, "ordinary relative source path")
        raw = read(HERE / name)
        need(pin(raw) == lock["files"][name], "whole frozen source: " + name)
        inputs[name] = raw
    for name, want in common["files"].items():
        need(pin(inputs["basis-core3675/" + name]) == want, "every original common source byte")
    for name, want in mse["files"].items():
        need(pin(inputs["basis-mse3619/" + name]) == want, "every original MSE source byte")
    return inputs


def rejected(rows, count, message):
    need(len(rows) == count and all(row["status"] == "REJECTED" for row in rows), message)


def common_ancestors(inputs, parent, common, calls):
    """Reconstruct every original common ancestor from its frozen complete bodies."""
    old_core = module(HERE / "basis-core3675/basis-core3670/compose.py", "core3692_original_components")
    core_inputs = old_core.source_inputs()
    sources = {"saved3595": parent}
    for name, parent_name, size, digest, count, changed, added_count in old_core.STAGES:
        previous = sources[parent_name]
        functions = calls.functions(previous.decode())
        replacement = calls.functions(core_inputs["components/" + name + "/replace.hepta"].decode())
        added_raw = core_inputs["components/" + name + "/add.hepta"]
        additions = calls.functions(added_raw.decode()) if added_raw else {}
        need(set(replacement) == changed and len(additions) == added_count and
             not set(additions).intersection(functions), "whole original component function population")
        text = previous.decode()
        for function, body in replacement.items():
            need(text.count(functions[function]) == 1, "unique whole original component predecessor")
            text = text.replace(functions[function], body, 1)
        text += "".join(additions.values())
        data = text.encode()
        need(pin(data) == dict(bytes=size, sha256=digest) and len(calls.functions(text)) == count,
             "complete exact original common component: " + name)
        sources[name] = data
    base = calls.functions(parent.decode())
    text = parent.decode()
    for name in ("nan", "l1", "adagrad", "cumsum"):
        prefix = "prior-core3646/l1/" if name == "l1" else "components/" + name + "/"
        replacement = calls.functions(core_inputs[prefix + "replace.hepta"].decode())
        for function, body in replacement.items():
            need(text.count(base[function]) == 1, "complete prior3646 predecessor")
            text = text.replace(base[function], body, 1)
        text += core_inputs[prefix + "add.hepta"].decode()
    need(pin(text.encode()) == old_core.PRIOR_CORE, "entire original3646 source")
    sources["prior_core3646"] = text.encode()
    text = parent.decode()
    for name, *_ in old_core.STAGES:
        replacement = calls.functions(core_inputs["components/" + name + "/replace.hepta"].decode())
        for function, body in replacement.items():
            need(text.count(base[function]) == 1, "complete disjoint original3670 predecessor")
            text = text.replace(base[function], body, 1)
        text += core_inputs["components/" + name + "/add.hepta"].decode()
    need(pin(text.encode()) == old_core.SOURCE, "entire original3670 source")
    sources["prior_core3670"] = text.encode()
    nd_recipe = json.loads(inputs["basis-core3675/composition.json"])
    current = calls.functions(common.decode())
    previous = calls.functions(sources["nd"].decode())
    text = sources["nd"].decode()
    for name in nd_recipe["replaced_functions"]:
        need(text.count(previous[name]) == 1, "complete previous N-D math body")
        text = text.replace(previous[name], current[name], 1)
    text += "".join(current[name] for name in nd_recipe["added_functions"])
    need(pin(text.encode()) == nd_recipe["ND_successor"], "entire corrected N-D3618 source")
    sources["nd_logmath3618"] = text.encode()
    sources["common3675"] = common
    return sources


def whole_inverse(candidate, current, expected, calls, name):
    target = calls.functions(expected.decode())
    removed = [n for n in current if n not in target]
    restored = [n for n in target if current[n] != target[n]]
    text = candidate.decode()
    for n in reversed(removed):
        need(text.count(current[n]) == 1, "unique whole extra function in " + name)
        text = text.replace(current[n], "", 1)
    for n in reversed(restored):
        need(text.count(current[n]) == 1, "unique whole replacement in " + name)
        text = text.replace(current[n], target[n], 1)
    need(text.encode() == expected, "every original aggregate byte recovered: " + name)
    return dict(name=name, source=pin(expected), functions=len(target),
                removed_functions=removed, restored_functions=restored, complete_byte_inverse=True)


def compose(parent, output):
    need(output.resolve() != HERE and HERE not in output.resolve().parents,
         "fresh output must be outside the complete frozen source package")
    inputs = source_inputs()
    original = read(parent)
    need(pin(original) == PARENT, "whole exact Saved3595 root")
    output.mkdir(parents=True, exist_ok=False)
    core = module(HERE / "basis-core3675/compose.py", "core3692_complete_common")
    common, common_proof = core.compose(parent)
    need(pin(common) == COMMON and common_proof["source"] == COMMON and common_proof["functions"] == 3675 and
         common_proof["status"] == "PASS_COMPLETE_CORE3675_SOURCE_ONLY" and
         common_proof["all_inputs_unchanged"] and common_proof["complete_original_core_composer_executed"] and
         common_proof["complete_corrected_ND_composer_executed"] and
         len(common_proof["all_ten_whole_source_inverses"]) == 10 and
         all(row["complete_byte_inverse"] for row in common_proof["all_ten_whole_source_inverses"]),
         "complete original common source gate actually executed")
    rejected(common_proof["negative_controls"], 3, "all original common3675 controls")
    rejected(common_proof["complete_corrected_ND_negative_controls"], 16, "all corrected N-D controls")
    rejected(common_proof["complete_corrected_ND_source_proof"]["complete_original_ND_negative_controls"], 19,
             "all original N-D controls")
    rejected(common_proof["complete_original_core_source_proof"]["negative_controls"], 5,
             "all original common3670 controls")
    write(output / "common3675/aggregate.hepta", common)
    common_proof_pin = save(output / "common3675/source-admission.json", common_proof)
    need(common_proof_pin == dict(bytes=211272, sha256="edaa5bf4fbbab9306cb4945c9329951499b60010b978a3f2e5c818320712b5a6"),
         "entire original common source proof is unchanged")
    l1_module = module(HERE / "basis-mse3619/basis-mse3608/basis-l1-v3/compose.py", "core3692_complete_L1")
    l1, l1_proof = l1_module.compose(parent)
    need(pin(l1) == L1 and l1_proof["status"] == "PASS_COMPLETE_L1_SOURCE_ONLY" and
         l1_proof["functions"] == 3602 and l1_proof["whole_parent_byte_inverse"] and l1_proof["all_inputs_unchanged"],
         "complete original L1 parent source gate actually executed")
    rejected(l1_proof["negative_controls"], 3, "all original L1 source controls")
    l1_path = output / "l1_3602/aggregate.hepta"
    write(l1_path, l1)
    save(output / "l1_3602/source-admission.json", l1_proof)
    mse_module = module(HERE / "basis-mse3619/compose.py", "core3692_complete_MSE")
    mse, mse_proof = mse_module.compose(l1_path, output / "mse3619")
    need(pin(mse) == MSE and mse_proof["status"] == "PASS_COMPLETE_MSE_DEDICATED_GRAPH_SOURCE_ONLY" and
         mse_proof["functions"] == 3619 and mse_proof["whole_source_chain_byte_inverses"] and
         mse_proof["same_parent_edges_preserved"] and mse_proof["explicit_edge_slots"] == [0, 1] and
         mse_proof["actual_reduced_scalar_data_capacity"] and mse_proof["all_inputs_unchanged"],
         "complete original MSE source chain actually executed")
    rejected(mse_proof["negative_controls"], 3, "all original final MSE edge controls")
    rejected(mse_proof["source_chain"]["original3608"]["negative_controls"], 3, "all original MSE3608 controls")
    rejected(mse_proof["source_chain"]["core3617"]["negative_controls"], 3, "all original MSE core controls")
    rejected(mse_proof["source_chain"]["core3617"]["capacity_source_proof"]["negative_controls"], 4,
             "all original scalar capacity source controls")
    rejected(mse_proof["source_chain"]["contribution_hooks3619"]["negative_controls"], 5,
             "all original MSE contribution controls")
    mse_proof_pin = save(output / "mse3619/source-admission.json", mse_proof)
    need(mse_proof_pin == dict(bytes=82538, sha256="b79ba11480e0fd3f44acd122fd07f093e027632325e5a33bccb3b549120427aa"),
         "entire original MSE source proof is unchanged")
    checker = HERE / "basis-core3675/basis-core3670"
    C = module(checker / "basis-call-checker.py", "core3692_calls")
    S = module(checker / "basis-source-checker.py", "core3692_source")
    A = module(checker / "basis-ssa-slot-checker.py", "core3692_ssa")
    B = module(checker / "basis-dense-builder.py", "core3692_dense")
    old, base, donor = (C.functions(raw.decode()) for raw in (common, l1, mse))
    record = json.loads(inputs["composition.json"])
    need(record["common_parent"] == COMMON and record["shared_parent"] == PARENT and
         record["MSE_parent"] == L1 and record["MSE_source"] == MSE and record["functions"] == 3692 and
         record["expected_source_bytes"] == COMMON["bytes"] + MSE["bytes"] - L1["bytes"],
         "complete frozen composition ancestry and byte count")
    changed = [n for n in base if donor[n] != base[n]]
    added = [n for n in donor if n not in base]
    need(changed == record["replaced_functions"] and set(changed) == CHANGED and
         added == record["added_functions"] and len(added) == 17 and not set(added).intersection(old),
         "all five complete replacements and seventeen fresh functions")
    need(all(old[n] == base[n] for n in changed), "all five whole predecessors equal the current common core")
    for filename in ("mse-add.hepta", "mse-replace.hepta", "mse-original.hepta"):
        need(pin(inputs[filename]) == record["fragment_pins"][filename], "entire frozen function capture")
    need(inputs["mse-add.hepta"] == "".join(donor[n] for n in added).encode() and
         inputs["mse-replace.hepta"] == "".join(donor[n] for n in changed).encode() and
         inputs["mse-original.hepta"] == "".join(base[n] for n in changed).encode(),
         "all complete function captures equal the actual original donor reconstruction")
    for n in changed:
        need(pin(old[n].encode()) == record["original_functions"][n], "entire original common predecessor")
    for n in changed + added:
        need(pin(donor[n].encode()) == record["successor_functions"][n], "entire original MSE successor body")
    for value in (60121, 63280, 63281, 63282):
        need(re.search(r'\{"value"\s*:\s*' + str(value) + r'\}', common.decode()) is None,
             "new public opcode and graph tags are unused in current common source")
    text = common.decode()
    for n in changed:
        need(text.count(old[n]) == 1, "one complete common replacement")
        text = text.replace(old[n], donor[n], 1)
    text += "".join(donor[n] for n in added)
    candidate = text.encode()
    current = C.functions(text)
    need(len(candidate) == record["expected_source_bytes"] and len(current) == 3692 and
         set(current) == set(old) | set(added), "entire combined source and unique function population")
    need(all(current[n] == body for n, body in old.items() if n not in CHANGED),
         "all3670 other complete common functions unchanged")
    need(all(current[n] == donor[n] for n in changed + added), "all22 complete MSE bodies unchanged")

    aliases = {}
    for original_name, alias in record["aliases"].items():
        declaration = "fn " + alias + "("
        need(current[alias].count(declaration) == 1 and
             current[alias].replace(declaration, "fn " + original_name + "(", 1) == old[original_name],
             "entire previous common dispatch body retained: " + alias)
        aliases[alias] = dict(original=original_name, original_body=pin(old[original_name].encode()),
                             alias_body=pin(current[alias].encode()), complete_common_inverse=True)
    edit = record["record_body_edit"]
    need(edit["count"] == 1 and old["record_body"].count(edit["before"]) == 1 and
         current["record_body"].count(edit["after"]) == 1 and
         old["record_body"].replace(edit["before"], edit["after"], 1) == current["record_body"] and
         current["record_body"].replace(edit["after"], edit["before"], 1) == old["record_body"],
         "entire record body has only the original MSE selected-tag addition")
    dependencies = json.loads(inputs["basis-mse3619/basis-hooks/dependencies.json"])["functions"]
    need(len(dependencies) == 28 and all(current[n] == donor[n] for n in dependencies),
         "all28 complete final MSE contribution dependencies retain donor bodies")
    # Every pre-existing common function outside the five proven wrappers is
    # preserved above, including both optimizer routes and all corrected N-D math.
    rmsprop = [n for n in old if n.startswith("rmsprop_math_")]
    need(len(rmsprop) == 16 and all(current[n] == old[n] for n in rmsprop),
         "all16 original RMSprop mathematics bodies")
    adagrad = [n for n in old if n.startswith("owned_adagrad_") or n in
               {"adagrad_previous_owned_optimizer_command", "adagrad_previous_optimizer_audit_record",
                "owned_optimizer_command", "optimizer_audit_record"}]
    need(len(adagrad) == 40 and all(current[n] == old[n] for n in adagrad),
         "all40 complete Adagrad helpers and routing bodies")
    for n in ("native_softmax_backward_add_f32", "classweight3471_backward",
              "classnll3410_backward", "softmax_group", "softmax_forward_group", "back_softmax_group"):
        need(current[n] == old[n], "entire current NaN and N-D math preserved")
    sources = common_ancestors(inputs, original, common, C)
    need(sources["l1"] == l1, "MSE parent equals the complete independently reconstructed common L1 ancestor")
    sources["mse3608"] = read(output / "mse3619/basis3608/aggregate.hepta")
    sources["mse_core3617"] = read(output / "mse3619/core3617/aggregate.hepta")
    sources["mse_hooked3619"] = read(output / "mse3619/hooked3619/aggregate.hepta")
    sources["mse3619"] = mse
    inverses = [whole_inverse(candidate, current, data, C, name) for name, data in sources.items()]
    need(len(inverses) == 15, "all15 direct whole-source inverses actually executed")
    dense = B.parse_source(candidate)
    need(dense["functions"] == 3692 and {n: body.decode() for n, body in dense["definitions"].items()} == current,
         "unchanged original dense parser consumes every combined byte")
    highest = 0
    for name, body in current.items():
        S.check_function(name, body.encode())
        slot = A.highest_slot(body.encode())
        need(slot <= 2047, "original SSA ceiling: " + name)
        highest = max(highest, slot)
    calls = C.check_calls(old, current)
    controls = []

    def reject(name, callback):
        try:
            callback()
        except ValueError as error:
            controls.append(dict(name=name, status="REJECTED", error=str(error)))
        else:
            raise ValueError("corrupted combined source admitted: " + name)

    reject("duplicate_combined_MSE_helper",
           lambda: B.parse_source(candidate + current["mse3608_gradient_word"].encode()))
    missing = dict(current)
    del missing["mse3608_backward"]
    reject("missing_combined_MSE_backward", lambda: C.check_calls(old, missing))
    wrong = dict(current)
    actual_call = 'call(element_s,element_b,m26,m38) {"function":"incoming_gadd_second"}'
    need(wrong["mse3608_backward"].count(actual_call) == 1, "real original MSE second-edge ABI target")
    wrong["mse3608_backward"] = wrong["mse3608_backward"].replace(actual_call,
        'call(element_s,element_b,m26) {"function":"incoming_gadd_second"}', 1)
    reject("wrong_combined_MSE_second_edge_ABI", lambda: C.check_calls(old, wrong))
    alias = current["mse3608_previous_partial_apply_node"]
    changed_alias = alias.replace('{"function":"classnll3410_backward"}',
                                 '{"function":"classnll3410_previous_partial_apply_node"}', 1)
    need(changed_alias != alias, "actual inherited N-D fallback mutation")
    reject("lost_current_ND_backward_fallback", lambda: need(
        changed_alias.replace("fn mse3608_previous_partial_apply_node(", "fn partial_apply_node(", 1) ==
        old["partial_apply_node"], "complete inherited N-D fallback changed"))
    altered_optimizer = current["owned_optimizer_command"] + "\n"
    reject("changed_current_Adagrad_dispatcher",
           lambda: need(altered_optimizer == old["owned_optimizer_command"], "complete original optimizer routing changed"))
    rejected(controls, 5, "all new combined source controls")
    # Report changed shared dependencies rather than transferring the standalone
    # MSE qualification to a different full source.
    call_targets = {n: set(re.findall(r'\{"function":"([A-Za-z0-9_]+)"\}', body)) for n, body in current.items()}
    roots = ["mse3602_tensor", "mse3608_backward"]
    reachability = {}
    for root in roots:
        seen = set(); pending = [root]
        while pending:
            name = pending.pop()
            if name in seen or name not in current:
                continue
            seen.add(name)
            pending.extend(call_targets[name] - seen)
        shared_changes = sorted(n for n in seen if n in donor and current[n] != donor[n])
        reachability[root] = dict(reachable_functions=len(seen), changed_shared_functions={
            n: dict(standalone_MSE=pin(donor[n].encode()), retained_common=pin(current[n].encode()))
            for n in shared_changes}, numerical_effects_not_assumed=True)
    saved = C.functions(original.decode())
    from_saved = sorted(n for n in saved if saved[n] != current[n])
    new_from_saved = [n for n in current if n not in saved]
    need(len(from_saved) == 21 and len(new_from_saved) == 97, "complete Saved3595 change population")
    for name, before in inputs.items():
        need(read(HERE / name) == before, "all complete source inputs unchanged")
    need(read(parent) == original, "whole original Saved3595 source unchanged")
    write(output / "aggregate.hepta", candidate)
    proof = dict(
        schema="heptatorch.combined-core3692.source.v5",
        status="PASS_COMPLETE_CORE3692_SOURCE_ONLY", parent=PARENT,
        previous_common_core=COMMON, standalone_MSE=MSE, source=pin(candidate), functions=3692,
        new_replaced_functions=changed, new_added_functions=added, unchanged_common_functions=3670,
        all22_MSE_body_identities={n: pin(current[n].encode()) for n in changed + added},
        replaced_functions=from_saved, added_functions=new_from_saved, unchanged_Saved3595_functions=3574,
        complete_common_source_proof=common_proof, complete_L1_source_proof=l1_proof,
        complete_MSE_source_proof=mse_proof, common_proof_identity=common_proof_pin,
        MSE_proof_identity=mse_proof_pin, complete_209_frozen_donor_files_unchanged=True,
        all_fifteen_whole_source_inverses=inverses, whole_parent_byte_inverse=True,
        complete_four_common_fallback_inverses=aliases, whole_record_body_single_edit_inverse=True,
        all28_MSE_contribution_dependencies_unchanged=True, all40_Adagrad_bodies_unchanged=True,
        all16_RMSprop_math_bodies_unchanged=True, both_common_NaN_corrections_unchanged=True,
        all_corrected_ND_math_bodies_unchanged=True, shared_MSE_reachability=reachability,
        complete_original_common_composer_executed=True, complete_original_L1_composer_executed=True,
        complete_original_MSE_composer_executed=True, all_original_source_controls_reexecuted=True,
        negative_controls=controls, complete_call_ABI_and_DAG=calls,
        dense_envelope={n: dense[n] for n in ("functions", "blocks", "instructions")},
        highest_SSA_slot=highest, original_SSA_ceiling=2047, original_max_block_arguments=16,
        public_MSE_opcode=60121, MSE_graph_tags=[63280, 63281, 63282], explicit_MSE_edge_slots=[0, 1],
        source_inputs={n: pin(b) for n, b in sorted(inputs.items())}, all_inputs_unchanged=True,
        source_inputs_only=True, native_compilation_executed=False, fixed_torch_reference_executed=False,
        numerical_tests_executed=False, numerical_qualification_transferred=False,
        old14_field_Owner_qualification_complete=False, full_PyTorch_rewrite_complete=False,
        original_link_and_numerical_failure_evidence_retained=True,
    )
    return candidate, proof


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "invoke Python -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    candidate, proof = compose(args.parent, args.output)
    proof_pin = save(args.output / "source-admission.json", proof)
    print(json.dumps(dict(status=proof["status"], source=pin(candidate), functions=3692,
                         complete_source_inverses=15, source_proof=proof_pin)), flush=True)


if __name__ == "__main__":
    main()
