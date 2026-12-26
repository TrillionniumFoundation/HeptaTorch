#!/usr/bin/env python3
"""Independent physical BatchNorm SOURCE successor after pure/Shrink.

The complete fixed parent is read before the original BatchNorm projection.
Source validation and private client imports do not execute a native image.
The seven-function stage is a separate later physical tree.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import os
import stat
import sys
import types
from pathlib import Path

PREFIX = "continuation/main_f32_current86_batchnorm_cfg_v1"
SCHEMA = "heptatorch.main-f32-current86.batchnorm-cfg.input.v1"
PROFILE = "main-f32-current86-adamw-fourteen-conv-remaining-cfg9-parameters-pool-rank4-dropout-indexedadd-gather-concat-pure-shrink-batchnorm-public-source-v1"
PARENT = {"path":"continuation/main_f32_current86_pure_shrink_v1/apply_source.py","blob_sha":"1110a4c6e16eab3b5c9a04fd8f0321432ae4273e","bytes":42033,"sha256":"62c7aede5e7df4124ca2c1796fb46e81a744719f357ce3af5cf596e1d5013a59"}
PARENT_INPUT = {"path":"continuation/main_f32_current86_pure_shrink_v1/input.json","blob_sha":"bc85bd451e699190d423ef1395f67794583f6adb","bytes":233940,"sha256":"43a258c922b2474cae35eb317d38b7cf3e49977aff8704eb6984729938c2680d"}
PARENT_READY = {"path":"continuation/main_f32_current86_pure_shrink_v1/READY-source.json","blob_sha":"79eb874d22733eb8e16394a21afd961b22ba9f90","bytes":262201,"sha256":"edfebafc135c2a617421038c4fa89ec8d6e5ead226ad7d3bf717eb9730c2addf"}
SCOPE_PROGRAM = {"path":"continuation/batchnorm_vector_scope_succession_v1/scope_admission.py","blob_sha":"5c1cf6e8fa3af536221351c84042fd8b1a44688b","bytes":25829,"sha256":"4a2c7903380024b198e766a2b168a4d7e92f380e1668c02541efb07772be5dcf"}
SCOPE_INPUT = {"path":"continuation/batchnorm_vector_scope_succession_v1/input.json","blob_sha":"8aa49edf54330dfcc922a602a6f8c385a2beb81f","bytes":11390,"sha256":"d5b31e5fc2a69a12be170f2bff9e95690da36382ac7ef6f5628205e19ef927c3"}
SCOPE_READY = {"path":"continuation/batchnorm_vector_scope_succession_v1/READY-source-component.json","blob_sha":"05087ca2e024dd6ed6d77a15c037d899f118999d","bytes":15762,"sha256":"61556a3ff83521d504c38209229487de41e09bc8a71a3df854c4363c7a62fee4"}
CAPSULE = "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/"
CAPSULE_LOCK = {"path":"tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/LOCK.json","blob_sha":"716390bcd32748a35e4c506427e2800598ffe305","bytes":6404,"sha256":"3050cf7e55ded3ac1afb8cae5d24f2135b932aebebacac0c8c0b2c31f0447788"}
SOURCE = "tools/current_runtime/source/"
RUNTIME = SOURCE + "runtime.hepta"
MANIFEST = SOURCE + "manifest.json"
BUILDER = "tools/current_runtime/build.py"
TARGETS = ("batchnorm_eval",)
UNIT = SOURCE + "units/scan3920v1_19.hepta"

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
    P = module(initial_read(path, PARENT), path, "complete_pure_Shrink_parent")
    pure_binding = P.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])
    require(len(pure_binding) == 6 and pure_binding[0] == root,
            "complete original six-slot pure/Shrink binding")
    R = pure_binding[2]
    path = Path(input_path).resolve(strict=True)
    require(path == R.relative(root, PREFIX + "/input.json"),
            "fixed independent BatchNorm input")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "complete input SHA")
    I = R.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE
            and R.same(I["parent_program"], PARENT)
            and R.same(I["parent_input"], PARENT_INPUT)
            and R.same(I["parent_ready"], PARENT_READY),
            "exact pure/Shrink parent and distinct BatchNorm physical profile")
    program = R.relative(root, I["program"]["path"])
    R.complete(program, I["program"])
    require(program.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "executing fixed complete BatchNorm producer")
    paths = [p["path"] for p in I["files"]]
    require(len(paths) == len(set(paths)) == I["file_count"]
            and sum(p["bytes"] for p in I["files"]) == I["full_file_bytes"]
            and sum(p["path"].endswith(".py") for p in I["files"]) == I["python_files"],
            "complete declared runtime census")
    fixed = {p["path"]: p for p in I["files"]}
    for pin in pure_binding[4]["files"]:
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every original pure/Shrink runtime input preserved")
    for pin in I["files"]:
        R.complete(R.relative(root, pin["path"]), pin)
    for pin in (PARENT_READY, SCOPE_PROGRAM, SCOPE_INPUT, SCOPE_READY, CAPSULE_LOCK):
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every fixed parent/scope/inventory input explicitly declared")
        R.complete(R.relative(root, pin["path"]), pin)
    require(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated == 1 and sys.flags.no_site == 1
            and sys.flags.ignore_environment == 1 and sys.flags.dont_write_bytecode == 1
            and sys.flags.optimize == 0, "actual CPython3.12 -I -S -B with assertions")
    return root, P, R, pure_binding, I, input_fact


def services(pure_binding):
    require(len(pure_binding) == 6, "complete six-slot pure/Shrink parent")
    gather_binding = pure_binding[3]
    dropout_binding = gather_binding[3]
    pool_binding = dropout_binding[3]
    parameters_binding = pool_binding[3]
    for bound in (gather_binding, dropout_binding, pool_binding, parameters_binding):
        require(len(bound) == 6 and bound[0] == pure_binding[0]
                and bound[2] is pure_binding[2],
                "original same-root/source-reader nested six-slot lineage")
    A = parameters_binding[3][3][3][1]
    C = parameters_binding[3][3][3][3][1]
    return A, C


def read_component(root, A, R, D, facts):
    require(R.same(D["scope_component"], {
                "program": SCOPE_PROGRAM, "input": SCOPE_INPUT, "ready": SCOPE_READY}),
            "fixed published BatchNorm vector-scope successor")
    scope_raw = A.fixed(root, R, SCOPE_PROGRAM, facts)
    input_raw = A.fixed(root, R, SCOPE_INPUT, facts)
    A.fixed(root, R, SCOPE_READY, facts)
    S = A.module(scope_raw, root / SCOPE_PROGRAM["path"],
                 "complete_published_BatchNorm_scope_successor")
    binding = S.bind_inputs(root, root / SCOPE_INPUT["path"], SCOPE_INPUT["sha256"])
    require(binding["root"] == root and R.same(binding["I"], R.decode(input_raw)),
            "actual exact whole selected scope input")
    for relative, expected in binding["I"]["files"].items():
        pin = {"path": relative, **expected}
        require(A.fixed(root, R, pin, facts) == binding["bodies"][relative],
                "every complete scope input reread in producer custody")
    J, G, T, E = binding["J"], binding["BG"], binding["T"], binding["E"]
    ns = root / CAPSULE
    V = E["variants"]["batchnorm-branch"]
    require(V["proof_kind"] == "batchnorm" and set(V["changed"]) == set(TARGETS)
            and not V["added"] and not V["removed_imports"]
            and V["units"] == 64 and V["behavior_qualified"] is False
            and R.same(E["limits"], R.LIMITS) and len(E["limits"]) == 14,
            "original one-function scope and14 limits, no historical qualification")
    item = D["original_capsule"]
    require(item["prefix"] == CAPSULE and R.same(item["lock"], CAPSULE_LOCK)
            and item["lock_file_count"] == 37, "original complete capsule domain")
    local = {}
    for pin in item["files"]:
        require(pin["path"].startswith(CAPSULE), "original capsule path")
        relative = pin["path"][len(CAPSULE):]
        require(relative not in local, "unique complete original capsule file")
        local[relative] = A.fixed(root, R, pin, facts)
    lock = J.inventory(ns, "LOCK.json")
    require(len(local) == 38 and set(local) == set(lock["files"]) | {"LOCK.json"}
            and len(lock["files"]) == 37
            and local["LOCK.json"] == A.fixed(root, R, CAPSULE_LOCK, facts),
            "actual complete original inventory and physical modes")
    for relative, expected in lock["files"].items():
        require(J.pin(local[relative]) == {k: expected[k] for k in ("bytes", "sha256")},
                "every original whole locked capsule file")
    require(local["rebuild.py"] == binding["bodies"][CAPSULE + "rebuild.py"]
            and local["TRANSFORM.py"] == binding["bodies"][CAPSULE + "TRANSFORM.py"]
            and local["SOURCE_INDEX.json"] == binding["bodies"][CAPSULE + "SOURCE_INDEX.json"],
            "capsule and scope share exact original callables and index")
    history = J.parse(local["HISTORY.json"])
    require(V["history_records"] == len(history["records"]) == 5
            and D["history_records"] == 5
            and sum(row["exit_code"] != 0 for row in history["records"]) == 1,
            "all five original histories and original failure retained")
    J.verify_history(ns, V)
    S.recheck_inputs(binding)
    return S, binding, ns, V, J, G, T, local


def project_batchnorm(R, B, parsed, owners, component):
    S, binding, ns, V, J, G, T, local = component
    row = V["changed"]["batchnorm_eval"]
    before = parsed["definitions"]["batchnorm_eval"]
    require(before == J.get(ns, row["before"])
            and owners["batchnorm_eval"] == row["owner"] == "scan3920v1_19",
            "actual complete current BatchNorm before and owner")
    after, effect = G.apply(before)
    require(after != before and after == J.get(ns, row["after"])
            and J.enc(effect) == J.get(ns, row["effect"]),
            "actual original branch transform and complete original effect")
    require(effect["whole_before"].encode() == before
            and effect["whole_after"].encode() == after
            and effect["whole_original_function_byte_inverse"] is True
            and before.split(b"\n", 1)[0] == after.split(b"\n", 1)[0],
            "complete original endpoints, inverse and ABI")
    require(B.CALL.findall(before) == B.CALL.findall(after),
            "all original calls remain in complete global order")
    return after, {"batchnorm_eval": effect}


def construct(root, P, R, pure_binding, I, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output, remaining_output,
              parameters_output, pool_output, dropout_output, gather_output, pure_shrink_output):
    parent = P.read_source(*pure_binding, recovery_output, source_output, client_output,
                           adamw_output, fourteen_output, conv_output, remaining_output,
                           parameters_output, pool_output, dropout_output, gather_output,
                           pure_shrink_output)
    require(parent["status"] == "PASS_COMPLETE_STOPPED_PURE_SHRINK_PUBLIC_SOURCE_READBACK"
            and parent["public_source_merge_complete"] is True
            and parent["qualification_transferred"] is False,
            "complete original eighteen-argument pure/Shrink source and client14 readback")
    A, C = services(pure_binding)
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
            and R.same(parent["report"]["value"]["whole_client14"], D["client14"]),
            "complete actual pure/Shrink endpoints and unchanged current client14")
    before = A.whole_tree(R, pure_shrink_output / "source82", D["source82_before"])
    client = A.whole_tree(R, pure_shrink_output / "client14", D["client14"])
    require(len(before) == 82 and len(client) == 14
            and set(before) == set(D["source82_after"]),
            "complete exact source82 and client14 path domains")
    for row in PD["after_files"]:
        require(A.fixed(root, R, row["pin"], facts) == before[row["source_path"]],
                "every fixed pure/Shrink after file equals the actual parent")
    require(R.same(I["source_runtime"], D["after_runtime"])
            and R.same(I["source_counts"], D["after_counts"])
            and R.same(I["source82"], D["source82_after"])
            and R.same(I["client14"], D["client14"])
            and R.same(I["original14_limits"], D["original14_limits"])
            and R.same(D["original14_limits"], R.LIMITS),
            "complete independent mappings and every original limit")
    component = read_component(root, A, R, D, facts)
    B = A.module(before[BUILDER], pure_shrink_output / "source82" / BUILDER,
                 "unchanged_complete_BatchNorm_source_builder")
    require(R.same(B.LIMITS, R.LIMITS) and len(B.LIMITS) == 14,
            "actual unchanged builder and all original limits")
    prior = A.check_sources(B, R, pure_shrink_output / "source82", before)
    parsed = B.parse_source(prior[0])
    owners = {n: u["name"] for u, _, p in prior[1]
              if u["name"] not in B.SUPPORT for n in p["definitions"]}
    projected, effects = project_batchnorm(R, B, parsed, owners, component)
    rows = D["changed_functions"]
    require(len(rows) == 1 and rows[0]["name"] == "batchnorm_eval",
            "only one complete BatchNorm target in derivation")
    row = rows[0]
    require(R.same(identity(parsed["definitions"]["batchnorm_eval"]), row["before"])
            and R.same(identity(projected), row["after"])
            and row["owner"] == owners["batchnorm_eval"] == "scan3920v1_19"
            and row["source_path"] == UNIT,
            "complete current target identities and owner")
    after = dict(before)
    for relative in (RUNTIME, UNIT):
        after[relative] = A.replace_whole(after[relative],
            parsed["definitions"]["batchnorm_eval"], projected,
            "complete independent BatchNorm projection")
    manifest = copy.deepcopy(R.decode(before[MANIFEST]))
    require(isinstance(D["manifest_name_suffix"], str) and D["manifest_name_suffix"],
            "nonempty independent manifest suffix")
    manifest["name"] += D["manifest_name_suffix"]
    for key in ("functions", "blocks", "instructions"):
        manifest["runtime"][key] = D["after_counts"][key]
    manifest["runtime"]["sha256"] = identity(after[RUNTIME])["sha256"]
    for unit in manifest["units"]:
        unit["sha256"] = identity(after[SOURCE + unit["path"]])["sha256"]
    after[MANIFEST] = R.encode(manifest)
    require(R.same({n: identity(b) for n, b in after.items()}, D["source82_after"])
            and R.same({n: identity(b) for n, b in client.items()}, D["client14"]),
            "all complete candidate source82 and current14 identities")
    require({r["source_path"] for r in D["after_files"]} == {MANIFEST, UNIT}
            and len(D["after_files"]) == 2,
            "exact two complete fixed manifest/unit after files")
    for row in D["after_files"]:
        require(A.fixed(root, R, row["pin"], facts) == after[row["source_path"]],
                "each complete candidate physical manifest/unit equals fixed bytes")
    require(sorted(n for n in before if before[n] != after[n])
            == sorted(D["changed_source_paths"]) == sorted((RUNTIME, MANIFEST, UNIT))
            and sum(before[n] == after[n] for n in before) == 79,
            "only runtime, manifest and unit19 change")
    inverse = dict(after)
    for relative in (RUNTIME, UNIT):
        inverse[relative] = A.replace_whole(inverse[relative], projected,
            parsed["definitions"]["batchnorm_eval"], "complete BatchNorm inverse")
    im = copy.deepcopy(R.decode(after[MANIFEST]))
    require(im["name"].endswith(D["manifest_name_suffix"]), "complete manifest suffix")
    im["name"] = im["name"][:-len(D["manifest_name_suffix"])]
    for key in ("functions", "blocks", "instructions"):
        im["runtime"][key] = D["before_counts"][key]
    im["runtime"]["sha256"] = identity(inverse[RUNTIME])["sha256"]
    for unit in im["units"]:
        unit["sha256"] = identity(inverse[SOURCE + unit["path"]])["sha256"]
    inverse[MANIFEST] = R.encode(im)
    require(inverse == before, "all82 complete source files inverse exactly to pure/Shrink")
    return before, after, client, D, PD, component, parent, facts, effects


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
    require(len(rows) == 1 and names == list(TARGETS), "the one complete BatchNorm target function")
    return rows


def all_unit_callers(B, units, targets):
    result = {name: {} for name in targets}
    logical = {}
    for unit, _, parsed in units:
        for caller, body in parsed["definitions"].items():
            counts = {}
            for raw_target in B.CALL.findall(body):
                target = raw_target.decode()
                logical.setdefault(target, set()).add(caller)
                if target in result:
                    counts[target] = counts.get(target, 0) + 1
            for target, count in counts.items():
                sig = parsed["signatures"][caller]
                function_identity = identity(body)
                result[target][unit["name"] + "::" + caller] = {
                    "function": {k: function_identity[k] for k in ("bytes", "sha256")},
                    "call_count": count,
                    "typed_ABI": [[t.decode() for t in sig[0]],
                                  [t.decode() for t in sig[1]],
                                  sorted(t.decode() for t in sig[2])]}
    return result, logical



def verify_hia(root, A, R, B, before, after, D, PD, component, effects,
               old_state, new_state):
    old_raw, old_units, old_summary, old_external = old_state
    new_raw, new_units, new_summary, new_external = new_state
    for summary, external, expected in ((old_summary, old_external, D["before_counts"]),
                                       (new_summary, new_external, D["after_counts"])):
        require(all(summary[k] == expected[k] for k in ("functions", "blocks", "instructions"))
                and summary["units_planned"] == expected["units"] == 64
                and external == expected["external_calls"],
                "actual complete current SOURCE counts including support units")
    S, binding, ns, V, J, G, T, local = component
    proof = effects["batchnorm_eval"]
    require(old_summary["functions"] == new_summary["functions"] == 4396
            and old_summary["blocks"] - new_summary["blocks"]
                == proof["before_blocks"] - proof["after_blocks"] == 4
            and old_summary["instructions"] == new_summary["instructions"]
            and old_external == new_external
            and len(new_raw) - len(old_raw)
                == len(proof["whole_after"].encode()) - len(proof["whole_before"].encode())
                == -786,
            "exact original branch-only SOURCE deltas, no image-size inference")
    old, new = B.parse_source(old_raw), B.parse_source(new_raw)
    old_owners = {n: u["name"] for u, _, p in old_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    new_owners = {n: u["name"] for u, _, p in new_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    require(old_owners == new_owners and old["signatures"] == new["signatures"]
            and len(old["definitions"]) == len(new["definitions"]) == 4396
            and list(old["definitions"]) == list(new["definitions"]),
            "all4396 signatures, function order and unique owners retained")
    changed = []
    for name, body in old["definitions"].items():
        following = new["definitions"][name]
        require(body.split(b"\n", 1)[0] == following.split(b"\n", 1)[0],
                "all complete original function headers retained")
        if body != following:
            changed.append(name)
        if name != "batchnorm_eval":
            require(body == following, "all4395 other complete functions unchanged")
    require(changed == ["batchnorm_eval"], "only BatchNorm changes in this actual physical stage")
    projected, repeated = project_batchnorm(R, B, old, old_owners, component)
    require(projected == new["definitions"]["batchnorm_eval"]
            and J.enc(repeated) == J.enc(effects),
            "actual original transformation recomputed from physical before")
    # Both arguments here are the complete actual physical reader results.
    # No historical helper is substituted into old/new and no seven-function
    # poststate is constructed or passed into this scope call.
    scope_native = S.verify_current_scope(ns, V, G, old, new, old_units,
                                          old_owners, B, effects, binding=binding)
    # The unchanged transparent algorithm returns tuple boundary values.
    # Preserve its entire original canonical encoding, then freeze JSON types
    # for R.same's strict independent report readback; no effect is omitted.
    scope_bytes = J.enc(scope_native)
    scope = R.decode(scope_bytes)
    require(J.enc(scope) == scope_bytes,
            "entire strict scope result retained through original JSON encoding")
    require(scope["status"] == "PASS_CURRENT_BATCHNORM_SCOPE_SUBCHECK"
            and scope["scope_functions"] == 15
            and scope["only_scope_helper_succession"] == "vector_shape"
            and scope["historical_vector_callers_reused_as_current"] is False,
            "published strict scope on real complete BatchNorm-only physical states")
    actual_before, logical_before = all_unit_callers(B, old_units, TARGETS)
    actual_after, logical_after = all_unit_callers(B, new_units, TARGETS)
    require(R.same(actual_before, D["actual_complete_before_callers"])
            and R.same(actual_after, D["actual_complete_after_callers"])
            and R.same(actual_before, actual_after)
            and logical_before == logical_after
            and D["complete_caller_edge_changes"] == {},
            "all64 complete physical incoming callers and all logical edges unchanged")
    old_maps = {u["name"]: (u, raw, p) for u, raw, p in old_units}
    new_maps = {u["name"]: (u, raw, p) for u, raw, p in new_units}
    require(list(old_maps) == list(new_maps) and len(old_maps) == 64,
            "all64 module names and relative order retained")
    changed_units, module_records = [], []
    for name, (_, body, parsed) in old_maps.items():
        item, following, follow = new_maps[name]
        require(parsed["imports"] == follow["imports"]
                and parsed["exports"] == follow["exports"]
                and parsed["signatures"] == follow["signatures"]
                and list(parsed["definitions"]) == list(follow["definitions"]),
                "every module keeps all imports, exports, ABIs and declaration order")
        if body != following:
            changed_units.append(name)
        external = sum(target.decode() in follow["imports"]
                       for raw in follow["definitions"].values()
                       for target in B.CALL.findall(raw))
        counts = {"functions": len(follow["definitions"]),
                  "signatures": len(follow["signatures"]), "imports": len(follow["imports"]),
                  "blocks": following.count(b"\nblock "),
                  "instructions": following.count(b" = "), "source_bytes": len(following)}
        module_records.append({"name": name, "path": item["path"],
                               "identity": identity(following), "counts": counts,
                               "external_calls": external})
    require(changed_units == ["scan3920v1_19"]
            and R.same(module_records, D["module_plan"]["complete_units"])
            and R.same(old_summary["module_dependencies"], new_summary["module_dependencies"])
            and R.same(new_summary["module_dependencies"], D["module_plan"]["dependencies"]),
            "only unit19 changes; all other63 whole units and complete module DAG exact")
    for units, external in ((old_units, old_external), (new_units, new_external)):
        physical = sum(target.decode() in p["imports"]
                       for _, _, p in units for body in p["definitions"].values()
                       for target in B.CALL.findall(body))
        require(physical == external, "all64 physical external call census with pinned support")
    scope_records = {}
    for name in sorted(set(V["scope_functions"]) | {"batchnorm_eval"}):
        body, following = old["definitions"][name], new["definitions"][name]
        scope_records[name] = {"owner": old_owners[name],
                              "before": identity(body), "after": identity(following)}
    require(len(scope_records) == 16 and R.same(scope_records, D["complete_scope_functions"]),
            "all15 complete current helper identities plus BatchNorm target")
    required_parent_fields = ("parent_program", "parent_input", "parent_ready",
                              "function_component", "original_capsules", "history_records",
                              "history_files", "typed_helpers", "retained_parent_bindings")
    require(set(D["retained_parent_bindings"]) == set(required_parent_fields)
            and all(R.same(D["retained_parent_bindings"][k], PD[k])
                    for k in required_parent_fields),
            "whole direct-parent provenance, original histories and inherited repair records")
    require(len(PD["changed_functions"]) == 5, "complete original pure/Shrink five targets")
    for row in PD["changed_functions"]:
        name = row["name"]
        require(name != "batchnorm_eval"
                and old["definitions"][name] == new["definitions"][name]
                and R.same(identity(new["definitions"][name]), row["after"]),
                "every whole direct-parent pure/Shrink projection retained")
    typed = {"before": verify_typed(R, T, old, list(TARGETS)),
             "after": verify_typed(R, T, new, list(TARGETS))}
    J.verify_history(ns, V)
    J.inventory(ns, "LOCK.json")
    S.recheck_inputs(binding)
    return {"source_summary": new_summary, "external_calls": new_external,
            "all4396_old_ABIs_and_owners_preserved": True,
            "all4395_other_functions_whole_unchanged": True,
            "all63_other_units_whole_unchanged": True,
            "all64_imports_exports_and_module_edges_preserved": True,
            "all_inherited_repairs_and_public14_preserved": True,
            "actual_original_BatchNorm_effect": effects,
            "actual_published_scope_subcheck": scope,
            "actual_complete_scope_functions": scope_records,
            "actual_all64_before_callers": actual_before,
            "actual_all64_after_callers": actual_after,
            "complete_caller_edge_changes": {},
            "typed_complete_states": typed,
            "complete_original_capsule_inventory_rechecked": True,
            "original_history_records": 5,
            "historical_parent_prepare_or_cold_not_called": True,
            "real_separate_BatchNorm_physical_stage": True,
            "seven_function_composition_not_invoked": True,
            "original14_limits": B.LIMITS, "source_bytes_removed": 786,
            "source_blocks_removed": 4, "source_instructions_removed": 0,
            "source_external_calls_removed": 0,
            "native_image_size_not_measured": True}


def calculate(root, P, R, pure_binding, I, input_fact, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output, remaining_output,
              parameters_output, pool_output, dropout_output, gather_output,
              pure_shrink_output, output):
    before, after, client, D, PD, component, parent, facts, effects = construct(
        root, P, R, pure_binding, I, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output,
        pool_output, dropout_output, gather_output, pure_shrink_output)
    A, C = services(pure_binding)
    files = {**{("source82", n): b for n, b in after.items()},
             **{("client14", n): b for n, b in client.items()}}
    expected = sorted(domain + "/" + name for domain, name in files)
    require(R.inventory(output) in (expected, sorted(expected + ["REPORT.json"])),
            "exact96 complete BatchNorm source and unchanged client products")
    outputs = []
    for (domain, name), body in sorted(files.items()):
        raw, fact = R.complete(R.relative(output, domain + "/" + name))
        require(raw == body, "complete actual physical successor equals derived bytes")
        outputs.append(fact)
    B = A.module(after[BUILDER], output / "source82" / BUILDER,
                 "BatchNorm_unchanged_complete_builder")
    require(before[BUILDER] == after[BUILDER] and R.same(B.LIMITS, R.LIMITS)
            and len(B.LIMITS) == 14, "unchanged complete builder and14 limits")
    prior = A.check_sources(B, R, pure_shrink_output / "source82", before)
    candidate = A.check_sources(B, R, output / "source82", after)
    proof = verify_hia(root, A, R, B, before, after, D, PD, component,
                       effects, prior, candidate)
    for name, raw in client.items():
        compile(raw, name, "exec")
    imports = C.import_complete_client(R, output, D["client14"])
    require(R.same(imports, parent["report"]["value"]["actual_python_source_import"]),
            "complete current14 import/export facts unchanged")
    return {"schema": "heptatorch.main-f32-current86.batchnorm-cfg.report.v1",
            "status": "PASS_COMPLETE_BATCHNORM_CFG_PUBLIC_SOURCE_ONLY",
            "profile": PROFILE, "input": input_fact, "derivation": I["derivation"],
            "parent_pure_Shrink_source_readback": parent,
            "source_runtime": D["after_runtime"], "source_checks": proof,
            "source82_count": 82, "source82_changed": 3, "source82_unchanged": 79,
            "whole_client14": D["client14"], "client14_count": 14,
            "all14_clients_whole_unchanged": True, "actual_python_source_import": imports,
            "fixed_input_facts": [facts[k] for k in sorted(facts)], "output_facts": outputs,
            "real_separate_BatchNorm_physical_stage": True,
            "seven_function_composition_not_invoked": True,
            "public_source_merge_complete": True, "cold_build_executed": False,
            "native_executed": False, "Torch_executed": False,
            "numerical_qualification": False, "compatibility_qualification": False,
            "qualification_transferred": False,
            "independent_component_image_savings_transferred": False,
            "source_units_are_not_image_link_qualification": True, "refs_written": False}


def read_source(root, P, R, pure_binding, I, input_fact, recovery_output, source_output,
                client_output, adamw_output, fourteen_output, conv_output, remaining_output,
                parameters_output, pool_output, dropout_output, gather_output,
                pure_shrink_output, output):
    raw, fact = R.complete(output / "REPORT.json")
    value = calculate(root, P, R, pure_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, pool_output,
                      dropout_output, gather_output, pure_shrink_output, output)
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "complete independent BatchNorm report bytes and whole JSON value")
    return {"status": "PASS_COMPLETE_STOPPED_BATCHNORM_CFG_PUBLIC_SOURCE_READBACK",
            "report": {"fact": fact, "value": value}, "profile": PROFILE,
            "public_source_merge_complete": True, "native_executed": False,
            "Torch_executed": False, "numerical_qualification": False,
            "compatibility_qualification": False, "qualification_transferred": False}


def run_source(root, P, R, pure_binding, I, input_fact, recovery_output, source_output,
               client_output, adamw_output, fourteen_output, conv_output, remaining_output,
               parameters_output, pool_output, dropout_output, gather_output,
               pure_shrink_output, output):
    require(not output.exists() and not output.is_symlink()
            and all(base != output and base not in output.parents and output not in base.parents
                    for base in (root, recovery_output, source_output, client_output,
                                 adamw_output, fourteen_output, conv_output, remaining_output,
                                 parameters_output, pool_output, dropout_output, gather_output,
                                 pure_shrink_output)),
            "fresh independent output outside every verified ancestor source/client tree")
    _, source, client, _, _, _, _, _, _ = construct(
        root, P, R, pure_binding, I, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output,
        pool_output, dropout_output, gather_output, pure_shrink_output)
    output.mkdir(parents=True)
    for domain, values in (("source82", source), ("client14", client)):
        for name, raw in sorted(values.items()):
            R.write_new(R.relative(output, domain + "/" + name), raw)
    value = calculate(root, P, R, pure_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, pool_output,
                      dropout_output, gather_output, pure_shrink_output, output)
    R.write_new(output / "REPORT.json", R.encode(value))
    return read_source(root, P, R, pure_binding, I, input_fact, recovery_output,
                       source_output, client_output, adamw_output, fourteen_output,
                       conv_output, remaining_output, parameters_output, pool_output,
                       dropout_output, gather_output, pure_shrink_output, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "input", "input-sha256", "recovery-output", "source-output",
                 "client-output", "adamw-output", "fourteen-output", "conv-output",
                 "remaining-output", "parameters-output", "pool-output", "dropout-output",
                 "gather-output", "pure-shrink-output", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    args = parser.parse_args()
    bound = bind(args.repository, args.input, args.input_sha256)
    previous = [Path(getattr(args, name)).resolve(strict=True)
                for name in ("recovery_output", "source_output", "client_output",
                             "adamw_output", "fourteen_output", "conv_output",
                             "remaining_output", "parameters_output", "pool_output",
                             "dropout_output", "gather_output", "pure_shrink_output")]
    output = Path(args.output).resolve()
    result = (run_source if args.mode == "run" else read_source)(*bound, *previous, output)
    sys.stdout.buffer.write(bound[2].encode(result))


if __name__ == "__main__":
    main()
