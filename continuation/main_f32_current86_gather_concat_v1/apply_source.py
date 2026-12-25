#!/usr/bin/env python3
"""Complete SOURCE-only Gather/Concat CFG projection after fixed Dropout and IndexedAdd."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import stat
import sys
import types
from pathlib import Path

PREFIX = "continuation/main_f32_current86_gather_concat_v1"
SCHEMA = "heptatorch.main-f32-current86.gather-concat.input.v1"
PROFILE = "main-f32-current86-adamw-fourteen-conv-remaining-cfg9-parameters-pool-rank4-dropout-indexedadd-gather-concat-public-source-v1"
PARENT = {"path":"continuation/main_f32_current86_dropout_indexedadd_cfg_v1/apply_source.py","blob_sha":"ae8517d995305ec0594ce6b7765e437d5de08fc5","bytes":34561,"sha256":"cb052b981700143ec10b03aa9550f7b4fd4c280dfc3289cdd17f808d74edc79b"}
PARENT_INPUT = {"path":"continuation/main_f32_current86_dropout_indexedadd_cfg_v1/input.json","blob_sha":"64fce8f744c6ac36ccfafdf43939fac3334717f7","bytes":190363,"sha256":"cabff6472327ab775cbfcdc36fc1df7bb351eb28a14fc3f44234f1cbca5694e7"}
PARENT_READY = {"path":"continuation/main_f32_current86_dropout_indexedadd_cfg_v1/READY-source.json","blob_sha":"f05faa4e1c09da82f1eebf1053b5101490e0cf82","bytes":68378,"sha256":"ae610be19c33fc63c9755ba37f8a778e7dd1af192a2ecc74582b5d5481ba9b38"}
TYPED_HELPERS = {"blob_sha":"2802d523d91ae57dfeaa637c07b039027600ae82","bytes":13804,"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/ORIGINAL_TRANSPARENT_CFG_TRANSFORM.py","sha256":"96292ef9913680ee79c0cb6ccd42d8afdd0fc89ea75a9a3f5a6ce65c978d6985"}
SOURCE = "tools/current_runtime/source/"
RUNTIME = SOURCE + "runtime.hepta"
MANIFEST = SOURCE + "manifest.json"
BUILDER = "tools/current_runtime/build.py"
TARGETS = ("concat_shape", "gather")
STAGES = ("forwarding", "constant_parameters", "pure_constant_cleanup",
          "liveness1", "terminal_blocks", "liveness2")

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
    P = module(initial_read(path, PARENT), path, "complete_Dropout_IndexedAdd_parent")
    dropout_binding = P.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])
    require(len(dropout_binding) == 6 and dropout_binding[0] == root,
            "complete original six-slot Dropout and IndexedAdd binding")
    R = dropout_binding[2]
    path = Path(input_path).resolve(strict=True)
    require(path == R.relative(root, PREFIX + "/input.json"),
            "fixed independent Gather and Concat input")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "complete input SHA")
    I = R.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE
            and R.same(I["parent_program"], PARENT)
            and R.same(I["parent_input"], PARENT_INPUT)
            and R.same(I["parent_ready"], PARENT_READY),
            "complete fixed Dropout and IndexedAdd parent and independent SOURCE profile")
    program = R.relative(root, I["program"]["path"])
    R.complete(program, I["program"])
    require(program.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "executing fixed complete Gather and Concat producer")
    paths = [p["path"] for p in I["files"]]
    require(len(paths) == len(set(paths)) == I["file_count"]
            and sum(p["bytes"] for p in I["files"]) == I["full_file_bytes"]
            and sum(p["path"].endswith(".py") for p in I["files"]) == I["python_files"],
            "complete declared runtime census")
    fixed = {p["path"]: p for p in I["files"]}
    for pin in dropout_binding[4]["files"]:
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every complete original Dropout and IndexedAdd runtime input preserved")
    for pin in I["files"]:
        R.complete(R.relative(root, pin["path"]), pin)
    R.complete(R.relative(root, PARENT_READY["path"]), PARENT_READY)
    return root, P, R, dropout_binding, I, input_fact

def read_capsule(root, A, R, D, facts):
    item = D["original_capsule"]
    prefix = item["prefix"]
    require(prefix == "tools/current_runtime/ordinary_f32_capacity_gather_concat_r46_v1/",
            "complete original Gather and Concat capsule prefix")
    raws = {path[len(prefix):]: A.fixed(root, R, pin, facts)
            for path, pin in item["files"].items() if path.startswith(prefix)}
    require(len(raws) == len(item["files"]) == 43,
            "all43 complete original files consumed by this source projection")
    E = R.decode(raws["SOURCE_INDEX.json"])
    require(R.same(E["limits"], R.LIMITS) and len(E["limits"]) == 14
            and set(E["variants"]) == {"gather-concat-cfg"}
            and E["behavior_qualified"] is False
            and E["cumulative_capacity_blocker_closed"] is False,
            "fixed original capsule and all14 unchanged limits")
    V = E["variants"]["gather-concat-cfg"]
    require(V["proof_kind"] == "gather-concat" and set(V["changed"]) == set(TARGETS)
            and all(V["changed"][name]["owner"] == "scan3920v1_19" for name in TARGETS)
            and V["functions"] == 4374 and V["units"] == 64
            and V["external_calls"] == 24044 and V["behavior_qualified"] is False
            and not V["added"] and not V["removed_imports"],
            "historical standalone capsule population remains distinct from current source")
    G = A.module(raws[V["transform"]["path"]], root / prefix / V["transform"]["path"],
                 "original_six_stage_Gather_Concat_projection")
    J = A.module(raws["rebuild.py"], root / prefix / "rebuild.py",
                 "original_Gather_Concat_scope_and_history")
    for key in ("index", "transform", "rebuild", "scope_verifier", "rebuild_template", "lock"):
        pin = item[key]
        require(A.fixed(root, R, pin, facts) == raws[pin["path"][len(prefix):]],
                "complete fixed original source program")
    lock = J.inventory(root / prefix, "LOCK.json")
    require(len(lock["files"]) == 42 and set(raws) == set(lock["files"]) | {"LOCK.json"},
            "complete original capsule inventory and all physical modes")
    inverse = R.decode(raws["REBUILD_WHOLE_INVERSE.json"])
    template = raws["rebuild-original.py"]
    require(J.pin(template) == inverse["before"]
            and J.pin(raws["rebuild.py"]) == inverse["after"]
            and len(inverse["edits"]) == 4 and inverse["whole_forward_inverse_exact"] is True,
            "complete historical rebuild endpoints and all four original edits")
    work = template
    for edit in inverse["edits"]:
        prior, following = edit["before"].encode(), edit["after"].encode()
        require(work.count(prior) == 1, "unique historical rebuild change")
        work = work.replace(prior, following, 1)
    require(work == raws["rebuild.py"], "whole original rebuild forward")
    for edit in reversed(inverse["edits"]):
        prior, following = edit["before"].encode(), edit["after"].encode()
        require(work.count(following) == 1, "unique historical rebuild inverse")
        work = work.replace(following, prior, 1)
    require(work == template, "whole original rebuild inverse")
    require(R.same(D["typed_helpers"], TYPED_HELPERS),
            "fixed original generic typed helper separate from the six-stage transform")
    T = A.module(A.fixed(root, R, TYPED_HELPERS, facts), root / TYPED_HELPERS["path"],
                 "original_complete_CFG_typed_helpers")
    return item, E, V, raws, G, J, T


def project_functions(R, capsule, originals):
    _, _, V, raws, G, J, _ = capsule
    require(set(originals) == set(TARGETS), "exact two complete target bodies")
    projected = {}
    effects = {}
    for name in TARGETS:
        row = V["changed"][name]
        before = originals[name]
        require(before == raws[row["before"]["path"]],
                "complete current target equals original before")
        text, effect = G.full_local_cfg_projection(before.decode("utf-8"))
        cursor = before.decode("utf-8")
        for stage in STAGES:
            require(effect[stage]["whole_before"] == cursor,
                    "complete original effect stage before")
            cursor = effect[stage]["whole_after"]
        require(cursor == text, "complete original six-stage final endpoint")
        for stage in reversed(STAGES):
            require(effect[stage]["whole_after"] == cursor,
                    "complete original effect stage inverse")
            cursor = effect[stage]["whole_before"]
        require(cursor.encode() == before, "all six complete stages inverse to original body")
        following = text.encode("utf-8")
        require(following == raws[row["after"]["path"]]
                and J.enc(effect) == raws[row["effect"]["path"]],
                "actual original projection and complete original effect bytes")
        require(before.split(b"\n", 1)[0] == following.split(b"\n", 1)[0],
                "complete original target header retained")
        projected[name] = following
        effects[name] = effect
    return projected, effects

def construct(root, P, R, dropout_binding, I, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output, remaining_output,
              parameters_output, pool_output, dropout_output):
    parent = P.read_source(*dropout_binding, recovery_output, source_output, client_output,
                           adamw_output, fourteen_output, conv_output, remaining_output,
                           parameters_output, pool_output, dropout_output)
    require(parent["status"] == "PASS_COMPLETE_STOPPED_DROPOUT_INDEXEDADD_CFG_PUBLIC_SOURCE_READBACK"
            and parent["public_source_merge_complete"] is True
            and parent["qualification_transferred"] is False,
            "complete original Dropout and IndexedAdd SOURCE and public14 readback")
    parameters_binding = dropout_binding[3][3]
    A = parameters_binding[3][3][3][1]
    facts = {}
    D = R.decode(A.fixed(root, R, I["derivation"], facts))
    PD = R.decode(A.fixed(root, R, D["parent_derivation"], facts))
    require(D["profile"] == PROFILE and R.same(D["parent_program"], PARENT)
            and R.same(D["parent_input"], PARENT_INPUT)
            and R.same(D["parent_ready"], PARENT_READY)
            and R.same(PD["source82_after"], D["source82_before"])
            and R.same(PD["client14"], D["client14"])
            and R.same(PD["after_runtime"], D["before_runtime"])
            and R.same(PD["after_counts"], D["before_counts"])
            and R.same(parent["report"]["value"]["source_runtime"], D["before_runtime"])
            and R.same(parent["report"]["value"]["whole_client14"], D["client14"])
            and R.same(PD["typed_helpers"], TYPED_HELPERS),
            "exact complete Dropout and IndexedAdd source82, separate current14 and generic typed helper")
    before = A.whole_tree(R, dropout_output / "source82", D["source82_before"])
    client = A.whole_tree(R, dropout_output / "client14", D["client14"])
    require(len(before) == 82 and len(client) == 14
            and set(before) == set(D["source82_after"]), "exact complete source and client domains")
    for row in PD["after_files"]:
        require(A.fixed(root, R, row["pin"], facts) == before[row["source_path"]],
                "all complete Dropout and IndexedAdd after files retained as fixed inputs")
    require(R.same(I["source_runtime"], D["after_runtime"])
            and R.same(I["source_counts"], D["after_counts"])
            and R.same(I["source82"], D["source82_after"])
            and R.same(I["client14"], D["client14"])
            and R.same(I["original14_limits"], D["original14_limits"])
            and R.same(D["original14_limits"], R.LIMITS),
            "complete declared successor identities, census and14 limits")
    capsule = read_capsule(root, A, R, D, facts)
    B = A.module(before[BUILDER], dropout_output / "source82" / BUILDER,
                 "unchanged_Gather_Concat_source_builder")
    require(R.same(B.LIMITS, R.LIMITS) and len(B.LIMITS) == 14,
            "unchanged complete builder and all14 limits")
    parsed = B.parse_source(before[RUNTIME])
    originals = {name: parsed["definitions"][name] for name in TARGETS}
    projected, effects = project_functions(R, capsule, originals)
    rows = D["changed_functions"]
    require([row["name"] for row in rows] == list(TARGETS),
            "exact ordered two-function derivation")
    after = dict(before)
    for row in rows:
        name = row["name"]
        require(R.same(identity(originals[name]), row["before"])
                and R.same(identity(projected[name]), row["after"])
                and row["owner"] == capsule[2]["changed"][name]["owner"]
                and row["source_path"] == SOURCE + "units/" + row["owner"] + ".hepta",
                "complete actual target body identities and original owner")
        for rel in (RUNTIME, row["source_path"]):
            after[rel] = A.replace_whole(after[rel], originals[name], projected[name],
                                         "complete Gather and Concat projection")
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
    for row in reversed(rows):
        name = row["name"]
        for rel in (RUNTIME, row["source_path"]):
            inverse[rel] = A.replace_whole(inverse[rel], projected[name], originals[name],
                                           "complete Gather and Concat inverse")
    im = copy.deepcopy(R.decode(after[MANIFEST]))
    require(im["name"].endswith(D["manifest_name_suffix"]), "exact successor manifest suffix")
    im["name"] = im["name"][:-len(D["manifest_name_suffix"])]
    for k in ("functions", "blocks", "instructions"):
        im["runtime"][k] = D["before_counts"][k]
    im["runtime"]["sha256"] = identity(inverse[RUNTIME])["sha256"]
    for unit in im["units"]:
        unit["sha256"] = identity(inverse[SOURCE + unit["path"]])["sha256"]
    inverse[MANIFEST] = R.encode(im)
    require(inverse == before, "all82 complete source bytes inverse to Dropout and IndexedAdd parent")
    return before, after, client, D, PD, capsule, parent, facts, effects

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
    require(len(rows) == 2 and names == list(TARGETS), "the same two complete target functions")
    return rows


def verify_hia(root, A, R, B, before, after, D, PD, capsule, effects,
               old_state, new_state):
    old_raw, old_units, old_summary, old_external = old_state
    new_raw, new_units, new_summary, new_external = new_state
    for summary, external, expected in ((old_summary, old_external, D["before_counts"]),
                                        (new_summary, new_external, D["after_counts"])):
        require(all(summary[k] == expected[k] for k in ("functions", "blocks", "instructions"))
                and summary["units_planned"] == expected["units"]
                and external == expected["external_calls"],
                "complete actual predecessor and successor SOURCE census")
    require(old_external == 24238 and new_external == old_external - 9
            and old_summary["blocks"] - new_summary["blocks"] == 17
            and old_summary["instructions"] - new_summary["instructions"] == 21
            and len(old_raw) - len(new_raw) == 2888,
            "current-source census retains only the exact two local projection deltas")
    old, new = B.parse_source(old_raw), B.parse_source(new_raw)
    old_owners = {n: u["name"] for u, _, p in old_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    new_owners = {n: u["name"] for u, _, p in new_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    require(old_owners == new_owners and old["signatures"] == new["signatures"]
            and len(old["definitions"]) == len(new["definitions"]) == 4396
            and list(old["definitions"]) == list(new["definitions"])
            and all(old_owners[name] == "scan3920v1_19" for name in TARGETS),
            "all4396 original function signatures, order and owners preserved")
    item, E, V, raws, G, J, T = capsule
    for name in TARGETS:
        row = V["changed"][name]
        require(row["owner"] == old_owners[name]
                and old["definitions"][name] == raws[row["before"]["path"]]
                and new["definitions"][name] == raws[row["after"]["path"]]
                and old["signatures"][name] == new["signatures"][name],
                "complete original target scope, typed ABI and whole endpoints")
    changed = []
    for name, raw in old["definitions"].items():
        require(raw.split(b"\n", 1)[0] == new["definitions"][name].split(b"\n", 1)[0],
                "all4396 original complete function headers")
        if raw != new["definitions"][name]:
            changed.append(name)
        if name not in TARGETS:
            require(raw == new["definitions"][name],
                    "all4394 other complete runtime functions unchanged")
    require(set(changed) == set(TARGETS), "only the two declared runtime bodies changed")
    generated, recomputed = project_functions(
        R, capsule, {name: old["definitions"][name] for name in TARGETS})
    for name in TARGETS:
        require(generated[name] == new["definitions"][name]
                and J.enc(recomputed[name]) == J.enc(effects[name])
                == raws[V["changed"][name]["effect"]["path"]],
                "actual original six-stage proofs independently regenerated in full")
    scope = J.verify_scope(root / item["prefix"], V, G, old, new,
                           old_units, new_owners, B, recomputed)
    require(scope["scope_functions"] == 16
            and scope["opaque_generic_guards_unchanged"] is True,
            "original sixteen whole scope bodies and unchanged generic F32/rank guards")
    actual_after_callers = {name: J.unit_callers(B, new_units, name) for name in TARGETS}
    require(actual_after_callers == scope["all_actual_unit_callers"],
            "all64 successor callers retain complete original bodies, counts and ABIs")
    for key in ("original9_current86_changes", "retained_remaining9_functions",
                "retained_Conv_parameter_function", "retained_Pool_function",
                "whole_fourteen_Silu_unit", "AdamW_reduce"):
        require(R.same(D[key], PD[key]), "complete inherited repair identities retained")
    for row in D["original9_current86_changes"]:
        require(R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "all nine current86 whole repairs preserved")
    for row in D["retained_remaining9_functions"]:
        require(R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "all nine complete remaining-CFG repairs preserved")
    require(R.same(D["retained_Dropout_IndexedAdd_functions"], PD["changed_functions"]),
            "two complete direct-parent projections retained")
    for row in D["retained_Dropout_IndexedAdd_functions"]:
        require(old["definitions"][row["name"]] == new["definitions"][row["name"]]
                and R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "complete direct-parent Dropout or IndexedAdd function unchanged")
    pool = D["retained_Pool_function"]
    require(R.same(identity(new["definitions"][pool["name"]]), pool["after"])
            and R.same(identity(new["definitions"][D["retained_Conv_parameter_function"]["name"]]),
                       D["retained_Conv_parameter_function"]["identity"])
            and old["definitions"]["reduce"] == new["definitions"]["reduce"]
            and before[D["whole_fourteen_Silu_unit"]["source_path"]]
            == after[D["whole_fourteen_Silu_unit"]["source_path"]],
            "complete Pool, Conv parameter, AdamW and fourteen-forward repairs retained")
    for row in D["retained_Dropout_IndexedAdd_units"]:
        require(before[row["source_path"]] == after[row["source_path"]]
                and R.same(identity(after[row["source_path"]]), row["identity"]),
                "complete direct-parent unit15 and unit27 unchanged")
    require([row["source_path"] for row in D["retained_Dropout_IndexedAdd_units"]]
            == [SOURCE + "units/scan3920v1_15.hepta", SOURCE + "units/scan3920v1_27.hepta"],
            "exact two direct-parent whole-unit domains")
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
    physical_old_external = sum(
        target.decode() in parsed["imports"]
        for _, _, parsed in old_units for body in parsed["definitions"].values()
        for target in B.CALL.findall(body))
    physical_new_external = sum(
        target.decode() in parsed["imports"]
        for _, _, parsed in new_units for body in parsed["definitions"].values()
        for target in B.CALL.findall(body))
    require(physical_old_external == old_external and physical_new_external == new_external,
            "complete physical external calls include every64 unit and support domain")
    for name, expected in (("concat_shape", (31, 28)), ("gather", (37, 31))):
        prior = B.CALL.findall(old["definitions"][name])
        following = B.CALL.findall(new["definitions"][name])
        require((len(prior), len(following)) == expected and set(prior) == set(following),
                "all target names and exact duplicated terminal-call folding preserved")
    typed = {"before": verify_typed(R, T, old, list(TARGETS)),
             "after": verify_typed(R, T, new, list(TARGETS))}
    J.verify_history(root / item["prefix"], V)
    history = J.parse(raws[V["history"]["path"]])
    require(len(history["records"]) == V["history_records"] == 6
            and sum(row["exit_code"] != 0 for row in history["records"]) == 1,
            "all original six history records and original proof-preparation failure retained")
    repair = J.parse(raws[V["count_repair"]["path"]])
    require(repair["public_before"]["input_count_at_snapshot"] == 740
            and repair["public_after"]["input_count_at_snapshot"] == 739
            and repair["snapshot_entries"] == 739
            and repair["only_original_changed_field"] == "input_count_at_snapshot",
            "original exact740-to739 count repair remains a historical source record")
    J.inventory(root / item["prefix"], "LOCK.json")
    return {"source_summary": new_summary, "external_calls": new_external,
            "all4396_old_ABIs_and_owners_preserved": True,
            "all4394_other_functions_whole_unchanged": True,
            "all63_other_units_whole_unchanged": True,
            "all_original_current86_AdamW_fourteen_Conv_CFG9_parameter_Pool_Dropout_IndexedAdd_repairs_preserved": True,
            "all64_imports_exports_and_module_edges_preserved": True,
            "actual_original_projection": "TRANSFORM.full_local_cfg_projection",
            "complete_original_effects": {
                name: identity(J.enc(recomputed[name])) for name in TARGETS},
            "complete_original_scope": J.parse(raws[V["scope"]["path"]]),
            "actual_original_scope_result": scope,
            "actual_all64_after_callers": actual_after_callers,
            "typed_complete_states": typed, "typed_helper": TYPED_HELPERS,
            "original_verify_history_called": True,
            "original6_history_records_1failure_preserved": True,
            "original_count_repair_740_to739_retained": True,
            "complete_original_capsule_inventory_rechecked": True,
            "original14_limits": B.LIMITS, "source_bytes_removed": 2888,
            "native_image_size_not_measured": True}


def calculate(root, P, R, dropout_binding, I, input_fact, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output, remaining_output,
              parameters_output, pool_output, dropout_output, output):
    before, after, client, D, PD, capsule, parent, facts, effects = construct(
        root, P, R, dropout_binding, I, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output,
        pool_output, dropout_output)
    parameters_binding = dropout_binding[3][3]
    A = parameters_binding[3][3][3][1]
    files = {**{("source82", n): b for n, b in after.items()},
             **{("client14", n): b for n, b in client.items()}}
    expected = sorted(domain + "/" + name for domain, name in files)
    require(R.inventory(output) in (expected, sorted(expected + ["REPORT.json"])),
            "exact96 complete successor source and client products")
    outputs = []
    for (domain, name), body in sorted(files.items()):
        raw, fact = R.complete(R.relative(output, domain + "/" + name))
        require(raw == body, "complete physical successor equals derived bytes")
        outputs.append(fact)
    B = A.module(after[BUILDER], output / "source82" / BUILDER,
                 "Gather_Concat_unchanged_builder")
    require(before[BUILDER] == after[BUILDER] and R.same(B.LIMITS, R.LIMITS)
            and len(B.LIMITS) == 14, "unchanged complete builder and14 limits")
    prior = A.check_sources(B, R, dropout_output / "source82", before)
    candidate = A.check_sources(B, R, output / "source82", after)
    proof = verify_hia(root, A, R, B, before, after, D, PD, capsule,
                       effects, prior, candidate)
    C = parameters_binding[3][3][3][3][1]
    for name, raw in client.items():
        compile(raw, name, "exec")
    imports = C.import_complete_client(R, output, D["client14"])
    require(R.same(imports, parent["report"]["value"]["actual_python_source_import"]),
            "complete current14 import/export facts unchanged")
    return {"schema": "heptatorch.main-f32-current86.gather-concat.report.v1",
            "status": "PASS_COMPLETE_GATHER_CONCAT_PUBLIC_SOURCE_ONLY",
            "profile": PROFILE, "input": input_fact, "derivation": I["derivation"],
            "parent_Dropout_IndexedAdd_source_readback": parent,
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

def read_source(root, P, R, dropout_binding, I, input_fact, recovery_output, source_output,
                client_output, adamw_output, fourteen_output, conv_output, remaining_output,
                parameters_output, pool_output, dropout_output, output):
    raw, fact = R.complete(output / "REPORT.json")
    value = calculate(root, P, R, dropout_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, pool_output, dropout_output, output)
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "complete independent successor report bytes and whole JSON value")
    return {"status": "PASS_COMPLETE_STOPPED_GATHER_CONCAT_PUBLIC_SOURCE_READBACK",
            "report": {"fact": fact, "value": value}, "profile": PROFILE,
            "public_source_merge_complete": True, "native_executed": False,
            "Torch_executed": False, "numerical_qualification": False,
            "compatibility_qualification": False, "qualification_transferred": False}

def run_source(root, P, R, dropout_binding, I, input_fact, recovery_output, source_output,
               client_output, adamw_output, fourteen_output, conv_output, remaining_output,
               parameters_output, pool_output, dropout_output, output):
    require(not output.exists() and not output.is_symlink()
            and all(base != output and base not in output.parents and output not in base.parents
                    for base in (root, recovery_output, source_output, client_output,
                                 adamw_output, fourteen_output, conv_output, remaining_output,
                                 parameters_output, pool_output, dropout_output)),
            "fresh independent output outside all verified source/client trees")
    _, source, client, _, _, _, _, _, _ = construct(
        root, P, R, dropout_binding, I, recovery_output, source_output,
        client_output, adamw_output, fourteen_output, conv_output, remaining_output,
        parameters_output, pool_output, dropout_output)
    output.mkdir(parents=True)
    for domain, values in (("source82", source), ("client14", client)):
        for name, raw in sorted(values.items()):
            R.write_new(R.relative(output, domain + "/" + name), raw)
    value = calculate(root, P, R, dropout_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, pool_output, dropout_output, output)
    R.write_new(output / "REPORT.json", R.encode(value))
    return read_source(root, P, R, dropout_binding, I, input_fact, recovery_output,
                       source_output, client_output, adamw_output, fourteen_output,
                       conv_output, remaining_output, parameters_output, pool_output, dropout_output, output)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "input", "input-sha256", "recovery-output", "source-output",
                 "client-output", "adamw-output", "fourteen-output", "conv-output",
                 "remaining-output", "parameters-output", "pool-output", "dropout-output", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    args = parser.parse_args()
    bound = bind(args.repository, args.input, args.input_sha256)
    previous = [Path(getattr(args, name)).resolve(strict=True)
                for name in ("recovery_output", "source_output", "client_output",
                             "adamw_output", "fourteen_output", "conv_output",
                             "remaining_output", "parameters_output", "pool_output", "dropout_output")]
    output = Path(args.output).resolve()
    result = (run_source if args.mode == "run" else read_source)(*bound, *previous, output)
    sys.stdout.buffer.write(bound[2].encode(result))


if __name__ == "__main__":
    main()
