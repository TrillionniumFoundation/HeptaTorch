#!/usr/bin/env python3
"""Complete SOURCE-only Pool rank-four projection after the fixed Conv parameter chain."""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import os
import stat
import sys
import types
from pathlib import Path

PREFIX = "continuation/main_f32_current86_pool_rank4_v1"
SCHEMA = "heptatorch.main-f32-current86.pool-rank4.input.v1"
PROFILE = "main-f32-current86-adamw-fourteen-conv-remaining-cfg9-parameters-pool-rank4-public-source-v1"
PARENT = {"path":"continuation/main_f32_current86_conv_parameters_v1/apply_source.py","blob_sha":"627df7bc715cf43a6cfef098e65c0136b440b842","bytes":34773,"sha256":"883f6e957b9ecce418ae666a14af530f491b280eaaf613bc2acc22b661424a35"}
PARENT_INPUT = {"path":"continuation/main_f32_current86_conv_parameters_v1/input.json","blob_sha":"a18ec8c5267a73e1429869783f2bbb9c76ab1955","bytes":170364,"sha256":"4fb70539cc5242fd172455e9d6e78ae06c293f106717fc61e51280bd17b89808"}
SOURCE = "tools/current_runtime/source/"
RUNTIME = SOURCE + "runtime.hepta"
MANIFEST = SOURCE + "manifest.json"
BUILDER = "tools/current_runtime/build.py"
TARGET = "pool2d"
HELPER = TARGET

def require(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def initial_read(path, pin):
    require(not path.is_symlink() and path.is_file(), "regular initial file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
              "st_mtime_ns", "st_ctime_ns")
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
            and all(getattr(before, k) == getattr(after, k)
                    == getattr(path.lstat(), k) for k in fields),
            "initial complete file remained fixed")
    require(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
            "complete fixed initial program identity")
    return raw


def module(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value


def bind(repository, input_path, input_sha256):
    root = Path(repository).resolve(strict=True)
    path = root / PARENT["path"]
    P = module(initial_read(path, PARENT), path, "complete_Conv_parameters_parent")
    parameters_binding = P.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])
    require(len(parameters_binding) == 6 and parameters_binding[0] == root,
            "complete original six-slot Conv parameter binding")
    R = parameters_binding[2]
    path = Path(input_path).resolve(strict=True)
    require(path == R.relative(root, PREFIX + "/input.json"),
            "fixed independent Pool rank-four input")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "complete input SHA")
    I = R.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE
            and R.same(I["parent_program"], PARENT)
            and R.same(I["parent_input"], PARENT_INPUT),
            "complete fixed Conv parameter parent and independent SOURCE profile")
    program = R.relative(root, I["program"]["path"])
    R.complete(program, I["program"])
    require(program.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "executing fixed complete Pool producer")
    paths = [p["path"] for p in I["files"]]
    require(len(paths) == len(set(paths)) == I["file_count"]
            and sum(p["bytes"] for p in I["files"]) == I["full_file_bytes"]
            and sum(p["path"].endswith(".py") for p in I["files"]) == I["python_files"],
            "complete declared runtime census")
    for pin in I["files"]:
        R.complete(R.relative(root, pin["path"]), pin)
    return root, P, R, parameters_binding, I, input_fact


def read_capsule(root, A, R, D, facts):
    item = D["original_capsule"]
    prefix = item["prefix"]
    raws = {path[len(prefix):]: A.fixed(root, R, pin, facts)
            for path, pin in item["files"].items() if path.startswith(prefix)}
    require(len(raws) == len(item["files"]) == 29,
            "all29 complete original Pool capsule files")
    E = R.decode(raws["SOURCE_INDEX.json"])
    require(R.same(E["limits"], R.LIMITS) and len(E["limits"]) == 14
            and set(E["variants"]) == {"legacy-pool-rank4"},
            "fixed original Pool variant and all14 original limits")
    V = E["variants"]["legacy-pool-rank4"]
    require(set(V["changed"]) == {TARGET}
            and V["changed"][TARGET]["owner"] == "scan3920v1_19"
            and V["functions"] == 4375 and V["external_calls"] == 24007
            and V["behavior_qualified"] is False,
            "historical standalone capsule scope remains distinct from current source")
    G = A.module(raws[V["transform"]["path"]], root / prefix / V["transform"]["path"],
                 "fixed_original_Pool_rank4_projection")
    J = A.module(raws["rebuild.py"], root / prefix / "rebuild.py",
                 "fixed_historical_Pool_rank4_reader")
    for key in ("index", "transform", "rebuild", "original_transform", "rebuild_template"):
        pin = item[key]
        require(A.fixed(root, R, pin, facts) == raws[pin["path"][len(prefix):]],
                "complete fixed original Pool program")
    inv = R.decode(raws[V["transform_inverse"]["path"]])
    original = raws[V["original_transform"]["path"]].decode("utf-8")
    current = raws[V["transform"]["path"]].decode("utf-8")
    require(inv["whole_before"] == original and inv["whole_after"] == current
            and current.count(inv["exact_call_after"]) == 1
            and current.count(inv["appended_scope_function"] + "def apply(before,spec):") == 1,
            "complete original Pool transform inverse endpoints")
    restored = current.replace(inv["exact_call_after"], inv["exact_call_before"], 1).replace(
        inv["appended_scope_function"] + "def apply(before,spec):", "def apply(before,spec):", 1)
    forward = original.replace(inv["exact_call_before"], inv["exact_call_after"], 1).replace(
        "def apply(before,spec):", inv["appended_scope_function"] + "def apply(before,spec):", 1)
    require(restored == original and forward == current,
            "whole original Pool prefix extension forward and inverse")
    inverse = R.decode(raws[E["rebuild_inverse"]["path"]])
    template = raws[E["rebuild_template"]["path"]]
    require(J.pin(template) == inverse["before"]
            and J.pin(raws["rebuild.py"]) == inverse["after"]
            and len(inverse["edits"]) == 10,
            "complete historical Pool rebuild endpoints")
    work = template
    for edit in inverse["edits"]:
        before, after = edit["before"].encode(), edit["after"].encode()
        require(work.count(before) == 1, "unique historical Pool rebuild change")
        work = work.replace(before, after, 1)
    require(work == raws["rebuild.py"], "whole historical Pool rebuild forward")
    for edit in reversed(inverse["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        require(work.count(after) == 1, "unique historical Pool rebuild inverse")
        work = work.replace(after, before, 1)
    require(work == template, "whole historical Pool rebuild inverse")
    return item, E, V, raws, G, J


def project_pool(R, capsule, before):
    _, _, V, raws, G, J = capsule
    row = V["changed"][TARGET]
    require(before == raws[row["before"]["path"]],
            "complete current Pool body equals original before")
    generated, proof = G.apply(before, dict(name=TARGET, gate="b14", tensor_parameters=["v2"]))
    require(generated == raws[row["after"]["path"]]
            and J.enc(proof) == raws[V["effect"]["path"]]
            and R.same(R.decode(J.enc(proof)), R.decode(raws[V["effect"]["path"]])),
            "actual original Pool apply and whole original effect proof")
    scope = R.decode(raws[V["scope"]["path"]])
    require(J.enc(proof["F32_gate"])
            == J.enc(scope["unchanged_literal_zero_valid_f32_and_rank4_test"]),
            "complete original arbitrary-validity and rank-four prefix proof")
    return generated, proof


def construct(root, P, R, parameters_binding, I, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output, remaining_output,
              parameters_output):
    parent = P.read_source(*parameters_binding, recovery_output, source_output,
                           client_output, adamw_output, fourteen_output, conv_output,
                           remaining_output, parameters_output)
    require(parent["status"] == "PASS_COMPLETE_STOPPED_CONV_PARAMETERS_PUBLIC_SOURCE_READBACK"
            and parent["public_source_merge_complete"] is True
            and parent["qualification_transferred"] is False,
            "complete original Conv parameter SOURCE and public14 readback")
    A = parameters_binding[3][3][3][1]
    facts = {}
    D = R.decode(A.fixed(root, R, I["derivation"], facts))
    PD = R.decode(A.fixed(root, R, D["parent_derivation"], facts))
    require(D["profile"] == PROFILE and R.same(D["parent_program"], PARENT)
            and R.same(D["parent_input"], PARENT_INPUT)
            and R.same(PD["source82_after"], D["source82_before"])
            and R.same(PD["client14"], D["client14"])
            and R.same(PD["after_runtime"], D["before_runtime"])
            and R.same(parent["report"]["value"]["source_runtime"], D["before_runtime"])
            and R.same(parent["report"]["value"]["whole_client14"], D["client14"]),
            "exact complete Conv parameter source82 and separate current14")
    before = A.whole_tree(R, parameters_output / "source82", D["source82_before"])
    client = A.whole_tree(R, parameters_output / "client14", D["client14"])
    require(len(before) == 82 and len(client) == 14
            and set(before) == set(D["source82_after"]), "exact complete source and client domains")
    for row in PD["after_files"]:
        require(A.fixed(root, R, row["pin"], facts) == before[row["source_path"]],
                "all complete Conv parameter after files retained as fixed inputs")
    require(R.same(I["source_runtime"], D["after_runtime"])
            and R.same(I["source_counts"], D["after_counts"])
            and R.same(I["source82"], D["source82_after"])
            and R.same(I["client14"], D["client14"])
            and R.same(I["original14_limits"], D["original14_limits"])
            and R.same(D["original14_limits"], R.LIMITS),
            "complete declared Pool output identities, census and14 limits")
    capsule = read_capsule(root, A, R, D, facts)
    B = A.module(before[BUILDER], parameters_output / "source82" / BUILDER,
                 "unchanged_Pool_source_builder")
    require(R.same(B.LIMITS, R.LIMITS) and len(B.LIMITS) == 14,
            "unchanged complete builder and all14 limits")
    parsed = B.parse_source(before[RUNTIME])
    original = parsed["definitions"][TARGET]
    projected, proof = project_pool(R, capsule, original)
    require(R.same(identity(original), D["changed_function"]["before"])
            and R.same(identity(projected), D["changed_function"]["after"]),
            "complete actual Pool predecessor and projected body identities")
    after = dict(before)
    for rel in (RUNTIME, D["changed_function"]["source_path"]):
        after[rel] = A.replace_whole(after[rel], original, projected, "complete Pool projection")
    manifest = copy.deepcopy(R.decode(before[MANIFEST]))
    manifest["name"] += D["manifest_name_suffix"]
    for k in ("functions", "blocks", "instructions"):
        manifest["runtime"][k] = D["after_counts"][k]
    manifest["runtime"]["sha256"] = identity(after[RUNTIME])["sha256"]
    for unit in manifest["units"]:
        unit["sha256"] = identity(after[SOURCE + unit["path"]])["sha256"]
    after[MANIFEST] = R.encode(manifest)
    require(R.same({n: identity(b) for n, b in after.items()}, D["source82_after"])
            and R.same({n: identity(b) for n, b in client.items()}, D["client14"]),
            "all complete projected82 and unchanged14 identities")
    for row in D["after_files"]:
        require(A.fixed(root, R, row["pin"], facts) == after[row["source_path"]],
                "candidate source equals fixed whole after file")
    require(sorted(n for n in before if before[n] != after[n])
            == sorted(D["changed_source_paths"])
            and len(D["changed_source_paths"]) == 3
            and sum(before[n] == after[n] for n in before) == 79,
            "one unit plus runtime and manifest;79 other source files unchanged")
    inverse = dict(after)
    for rel in (RUNTIME, D["changed_function"]["source_path"]):
        inverse[rel] = A.replace_whole(inverse[rel], projected, original, "complete Pool inverse")
    im = copy.deepcopy(R.decode(after[MANIFEST]))
    require(im["name"].endswith(D["manifest_name_suffix"]), "exact Pool manifest suffix")
    im["name"] = im["name"][:-len(D["manifest_name_suffix"])]
    for k in ("functions", "blocks", "instructions"):
        im["runtime"][k] = D["before_counts"][k]
    im["runtime"]["sha256"] = identity(inverse[RUNTIME])["sha256"]
    for unit in im["units"]:
        unit["sha256"] = identity(inverse[SOURCE + unit["path"]])["sha256"]
    inverse[MANIFEST] = R.encode(im)
    require(inverse == before, "all82 complete source bytes inverse to Conv parameter parent")
    return before, after, client, D, capsule, parent, facts, proof


def verify_typed(R, G, parsed, names):
    rows = []
    for name in names:
        body = parsed["definitions"][name]
        head, entry, blocks = G.parse(body, name)
        _, environments = G.typed(blocks)
        dom = G.dominators(blocks, entry)
        signature = parsed["signatures"][name]
        require(tuple(t.encode() for _, t in blocks[entry]["params"]) == signature[0]
                and signature[1] == (b"u64",), "complete original entry/result ABI")
        calls = []
        for block_name, block in blocks.items():
            env = environments[block_name]
            for line in block["lines"][:-1]:
                _, result, opcode, args, annotation = G.operation(line)
                if opcode != "call":
                    continue
                target = R.decode(annotation.encode())["function"]
                require(target in parsed["signatures"], "complete call target")
                sig = parsed["signatures"][target]
                types_ = tuple(env[a].encode() for a in args)
                require(types_ == sig[0] and (result.encode(),) == sig[1]
                        and set(sig[2]).issubset(set(signature[2])),
                        "all complete call argument/result/effect contracts")
                calls.append({"block": block_name, "function": target,
                              "arguments": [t.decode() for t in types_], "returns": result})
        rows.append({"name": name, "whole_function": identity(body),
                     "blocks": len(blocks), "dominators": dom,
                     "complete_call_ABIs": calls, "SSA_edge_and_return_types": True})
    require(len(rows) == 1 and names == [HELPER], "the same complete Pool function")
    return rows


def verify_hia(root, A, R, B, before, after, D, capsule, effect, old_state, new_state):
    old_raw, old_units, old_summary, old_external = old_state
    new_raw, new_units, new_summary, new_external = new_state
    for summary, external, expected in ((old_summary, old_external, D["before_counts"]),
                                        (new_summary, new_external, D["after_counts"])):
        require(all(summary[k] == expected[k] for k in ("functions", "blocks", "instructions"))
                and summary["units_planned"] == expected["units"]
                and external == expected["external_calls"], "complete actual Pool SOURCE census")
    require(old_external == 24242 and new_external == 24239
            and old_summary["blocks"] - new_summary["blocks"] == 11
            and old_summary["instructions"] - new_summary["instructions"] == 10,
            "current-source counts retain the exact original local projection deltas")
    old, new = B.parse_source(old_raw), B.parse_source(new_raw)
    old_owners = {n: u["name"] for u, _, p in old_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    new_owners = {n: u["name"] for u, _, p in new_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    require(old_owners == new_owners and old["signatures"] == new["signatures"]
            and len(old["definitions"]) == len(new["definitions"]) == 4396
            and list(old["definitions"]) == list(new["definitions"])
            and old_owners[TARGET] == "scan3920v1_19",
            "all4396 original function signatures, order and owners preserved")
    item, E, V, raws, G, J = capsule
    row = V["changed"][TARGET]
    require(row["owner"] == old_owners[TARGET]
            and row["typed_ABI"] == repr(old["signatures"][TARGET])
            and old["definitions"][TARGET] == raws[row["before"]["path"]]
            and new["definitions"][TARGET] == raws[row["after"]["path"]],
            "complete original Pool scope, typed ABI and whole endpoints")
    for name, raw in old["definitions"].items():
        require(raw.split(b"\n", 1)[0] == new["definitions"][name].split(b"\n", 1)[0],
                "all original complete function headers")
        if name != TARGET:
            require(raw == new["definitions"][name], "all4395 other complete runtime functions")
    generated, proof = G.apply(old["definitions"][TARGET],
                               dict(name=TARGET, gate="b14", tensor_parameters=["v2"]))
    scope = R.decode(raws[V["scope"]["path"]])
    require(generated == new["definitions"][TARGET]
            and J.enc(proof) == J.enc(effect) == raws[V["effect"]["path"]],
            "original Pool projection independently recomputed with full effect bytes")
    require(J.enc(proof["F32_gate"])
            == J.enc(scope["unchanged_literal_zero_valid_f32_and_rank4_test"]),
            "complete original arbitrary prefix contract")
    require(proof["before_blocks"] == 45 and proof["after_blocks"] == 34
            and proof["after_nonterminator_instructions"] - proof["before_nonterminator_instructions"] == -10
            and proof["pure_removed_blocks"] == ["b16", "b18", "b22", "b34"]
            and proof["duplicate_terminal_aliases"] == {
                "b19": "b13", "b23": "b11", "b25": "b1", "b27": "b13",
                "b29": "b1", "b37": "b1", "b43": "b1"}
            and proof["complete_function_inverse"]
            and proof["all_non_F32_prefix_and_other_blocks_whole_bytes_unchanged"]
            and proof["dynamic_memory_FP_error_and_checked_operation_order_preserved"],
            "all original transparent-CFG effect predicates retained")
    head, entry, old_blocks = G.parse(old["definitions"][TARGET], TARGET)
    new_head, new_entry, new_blocks = G.parse(generated, TARGET)
    require(head == new_head and entry == new_entry == "b0",
            "complete entry and ABI unchanged")
    G.typed(old_blocks)
    G.typed(new_blocks)
    prefix = G.pool_rank4_prefix_proof(old["definitions"][TARGET], old_blocks, entry, "b14")
    require(J.enc(prefix) == J.enc(proof["F32_gate"]),
            "actual original rank-four prefix proof called on the current complete body")
    protected = sorted(n for n in old_blocks if "b14" not in G.dominators(old_blocks, entry)[n])
    require(protected == scope["all_non_rank4_success_blocks_whole_unchanged"]
            and set(protected) == {"b" + str(i) for i in range(14)},
            "all original b0 through b13 protected blocks")
    for name in protected:
        require(old_blocks[name] == new_blocks[name],
                "whole original non-rank-four-success block retained")
    require(set(scope["full_guards"]) == {"tensor_dtype", "valid", "valid_f32"},
            "exact three original guard functions")
    for name, expected in scope["full_guards"].items():
        require(J.get(root / item["prefix"], expected)
                == old["definitions"][name] == new["definitions"][name],
                "complete original guard body retained")
    callers = sorted(name for name, body in old["definitions"].items()
                     if TARGET.encode() in B.CALL.findall(body))
    require(callers == scope["actual_all_callers"] == ["softmin_protocol_previous_command"],
            "all current aggregate callers equal the complete original caller roster")
    caller = callers[0]
    require(J.get(root / item["prefix"], scope["complete_actual_caller"])
            == old["definitions"][caller] == new["definitions"][caller]
            and scope["actual_owner"] == new_owners[TARGET],
            "whole original caller and owner retained")
    all_unit_callers = []
    for unit, _, parsed in new_units:
        for name, body in parsed["definitions"].items():
            count = B.CALL.findall(body).count(TARGET.encode())
            if count:
                require(name == caller and body == new["definitions"][caller],
                        "all64 units contain only the original complete Pool caller")
                all_unit_callers.append({"owner": unit["name"], "function": name,
                                         "count": count, "whole": identity(body),
                                         "ABI": repr(parsed["signatures"][name])})
    require(len(all_unit_callers) == 1
            and all_unit_callers[0]["count"] == B.CALL.findall(old["definitions"][caller]).count(TARGET.encode()),
            "complete all64 caller count and whole ABI binding")
    require(set(B.CALL.findall(generated)) == set(B.CALL.findall(old["definitions"][TARGET]))
            and len(B.CALL.findall(old["definitions"][TARGET])) == 67
            and len(B.CALL.findall(generated)) == 64,
            "all call targets preserved; exact original three duplicated call sites folded")
    for row in D["original9_current86_changes"]:
        require(R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "all nine current86 whole repairs preserved")
    for row in D["retained_remaining9_functions"]:
        require(R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "all nine whole remaining-CFG repairs preserved")
    require(R.same(identity(new["definitions"][D["retained_Conv_parameter_function"]["name"]]),
                   D["retained_Conv_parameter_function"]["identity"])
            and old["definitions"]["reduce"] == new["definitions"]["reduce"]
            and before[D["whole_fourteen_Silu_unit"]["source_path"]]
            == after[D["whole_fourteen_Silu_unit"]["source_path"]],
            "complete Conv parameter, AdamW and fourteen-forward repairs retained")
    old_maps = {u["name"]: (u, raw, p) for u, raw, p in old_units}
    new_maps = {u["name"]: (u, raw, p) for u, raw, p in new_units}
    require(list(old_maps) == list(new_maps) and len(old_maps) == 64,
            "all64 original module names and order")
    changed_units = []
    for name, (_, raw, parsed) in old_maps.items():
        _, following, follow = new_maps[name]
        require(parsed["imports"] == follow["imports"]
                and parsed["exports"] == follow["exports"]
                and parsed["signatures"] == follow["signatures"],
                "all64 complete imports, exports and typed ABI retained")
        if raw != following:
            changed_units.append(name)
    require(changed_units == ["scan3920v1_19"]
            and R.same(old_summary["module_dependencies"], new_summary["module_dependencies"])
            and R.same(new_summary["module_dependencies"], D["module_plan"]["dependencies"]),
            "one changed unit,63 complete original units and all module edges preserved")
    typed = {"before": verify_typed(R, G, old, [TARGET]),
             "after": verify_typed(R, G, new, [TARGET])}
    J.verify_history(root / item["prefix"], V)
    return {"source_summary": new_summary, "external_calls": new_external,
            "all4396_old_ABIs_and_owners_preserved": True,
            "all4395_other_functions_whole_unchanged": True,
            "all63_other_units_whole_unchanged": True,
            "all_original_current86_AdamW_fourteen_Conv_CFG9_parameter_repairs_preserved": True,
            "all64_imports_exports_and_module_edges_preserved": True,
            "actual_original_projection": "TRANSFORM.apply",
            "complete_original_effect": identity(J.enc(proof)),
            "complete_original_rank4_prefix": R.decode(J.enc(prefix)),
            "complete_original_scope": scope, "actual_all64_callers": all_unit_callers,
            "typed_complete_states": typed,
            "original_verify_history_called": True,
            "original8_history_records_1failure_and_2rejected_options_preserved": True,
            "original14_limits": B.LIMITS, "source_bytes_removed": 1427,
            "native_image_size_not_measured": True}



def calculate(root, P, R, parameters_binding, I, input_fact, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output, remaining_output,
              parameters_output, output):
    before, after, client, D, capsule, parent, facts, effect = construct(
        root, P, R, parameters_binding, I, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output)
    A = parameters_binding[3][3][3][1]
    files = {**{("source82", n): b for n, b in after.items()},
             **{("client14", n): b for n, b in client.items()}}
    expected = sorted(domain + "/" + name for domain, name in files)
    require(R.inventory(output) in (expected, sorted(expected + ["REPORT.json"])),
            "exact96 complete Pool source and client products")
    outputs = []
    for (domain, name), body in sorted(files.items()):
        raw, fact = R.complete(R.relative(output, domain + "/" + name))
        require(raw == body, "complete physical candidate equals derived bytes")
        outputs.append(fact)
    B = A.module(after[BUILDER], output / "source82" / BUILDER,
                 "Pool_rank4_unchanged_builder")
    require(before[BUILDER] == after[BUILDER] and R.same(B.LIMITS, R.LIMITS)
            and len(B.LIMITS) == 14, "unchanged complete builder and14 limits")
    prior = A.check_sources(B, R, parameters_output / "source82", before)
    candidate = A.check_sources(B, R, output / "source82", after)
    proof = verify_hia(root, A, R, B, before, after, D, capsule, effect, prior, candidate)
    C = parameters_binding[3][3][3][3][1]
    for name, raw in client.items():
        compile(raw, name, "exec")
    imports = C.import_complete_client(R, output, D["client14"])
    require(R.same(imports, parent["report"]["value"]["actual_python_source_import"]),
            "complete current14 import/export facts unchanged")
    return {"schema": "heptatorch.main-f32-current86.pool-rank4.report.v1",
            "status": "PASS_COMPLETE_POOL_RANK4_PUBLIC_SOURCE_ONLY",
            "profile": PROFILE, "input": input_fact, "derivation": I["derivation"],
            "parent_Conv_parameters_source_readback": parent,
            "source_runtime": D["after_runtime"], "source_checks": proof,
            "source82_count": 82, "source82_changed": 3, "source82_unchanged": 79,
            "whole_client14": D["client14"], "client14_count": 14,
            "all14_clients_whole_unchanged": True, "actual_python_source_import": imports,
            "fixed_input_facts": [facts[k] for k in sorted(facts)], "output_facts": outputs,
            "public_source_merge_complete": True, "cold_build_executed": False,
            "native_executed": False, "Torch_executed": False,
            "numerical_qualification": False, "compatibility_qualification": False,
            "qualification_transferred": False,
            "independent_capsule_image_savings_transferred": False,
            "source_units_are_not_image_link_qualification": True, "refs_written": False}


def read_source(root, P, R, parameters_binding, I, input_fact, recovery_output, source_output,
                client_output, adamw_output, fourteen_output, conv_output, remaining_output,
                parameters_output, output):
    raw, fact = R.complete(output / "REPORT.json")
    value = calculate(root, P, R, parameters_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, output)
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "complete independent Pool report bytes and whole JSON value")
    return {"status": "PASS_COMPLETE_STOPPED_POOL_RANK4_PUBLIC_SOURCE_READBACK",
            "report": {"fact": fact, "value": value}, "profile": PROFILE,
            "public_source_merge_complete": True, "native_executed": False,
            "Torch_executed": False, "numerical_qualification": False,
            "compatibility_qualification": False, "qualification_transferred": False}


def run_source(root, P, R, parameters_binding, I, input_fact, recovery_output, source_output,
               client_output, adamw_output, fourteen_output, conv_output, remaining_output,
               parameters_output, output):
    require(not output.exists() and not output.is_symlink()
            and all(base != output and base not in output.parents and output not in base.parents
                    for base in (root, recovery_output, source_output, client_output,
                                 adamw_output, fourteen_output, conv_output, remaining_output,
                                 parameters_output)),
            "fresh independent output outside all verified source/client trees")
    _, source, client, _, _, _, _, _ = construct(
        root, P, R, parameters_binding, I, recovery_output, source_output,
        client_output, adamw_output, fourteen_output, conv_output, remaining_output,
        parameters_output)
    output.mkdir(parents=True)
    for domain, values in (("source82", source), ("client14", client)):
        for name, raw in sorted(values.items()):
            R.write_new(R.relative(output, domain + "/" + name), raw)
    value = calculate(root, P, R, parameters_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, output)
    R.write_new(output / "REPORT.json", R.encode(value))
    return read_source(root, P, R, parameters_binding, I, input_fact, recovery_output,
                       source_output, client_output, adamw_output, fourteen_output,
                       conv_output, remaining_output, parameters_output, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "input", "input-sha256", "recovery-output", "source-output",
                 "client-output", "adamw-output", "fourteen-output", "conv-output",
                 "remaining-output", "parameters-output", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    args = parser.parse_args()
    bound = bind(args.repository, args.input, args.input_sha256)
    previous = [Path(getattr(args, name)).resolve(strict=True)
                for name in ("recovery_output", "source_output", "client_output",
                             "adamw_output", "fourteen_output", "conv_output",
                             "remaining_output", "parameters_output")]
    output = Path(args.output).resolve()
    result = (run_source if args.mode == "run" else read_source)(*bound, *previous, output)
    sys.stdout.buffer.write(bound[2].encode(result))


if __name__ == "__main__":
    main()
