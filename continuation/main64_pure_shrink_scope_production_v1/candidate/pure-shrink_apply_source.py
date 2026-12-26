#!/usr/bin/env python3
"""Compose fixed pure and Shrink SOURCE transforms after complete Gather/Concat.

This producer preserves the original 64-module ABI and all fourteen limits.
It creates independent source82/client14 trees and grants no native qualification.
"""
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

PREFIX = "continuation/main_f32_current86_pure_shrink_v1"
SCHEMA = "heptatorch.main-f32-current86.pure-shrink.input.v1"
PROFILE = "main-f32-current86-adamw-fourteen-conv-remaining-cfg9-parameters-pool-rank4-dropout-indexedadd-gather-concat-pure-shrink-public-source-v1"
PARENT = {"path":"continuation/main_f32_current86_gather_concat_v1/apply_source.py","blob_sha":"31883bf7bfcdb71136472f6a556fd78068712080","bytes":35859,"sha256":"4010363bb9402bff76e6e5e41bad07ee6fbe402270e73cdec81c0610de28e1bc"}
PARENT_INPUT = {"path":"continuation/main_f32_current86_gather_concat_v1/input.json","blob_sha":"95fec72c3f9d854caca8d6d8f67ff0749b5fe967","bytes":204678,"sha256":"8548b421f9b146fea6c423b14ccf3e180bbe1aa070c90653e3c2cf0b1bb67ad3"}
PARENT_READY = {"path":"continuation/main_f32_current86_gather_concat_v1/READY-source.json","blob_sha":"c5e1ab72fd111825caae2ec3c41517856e598072","bytes":224649,"sha256":"c35982c0208b3a7bfca9ca152e2144d230f47ef4857c106ce614468f461628fd"}
COMPONENT_PROGRAM = {"path":"continuation/main_f32_current86_pure_shrink_v1/function-composition-v1/compose_functions.py","blob_sha":"21b2147f1ce3b3ac0b4b8d3d32a9bcd4fe1dc680","bytes":8167,"sha256":"f0c7ecd64786a4d54285a7c6cc475978b098fba2522141f94958036da1752a1c"}
COMPONENT_INPUT = {"path":"continuation/main_f32_current86_pure_shrink_v1/function-composition-v1/input.json","blob_sha":"24442146dc1ffbd08fe47d0a5dfe58acad388c35","bytes":48380,"sha256":"93282426fe867f17f065b706b5295251f98287c17842eb33001cc869c910cc2c"}
COMPONENT_READY = {"path":"continuation/main_f32_current86_pure_shrink_v1/function-composition-v1/READY.json","blob_sha":"2da664f368df701ff8719f5527bb67b03c9d704c","bytes":59488,"sha256":"bc44bf4eac55ecdaa5eff8035e4e96d099e2523a26e03dae6640bceedde8d9e7"}
TYPED_HELPERS = {"blob_sha":"2802d523d91ae57dfeaa637c07b039027600ae82","bytes":13804,"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/ORIGINAL_TRANSPARENT_CFG_TRANSFORM.py","sha256":"96292ef9913680ee79c0cb6ccd42d8afdd0fc89ea75a9a3f5a6ce65c978d6985"}
SOURCE = "tools/current_runtime/source/"
RUNTIME = SOURCE + "runtime.hepta"
MANIFEST = SOURCE + "manifest.json"
BUILDER = "tools/current_runtime/build.py"
TARGETS = ("capacity_f32_elu_celu_gelu_forward_r46_v1", "native_f32_shrink",
           "native_gelu_onednn_forward", "native_gelu_onednn_minimax_coefficient",
           "native_rrelu_rng_refresh")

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
    P = module(initial_read(path, PARENT), path, "complete_Gather_Concat_parent")
    gather_binding = P.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])
    require(len(gather_binding) == 6 and gather_binding[0] == root,
            "complete original six-slot Gather and Concat binding")
    R = gather_binding[2]
    path = Path(input_path).resolve(strict=True)
    require(path == R.relative(root, PREFIX + "/input.json"),
            "fixed independent pure and Shrink input")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "complete input SHA")
    I = R.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE
            and R.same(I["parent_program"], PARENT)
            and R.same(I["parent_input"], PARENT_INPUT)
            and R.same(I["parent_ready"], PARENT_READY),
            "complete fixed Gather and Concat parent and independent SOURCE profile")
    program = R.relative(root, I["program"]["path"])
    R.complete(program, I["program"])
    require(program.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "executing fixed complete pure and Shrink producer")
    paths = [p["path"] for p in I["files"]]
    require(len(paths) == len(set(paths)) == I["file_count"]
            and sum(p["bytes"] for p in I["files"]) == I["full_file_bytes"]
            and sum(p["path"].endswith(".py") for p in I["files"]) == I["python_files"],
            "complete declared runtime census")
    fixed = {p["path"]: p for p in I["files"]}
    for pin in gather_binding[4]["files"]:
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every complete original Gather and Concat runtime input preserved")
    for pin in I["files"]:
        R.complete(R.relative(root, pin["path"]), pin)
    R.complete(R.relative(root, PARENT_READY["path"]), PARENT_READY)
    for pin in (COMPONENT_PROGRAM, COMPONENT_INPUT, COMPONENT_READY):
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "fixed complete function component is a declared runtime input")
    require(sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
            "actual CPython3.12 -I -S -B with assertions enabled")
    return root, P, R, gather_binding, I, input_fact


def read_component(root, A, R, D, facts):
    require(R.same(D["function_component"]["program"], COMPONENT_PROGRAM)
            and R.same(D["function_component"]["input"], COMPONENT_INPUT)
            and R.same(D["function_component"]["ready"], COMPONENT_READY),
            "unchanged complete five-function component binding")
    CI = R.decode(A.fixed(root, R, COMPONENT_INPUT, facts))
    CD = R.decode(A.fixed(root, R, CI["derivation"], facts))
    require(CI["schema"] == "heptatorch.main-f32-current86.pure-shrink.function-composition.input.v1"
            and R.same(CI["program"], COMPONENT_PROGRAM)
            and R.same(CD["program"], COMPONENT_PROGRAM)
            and R.same(CI["derivation"], D["function_component"]["derivation"])
            and [row["name"] for row in CI["functions"]] == list(TARGETS)
            and len(CI["files"]) == 63
            and len({p["path"] for p in CI["files"]}) == 63,
            "complete original component and exact five targets")
    raws = {}
    for pin in CI["files"]:
        raws[pin["path"]] = A.fixed(root, R, pin, facts)
    require(R.same(CD["original_limits"], R.LIMITS)
            and CI["required_future_parent"]["final_program_pin"] is None
            and CI["required_future_parent"]["final_input_pin"] is None
            and CI["required_future_parent"]["final_READY_pin"] is None,
            "historical component remains frozen; this producer binds the actual Gather parent")
    K = A.module(raws[COMPONENT_PROGRAM["path"]], root / COMPONENT_PROGRAM["path"],
                 "complete_original_pure_Shrink_composition")
    require(tuple(K.TARGETS) == TARGETS, "complete fixed composition population")
    capsules = {}
    for name, expected_prefix, expected_count in (
            ("unit16-shrink", "tools/current_runtime/ordinary_f32_capacity_unit16_shrink_r46_v1/", 21),
            ("pure", "tools/current_runtime/ordinary_f32_capacity_pure_shared_forward_r46_v1/", 43)):
        item = D["original_capsules"][name]
        require(item["prefix"] == expected_prefix
                and item["lock_file_count"] == expected_count,
                "fixed original complete capsule domain")
        local = {path[len(expected_prefix):]: A.fixed(root, R, pin, facts)
                 for path, pin in item["files"].items() if path.startswith(expected_prefix)}
        require(len(local) == len(item["files"]) == expected_count + 1,
                "complete original capsule files including LOCK")
        E = R.decode(local["SOURCE_INDEX.json"])
        require(R.same(E["limits"], R.LIMITS) and len(E["limits"]) == 14
                and E["behavior_qualified"] is False
                and E["cumulative_capacity_blocker_closed"] is False,
                "historical capsule qualification and all fourteen limits remain unchanged")
        V = E["variants"][name]
        require(not V["added"] and not V["removed_imports"]
                and V["units"] == 64 and V["behavior_qualified"] is False,
                "no added function or module ABI mutation")
        J = A.module(local["rebuild.py"], root / expected_prefix / "rebuild.py",
                     "original_" + name.replace("-", "_") + "_scope_reader")
        lock = J.inventory(root / expected_prefix, "LOCK.json")
        require(set(local) == set(lock["files"]) | {"LOCK.json"}
                and len(lock["files"]) == expected_count,
                "actual original whole capsule inventory and physical file modes")
        for relative, expected in lock["files"].items():
            require(J.pin(local[relative]) == {k: expected[k] for k in ("bytes", "sha256")},
                    "every complete original locked file")
        X = A.module(local[V["transform"]["path"]],
                     root / expected_prefix / V["transform"]["path"],
                     "original_" + name.replace("-", "_") + "_transform")
        capsules[name] = {"item": item, "index": E, "variant": V, "raws": local,
                          "namespace": root / expected_prefix, "reader": J, "transform": X}
    S, P = capsules["unit16-shrink"], capsules["pure"]
    SV, PV = S["variant"], P["variant"]
    require(set(SV["changed"]) == set(TARGETS[:2])
            and set(PV["changed"]) == {TARGETS[0], *TARGETS[2:]},
            "the original shared helper is the only overlap")
    symbolic = A.module(S["raws"][SV["symbolic"]["path"]],
                        S["namespace"] / SV["symbolic"]["path"],
                        "original_complete_Shrink_symbolic_model")
    require(S["raws"][SV["symbolic"]["path"]].startswith(
                P["raws"][PV["transform"]["path"]]),
            "original complete pure symbolic prefix retained in Shrink model")
    for name, cap in capsules.items():
        history = cap["reader"].parse(cap["raws"]["HISTORY.json"])
        require(len(history["records"]) == D["history_records"][name],
                "every original historical record including original failures retained")
        require(cap["raws"]["PROVENANCE.json"]
                == A.fixed(root, R, D["history_files"][name]["provenance"], facts)
                and cap["raws"]["HISTORY.json"]
                == A.fixed(root, R, D["history_files"][name]["history"], facts),
                "whole original history and provenance remain exact")
    T = A.module(A.fixed(root, R, TYPED_HELPERS, facts), root / TYPED_HELPERS["path"],
                 "original_complete_CFG_typed_helpers")
    require(R.same(D["typed_helpers"], TYPED_HELPERS), "fixed original typed helper")
    return CI, CD, K, S, P, symbolic, T, raws


def compose_current(R, B, parsed, owners, component):
    CI, CD, K, S, P, symbolic, _, raws = component
    projected, effects = K.compose_functions(
        B, parsed, owners, S["namespace"], S["index"], S["reader"], S["transform"],
        symbolic, P["namespace"], P["index"], P["reader"], P["transform"])
    require(set(projected) == set(TARGETS), "exact five projected functions")
    for row in CI["functions"]:
        name = row["name"]
        require(parsed["definitions"][name] == raws[row["before"]["path"]]
                and projected[name] == raws[row["after"]["path"]]
                and owners[name] == row["owner"],
                "complete fixed component before/after and current owner")
    fields = {"ComposedPureProofRaw": "pure_effect_on_extended_helper",
              "ComposedShrinkProofRaw": "combined_shrink_effect",
              "ReverseOrderProofRaw": "pure_then_shrink_effect"}
    for key, field in fields.items():
        raw = raws[CI["composed_proofs"][key]["path"]]
        require(S["reader"].enc(S["reader"].parse(raw)) == S["reader"].enc(effects[field]),
                "all complete original composed effect records and exact integers")
    require(effects["both_complete_function_composition_orders_equal"] is True
            and effects["combined_shrink_effect"]["new_shrink_private_kinds"] == [67, 68],
            "both real transform orders agree and Shrink private kinds remain intact")
    return projected, effects


def construct(root, P, R, gather_binding, I, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output, remaining_output,
              parameters_output, pool_output, dropout_output, gather_output):
    parent = P.read_source(*gather_binding, recovery_output, source_output, client_output,
                           adamw_output, fourteen_output, conv_output, remaining_output,
                           parameters_output, pool_output, dropout_output, gather_output)
    require(parent["status"] == "PASS_COMPLETE_STOPPED_GATHER_CONCAT_PUBLIC_SOURCE_READBACK"
            and parent["public_source_merge_complete"] is True
            and parent["qualification_transferred"] is False,
            "complete original seventeen-argument Gather source and current14 readback")
    parameters_binding = gather_binding[3][3][3]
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
            "complete Gather endpoints and separate unchanged public client14")
    before = A.whole_tree(R, gather_output / "source82", D["source82_before"])
    client = A.whole_tree(R, gather_output / "client14", D["client14"])
    require(len(before) == 82 and len(client) == 14
            and set(before) == set(D["source82_after"]),
            "exact complete source and client path sets")
    for row in PD["after_files"]:
        require(A.fixed(root, R, row["pin"], facts) == before[row["source_path"]],
                "every fixed complete Gather after file matches the physical parent")
    require(R.same(I["source_runtime"], D["after_runtime"])
            and R.same(I["source_counts"], D["after_counts"])
            and R.same(I["source82"], D["source82_after"])
            and R.same(I["client14"], D["client14"])
            and R.same(I["original14_limits"], D["original14_limits"])
            and R.same(D["original14_limits"], R.LIMITS),
            "complete successor mappings, actual counts and original limits")
    component = read_component(root, A, R, D, facts)
    B = A.module(before[BUILDER], gather_output / "source82" / BUILDER,
                 "unchanged_complete_pure_Shrink_source_builder")
    require(R.same(B.LIMITS, R.LIMITS) and len(B.LIMITS) == 14,
            "unchanged actual source builder and all fourteen limits")
    prior = A.check_sources(B, R, gather_output / "source82", before)
    parsed = B.parse_source(prior[0])
    owners = {n: u["name"] for u, _, p in prior[1]
              if u["name"] not in B.SUPPORT for n in p["definitions"]}
    projected, effects = compose_current(R, B, parsed, owners, component)
    rows = D["changed_functions"]
    require([row["name"] for row in rows] == list(TARGETS),
            "exact ordered five-function derivation")
    after = dict(before)
    for row in rows:
        name = row["name"]
        require(R.same(identity(parsed["definitions"][name]), row["before"])
                and R.same(identity(projected[name]), row["after"])
                and row["owner"] == owners[name]
                and row["source_path"] == SOURCE + "units/" + owners[name] + ".hepta",
                "complete current target identity, actual projection and owner")
        for relative in (RUNTIME, row["source_path"]):
            after[relative] = A.replace_whole(after[relative], parsed["definitions"][name],
                                                projected[name], "complete pure and Shrink projection")
    manifest = copy.deepcopy(R.decode(before[MANIFEST]))
    manifest["name"] += D["manifest_name_suffix"]
    for key in ("functions", "blocks", "instructions"):
        manifest["runtime"][key] = D["after_counts"][key]
    manifest["runtime"]["sha256"] = identity(after[RUNTIME])["sha256"]
    for unit in manifest["units"]:
        unit["sha256"] = identity(after[SOURCE + unit["path"]])["sha256"]
    after[MANIFEST] = R.encode(manifest)
    require(R.same({n: identity(b) for n, b in after.items()}, D["source82_after"])
            and R.same({n: identity(b) for n, b in client.items()}, D["client14"]),
            "all complete candidate source82 and unchanged14 identities")
    for row in D["after_files"]:
        require(A.fixed(root, R, row["pin"], facts) == after[row["source_path"]],
                "all three full candidate manifest/unit files match fixed bytes")
    require(sorted(n for n in before if before[n] != after[n])
            == sorted(D["changed_source_paths"])
            and len(D["changed_source_paths"]) == 4
            and sum(before[n] == after[n] for n in before) == 78,
            "only runtime, manifest, unit16 and unit20 change")
    inverse = dict(after)
    for row in reversed(rows):
        name = row["name"]
        for relative in (RUNTIME, row["source_path"]):
            inverse[relative] = A.replace_whole(inverse[relative], projected[name],
                parsed["definitions"][name], "complete pure and Shrink inverse")
    im = copy.deepcopy(R.decode(after[MANIFEST]))
    require(im["name"].endswith(D["manifest_name_suffix"]), "complete manifest suffix")
    im["name"] = im["name"][:-len(D["manifest_name_suffix"])]
    for key in ("functions", "blocks", "instructions"):
        im["runtime"][key] = D["before_counts"][key]
    im["runtime"]["sha256"] = identity(inverse[RUNTIME])["sha256"]
    for unit in im["units"]:
        unit["sha256"] = identity(inverse[SOURCE + unit["path"]])["sha256"]
    inverse[MANIFEST] = R.encode(im)
    require(inverse == before, "all82 whole source files inverse exactly to Gather")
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
    require(len(rows) == 5 and names == list(TARGETS), "the same five complete target functions")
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
                and summary["units_planned"] == expected["units"]
                and external == expected["external_calls"],
                "complete current physical SOURCE census including support units")
    require(old_external == 24229 and new_external == 24220
            and old_summary["blocks"] - new_summary["blocks"] == 2
            and old_summary["instructions"] - new_summary["instructions"] == 40
            and len(new_raw) - len(old_raw) == 527,
            "exact source-only five-function deltas; no native image-size inference")
    old, new = B.parse_source(old_raw), B.parse_source(new_raw)
    old_owners = {n: u["name"] for u, _, p in old_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    new_owners = {n: u["name"] for u, _, p in new_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    require(old_owners == new_owners and old["signatures"] == new["signatures"]
            and len(old["definitions"]) == len(new["definitions"]) == 4396
            and list(old["definitions"]) == list(new["definitions"]),
            "all4396 complete function signatures, order and unique owners retained")
    changed = []
    for name, body in old["definitions"].items():
        following = new["definitions"][name]
        require(body.split(b"\n", 1)[0] == following.split(b"\n", 1)[0],
                "every original complete function header retained")
        if body != following:
            changed.append(name)
        if name not in TARGETS:
            require(body == following, "all4391 other whole function bodies unchanged")
    require(set(changed) == set(TARGETS), "only the five fixed runtime definitions change")
    projected, repeated = compose_current(R, B, old, old_owners, component)
    CI, CD, K, S, P, symbolic, T, raws = component
    require(S["reader"].enc(repeated) == S["reader"].enc(effects)
            and all(projected[name] == new["definitions"][name] for name in TARGETS),
            "all original scope, transform and effect gates recompute from whole current prestate")
    actual_before, logical_before = all_unit_callers(B, old_units, TARGETS)
    actual_after, logical_after = all_unit_callers(B, new_units, TARGETS)
    require(R.same(actual_before, D["actual_complete_before_callers"])
            and R.same(actual_after, D["actual_complete_after_callers"]),
            "all64 whole physical callers, counts, ABIs and full function identities")
    scope = dict(effects["same_current_prestate_shrink_scope"]["functions"])
    pure_scope = effects["same_current_prestate_pure_scope"]
    for name, row in pure_scope["functions"].items():
        if name in scope:
            require(scope[name] == row["whole"], "original overlapping scope identities agree")
        scope[name] = row["whole"]
        require(logical_before.get(name, set()) == set(row["callers"])
                and old_owners[name] == row["owner"],
                "full64 caller scan also satisfies every original pure closed-scope caller gate")
        if pure_scope["closed_reverse_callers"] and name not in pure_scope["roots"]:
            require(logical_before.get(name, set()).issubset(set(pure_scope["functions"])),
                    "whole original pure reverse scope remains closed")
    scope.update(pure_scope["validation_functions"])
    require(len(scope) == 34 and set(scope) == set(D["complete_scope_functions"]),
            "exact34 complete original scope functions")
    scope_records = {}
    for name, original_identity in scope.items():
        body, following = old["definitions"][name], new["definitions"][name]
        scope_body_identity = identity(body)
        require({k: scope_body_identity[k] for k in ("bytes", "sha256")} == original_identity,
                "same complete current prestate satisfies original scope function pin")
        if name not in TARGETS:
            require(body == following, "all unselected scope and guard bodies unchanged")
        scope_records[name] = {"owner": old_owners[name],
                              "original_identity": original_identity,
                              "before": scope_body_identity.copy(), "after": identity(following)}
    require(R.same(scope_records, D["complete_scope_functions"]),
            "complete current before/after34 scope identities")
    helper = TARGETS[0]
    require(logical_before[helper] == set(effects["same_current_prestate_shrink_scope"]["complete_helper_callers"])
            and logical_after[helper] == logical_before[helper] | {TARGETS[1]}
            and logical_before[TARGETS[1]] == logical_after[TARGETS[1]],
            "only the existing Shrink entry joins the shared helper caller set")
    edge_changes = {}
    for target in sorted(set(logical_before) | set(logical_after)):
        prior, following = logical_before.get(target, set()), logical_after.get(target, set())
        if prior != following:
            edge_changes[target] = {"before_count": len(prior), "after_count": len(following),
                                    "added": sorted(following - prior),
                                    "removed": sorted(prior - following)}
    require(R.same(edge_changes, D["complete_caller_edge_changes"]),
            "complete whole-module caller change set is explicit")
    old_maps = {u["name"]: (u, raw, p) for u, raw, p in old_units}
    new_maps = {u["name"]: (u, raw, p) for u, raw, p in new_units}
    require(list(old_maps) == list(new_maps) and len(old_maps) == 64,
            "all64 original module names and relative order retained")
    changed_units, module_records = [], []
    for name, (_, body, parsed) in old_maps.items():
        item, following, follow = new_maps[name]
        require(parsed["imports"] == follow["imports"]
                and parsed["exports"] == follow["exports"]
                and parsed["signatures"] == follow["signatures"]
                and list(parsed["definitions"]) == list(follow["definitions"]),
                "every module keeps all original imports, exports, ABIs and declaration order")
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
    require(changed_units == ["scan3920v1_16", "scan3920v1_20"]
            and R.same(module_records, D["module_plan"]["complete_units"])
            and R.same(old_summary["module_dependencies"], new_summary["module_dependencies"])
            and R.same(new_summary["module_dependencies"], D["module_plan"]["dependencies"]),
            "only unit16/unit20 change; all other62 units and the whole module DAG remain exact")
    physical_before = sum(target.decode() in p["imports"]
                          for _, _, p in old_units for body in p["definitions"].values()
                          for target in B.CALL.findall(body))
    physical_after = sum(target.decode() in p["imports"]
                         for _, _, p in new_units for body in p["definitions"].values()
                         for target in B.CALL.findall(body))
    require(physical_before == old_external and physical_after == new_external,
            "all64 physical external calls include unchanged owners and rng support")
    require(sum(len(B.CALL.findall(new["definitions"][n])) -
                len(B.CALL.findall(old["definitions"][n])) for n in TARGETS) == -12,
            "twelve source call instructions removed; distinct from nine external relocatable calls")
    for row in D["changed_functions"]:
        require(old_owners[row["name"]] == row["owner"]
                and R.same(identity(old["definitions"][row["name"]]), row["before"])
                and R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "complete target source identities and owners")
    for key, value in D["retained_parent_bindings"].items():
        require(R.same(value, PD[key]), "every inherited repair binding unchanged")
    for key in ("original9_current86_changes", "retained_remaining9_functions",
                "retained_Dropout_IndexedAdd_functions"):
        for row in PD[key]:
            require(R.same(identity(new["definitions"][row["name"]]), row["after"]),
                    "all prior full function repairs retained")
    for row in PD["changed_functions"]:
        require(row["name"] in ("concat_shape", "gather")
                and old["definitions"][row["name"]] == new["definitions"][row["name"]]
                and R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "both whole direct-parent Gather/Concat projections retained")
    require(old["definitions"]["reduce"] == new["definitions"]["reduce"]
            and before[PD["whole_fourteen_Silu_unit"]["source_path"]]
                == after[PD["whole_fourteen_Silu_unit"]["source_path"]]
            and old["definitions"][PD["retained_Conv_parameter_function"]["name"]]
                == new["definitions"][PD["retained_Conv_parameter_function"]["name"]]
            and old["definitions"][PD["retained_Pool_function"]["name"]]
                == new["definitions"][PD["retained_Pool_function"]["name"]],
            "whole AdamW reduce, fourteen-forward Silu, Conv parameters and Pool retained")
    typed = {"before": verify_typed(R, T, old, list(TARGETS)),
             "after": verify_typed(R, T, new, list(TARGETS))}
    for cap in (S, P):
        cap["reader"].inventory(cap["namespace"], "LOCK.json")
    return {"source_summary": new_summary, "external_calls": new_external,
            "all4396_old_ABIs_and_owners_preserved": True,
            "all4391_other_functions_whole_unchanged": True,
            "all62_other_units_whole_unchanged": True,
            "all64_imports_exports_and_module_edges_preserved": True,
            "all_inherited_repairs_and_public14_preserved": True,
            "actual_original_function_composition": effects,
            "actual_complete_scope_functions": scope_records,
            "actual_all64_before_callers": actual_before,
            "actual_all64_after_callers": actual_after,
            "complete_caller_edge_changes": edge_changes,
            "typed_complete_states": typed, "typed_helper": TYPED_HELPERS,
            "complete_original_capsule_inventories_rechecked": True,
            "original_history_records": D["history_records"],
            "historical_4374_prepare_or_cold_not_called": True,
            "original14_limits": B.LIMITS, "source_bytes_added": 527,
            "source_blocks_removed": 2, "source_instructions_removed": 40,
            "source_external_calls_removed": 9, "source_call_instructions_removed": 12,
            "native_image_size_not_measured": True}

def calculate(root, P, R, gather_binding, I, input_fact, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output, remaining_output,
              parameters_output, pool_output, dropout_output, gather_output, output):
    before, after, client, D, PD, component, parent, facts, effects = construct(
        root, P, R, gather_binding, I, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output,
        pool_output, dropout_output, gather_output)
    parameters_binding = gather_binding[3][3][3]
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
                 "pure_Shrink_unchanged_builder")
    require(before[BUILDER] == after[BUILDER] and R.same(B.LIMITS, R.LIMITS)
            and len(B.LIMITS) == 14, "unchanged complete builder and14 limits")
    prior = A.check_sources(B, R, gather_output / "source82", before)
    candidate = A.check_sources(B, R, output / "source82", after)
    proof = verify_hia(root, A, R, B, before, after, D, PD, component,
                       effects, prior, candidate)
    C = parameters_binding[3][3][3][3][1]
    for name, raw in client.items():
        compile(raw, name, "exec")
    imports = C.import_complete_client(R, output, D["client14"])
    require(R.same(imports, parent["report"]["value"]["actual_python_source_import"]),
            "complete current14 import/export facts unchanged")
    return {"schema": "heptatorch.main-f32-current86.pure-shrink.report.v1",
            "status": "PASS_COMPLETE_PURE_SHRINK_PUBLIC_SOURCE_ONLY",
            "profile": PROFILE, "input": input_fact, "derivation": I["derivation"],
            "parent_Gather_Concat_source_readback": parent,
            "source_runtime": D["after_runtime"], "source_checks": proof,
            "source82_count": 82, "source82_changed": 4, "source82_unchanged": 78,
            "whole_client14": D["client14"], "client14_count": 14,
            "all14_clients_whole_unchanged": True, "actual_python_source_import": imports,
            "fixed_input_facts": [facts[k] for k in sorted(facts)], "output_facts": outputs,
            "public_source_merge_complete": True, "cold_build_executed": False,
            "native_executed": False, "Torch_executed": False,
            "numerical_qualification": False, "compatibility_qualification": False,
            "qualification_transferred": False,
            "independent_component_image_savings_transferred": False,
            "source_units_are_not_image_link_qualification": True, "refs_written": False}


def read_source(root, P, R, gather_binding, I, input_fact, recovery_output, source_output,
                client_output, adamw_output, fourteen_output, conv_output, remaining_output,
                parameters_output, pool_output, dropout_output, gather_output, output):
    raw, fact = R.complete(output / "REPORT.json")
    value = calculate(root, P, R, gather_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, pool_output, dropout_output, gather_output, output)
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "complete independent successor report bytes and whole JSON value")
    return {"status": "PASS_COMPLETE_STOPPED_PURE_SHRINK_PUBLIC_SOURCE_READBACK",
            "report": {"fact": fact, "value": value}, "profile": PROFILE,
            "public_source_merge_complete": True, "native_executed": False,
            "Torch_executed": False, "numerical_qualification": False,
            "compatibility_qualification": False, "qualification_transferred": False}


def run_source(root, P, R, gather_binding, I, input_fact, recovery_output, source_output,
               client_output, adamw_output, fourteen_output, conv_output, remaining_output,
               parameters_output, pool_output, dropout_output, gather_output, output):
    require(not output.exists() and not output.is_symlink()
            and all(base != output and base not in output.parents and output not in base.parents
                    for base in (root, recovery_output, source_output, client_output,
                                 adamw_output, fourteen_output, conv_output, remaining_output,
                                 parameters_output, pool_output, dropout_output, gather_output)),
            "fresh independent output outside all verified source/client trees")
    _, source, client, _, _, _, _, _, _ = construct(
        root, P, R, gather_binding, I, recovery_output, source_output,
        client_output, adamw_output, fourteen_output, conv_output, remaining_output,
        parameters_output, pool_output, dropout_output, gather_output)
    output.mkdir(parents=True)
    for domain, values in (("source82", source), ("client14", client)):
        for name, raw in sorted(values.items()):
            R.write_new(R.relative(output, domain + "/" + name), raw)
    value = calculate(root, P, R, gather_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, pool_output, dropout_output, gather_output, output)
    R.write_new(output / "REPORT.json", R.encode(value))
    return read_source(root, P, R, gather_binding, I, input_fact, recovery_output,
                       source_output, client_output, adamw_output, fourteen_output,
                       conv_output, remaining_output, parameters_output, pool_output, dropout_output, gather_output, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "input", "input-sha256", "recovery-output", "source-output",
                 "client-output", "adamw-output", "fourteen-output", "conv-output",
                 "remaining-output", "parameters-output", "pool-output", "dropout-output", "gather-output", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    args = parser.parse_args()
    bound = bind(args.repository, args.input, args.input_sha256)
    previous = [Path(getattr(args, name)).resolve(strict=True)
                for name in ("recovery_output", "source_output", "client_output",
                             "adamw_output", "fourteen_output", "conv_output",
                             "remaining_output", "parameters_output", "pool_output", "dropout_output", "gather_output")]
    output = Path(args.output).resolve()
    result = (run_source if args.mode == "run" else read_source)(*bound, *previous, output)
    sys.stdout.buffer.write(bound[2].encode(result))


if __name__ == "__main__":
    main()
