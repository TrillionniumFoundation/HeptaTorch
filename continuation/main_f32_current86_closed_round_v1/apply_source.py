#!/usr/bin/env python3
"""Seven-function physical SOURCE successor after the independent BatchNorm stage.

This producer binds the sealed independent BatchNorm physical parent.
It executes the complete original nineteen-argument parent SOURCE read before
applying the unchanged four closed-CFG and three round/sign alias transforms.
It creates an independent source82/client14 tree and grants no native qualification.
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

PREFIX = "continuation/main_f32_current86_closed_round_v1"
SCHEMA = "heptatorch.main-f32-current86.closed-round.input.v1"
PROFILE = "main-f32-current86-after-batchnorm-closed4-round3-public-source-v1"
PARENT = {"path":"continuation/main_f32_current86_batchnorm_cfg_v1/apply_source.py","blob_sha":"378cd90d4cf8f9bbd9423550ad1a5bdd5b426206","bytes":38530,"sha256":"a25b6df9dc79d02af89f97153e0cf8e1e118f5f6c8a87f928ec3fc59ac9b612b"}
PARENT_INPUT = {"path":"continuation/main_f32_current86_batchnorm_cfg_v1/input.json","blob_sha":"9cd624a843e06b900e4c9d05020efba3f93ebbb0","bytes":247012,"sha256":"6049d164de744e526f3b1fc39cc445e825216ad65b942a811f4ac34bdd5a71b9"}
PARENT_READY = {"path":"continuation/main_f32_current86_batchnorm_cfg_v1/READY-source.json","blob_sha":"54e368a9388c278418cdc5e4e702dae6452bf50d","bytes":294358,"sha256":"097407ba4f1ce38f2dab070839649b60e3b8a6c0048302da88f6076502d33fff"}
COMPONENT_READY = {"path":"continuation/main_f32_closed_round_functions_v1/READY.json","blob_sha":"2169221ccc2f683edb1e55e8992fccf91161e83e","bytes":32291,"sha256":"1e23ed8e0d24e067dc4cc0c4b488da377d6b9c35a818dd163c59ec7b6271a5f2"}
COMPONENT_PROGRAM = {"path":"continuation/main_f32_closed_round_functions_v1/compose_functions.py","blob_sha":"9dd3dc5abd2dd134246bb3b090becdd6ee7f67fa","bytes":12835,"sha256":"8d960b85a47c15851257d249a26faa3416d158dfb72bff6e2d5df08f01600082"}
COMPONENT_INPUT = {"path":"continuation/main_f32_closed_round_functions_v1/input.json","blob_sha":"c2e3dd3270bd317bad932bf6c098df88257ae696","bytes":17969,"sha256":"6f35d9fc14572ca6b6533449ab01c1a73b1e47e8a96908be7c4122ac7793f3bf"}
TYPED_HELPERS = {"blob_sha":"2802d523d91ae57dfeaa637c07b039027600ae82","bytes":13804,"path":"tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/ORIGINAL_TRANSPARENT_CFG_TRANSFORM.py","sha256":"96292ef9913680ee79c0cb6ccd42d8afdd0fc89ea75a9a3f5a6ce65c978d6985"}
ORIGINAL_LIMITS = {"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}

CAPSULE_LOCKS = {"closed":{"path":"tools/current_runtime/ordinary_f32_capacity_closed_cfg_r46_v1/LOCK.json","blob_sha":"99f36289414d6fbe9485dfd847dd78846fde0c72","bytes":4453,"sha256":"f8af0b424740752fa045ffc116b7d4e82b56eb585edaadd1f6431daf38750759"},"round":{"path":"tools/current_runtime/ordinary_f32_capacity_round_sign_r46_v1/LOCK.json","blob_sha":"265175dfed9725a027097edc9eafa21938fde9f5","bytes":2774,"sha256":"054e40f76e8e4d9b6ccacfd37a83f53ac2a4167b2acb60e76e5cb5674006b7be"}}
SOURCE = "tools/current_runtime/source/"
RUNTIME = SOURCE + "runtime.hepta"
MANIFEST = SOURCE + "manifest.json"
BUILDER = "tools/current_runtime/build.py"
CLOSED_NAMESPACE = "tools/current_runtime/ordinary_f32_capacity_closed_cfg_r46_v1"
ROUND_NAMESPACE = "tools/current_runtime/ordinary_f32_capacity_round_sign_r46_v1"
TARGETS = (
    "mish_inplace_execute32_r46_v1",
    "native_f32_nan_to_num",
    "native_f32_nan_to_num_word",
    "native_f32_prelu",
    "opt_in_rounding_f32_backward",
    "opt_in_sign_f32_backward",
    "rankn_rounding_f32_word",
)
CHANGED_UNITS = (
    "hardsigmoid_inplace_r46_v1",
    "scan3920v1_11", "scan3920v1_15", "scan3920v1_16",
)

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




def require_bound():
    for pin in (PARENT, PARENT_INPUT, PARENT_READY, COMPONENT_READY):
        require(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
                and len(pin["blob_sha"]) == 40 and len(pin["sha256"]) == 64
                and type(pin["bytes"]) is int and pin["bytes"] >= 0,
                "complete final independent BatchNorm and component READY pins required")


def bind(repository, input_path, input_sha256):
    require_bound()
    root = Path(repository).resolve(strict=True)
    path = root / PARENT["path"]
    P = module(initial_read(path, PARENT), path, "complete_independent_BatchNorm_parent")
    bn_binding = P.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])
    require(len(bn_binding) == 6 and bn_binding[0] == root,
            "complete original six-slot independent BatchNorm binding")
    R = bn_binding[2]
    path = Path(input_path).resolve(strict=True)
    require(path == R.relative(root, PREFIX + "/input.json"),
            "fixed independent seven-function input")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "complete input SHA")
    I = R.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE
            and I["execution_ready"] is True
            and R.same(I["parent_program"], PARENT)
            and R.same(I["parent_input"], PARENT_INPUT)
            and R.same(I["parent_ready"], PARENT_READY)
            and R.same(I["function_component"]["program"], COMPONENT_PROGRAM)
            and R.same(I["function_component"]["input"], COMPONENT_INPUT)
            and R.same(I["function_component"]["ready"], COMPONENT_READY),
            "sealed independent BN parent and immutable seven-function component")
    program = R.relative(root, I["program"]["path"])
    R.complete(program, I["program"])
    require(program.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "executing fixed complete seven-function producer")
    paths = [p["path"] for p in I["files"]]
    require(len(paths) == len(set(paths)) == I["file_count"]
            and sum(p["bytes"] for p in I["files"]) == I["full_file_bytes"]
            and sum(p["path"].endswith(".py") for p in I["files"]) == I["python_files"],
            "complete declared runtime census")
    fixed = {p["path"]: p for p in I["files"]}
    for pin in bn_binding[4]["files"]:
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every complete fixed BatchNorm runtime input preserved")
    for pin in I["files"]:
        R.complete(R.relative(root, pin["path"]), pin)
    for pin in (PARENT_READY, COMPONENT_PROGRAM, COMPONENT_INPUT, COMPONENT_READY,
                TYPED_HELPERS):
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "all fixed parent/component/typed source inputs declared")
        R.complete(R.relative(root, pin["path"]), pin)
    require(R.same(I["original14_limits"], ORIGINAL_LIMITS)
            and R.same(R.LIMITS, ORIGINAL_LIMITS) and len(R.LIMITS) == 14,
            "original fourteen toolchain limits")
    require(sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
            "actual CPython3.12 -I -S -B with assertions enabled")
    return root, P, R, bn_binding, I, input_fact


def services(P, bn_binding):
    require(len(bn_binding) == 6 and len(bn_binding[3]) == 6,
            "actual complete BN and pure/Shrink bindings")
    A, C = P.services(bn_binding[3])
    return A, C



def read_component(root, A, R, I, D, facts):
    fixed = {p["path"]: p for p in I["files"]}

    def take(pin):
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "complete component dependency is a declared fixed runtime input")
        return A.fixed(root, R, pin, facts)

    CI = R.decode(take(COMPONENT_INPUT))
    require(CI["schema"] == "heptatorch.closed-round.seven-function-component.input.v1"
            and R.same(CI["program"], COMPONENT_PROGRAM)
            and CI["parent_unbound"] is True
            and R.same(CI["limits"], ORIGINAL_LIMITS)
            and R.same(D["function_component"]["program"], COMPONENT_PROGRAM)
            and R.same(D["function_component"]["input"], COMPONENT_INPUT)
            and R.same(D["function_component"]["ready"], COMPONENT_READY),
            "original unbound component retained separately from this actual physical parent")
    take(COMPONENT_READY)
    originals = CI["original_files"]
    require(len(originals) == CI["files"] == 29
            and len({p["path"] for p in originals}) == 29
            and sum(p["bytes"] for p in originals) == CI["bytes"]
            and sum(p["path"].endswith(".py") for p in originals) == CI["python"] == 5,
            "complete unchanged original seven-function component inventory")
    raws = {p["path"]: take(p) for p in originals}
    take(CI["original_local_component"])
    K = A.module(raws[COMPONENT_PROGRAM["path"]],
                 root / COMPONENT_PROGRAM["path"], "fixed_closed_round_composer")
    require(tuple(K.TARGETS) == TARGETS and len(set(TARGETS)) == 7,
            "the same four closed-CFG and three alias target names")
    closed_ns = R.relative(root, CLOSED_NAMESPACE)
    round_ns = R.relative(root, ROUND_NAMESPACE)
    C = A.module(raws[CLOSED_NAMESPACE + "/rebuild.py"], closed_ns / "rebuild.py",
                 "original_closed_rebuild_SOURCE_helpers")
    G = A.module(raws[CLOSED_NAMESPACE + "/variants/closed-f32-cfg/TRANSFORM.py"],
                 closed_ns / "variants/closed-f32-cfg/TRANSFORM.py",
                 "original_closed_full_local_cfg_projection")
    N = A.module(raws[ROUND_NAMESPACE + "/rebuild.py"], round_ns / "rebuild.py",
                 "original_round_rebuild_SOURCE_helpers")
    T = A.module(raws[ROUND_NAMESPACE + "/TRANSFORM.py"], round_ns / "TRANSFORM.py",
                 "original_round_alias_transform")
    closed_index = C.parse(raws[CLOSED_NAMESPACE + "/SOURCE_INDEX.json"])
    round_index = R.decode(raws[ROUND_NAMESPACE + "/SOURCE_INDEX.json"])
    require(R.same(closed_index["limits"], ORIGINAL_LIMITS)
            and R.same(round_index["limits"], ORIGINAL_LIMITS),
            "original closed and round capsule limits retained")
    spec = CI["original_all11"]
    pm_raw = raws[spec["manifest"]["path"]]
    pm = R.decode(pm_raw)
    fields = ("schema", "original_path", "whole", "parts", "method")
    require(set(pm) == set(fields)
            and R.same(pm, {key: spec[key] for key in fields})
            and len(pm["parts"]) == 2,
            "complete original eleven-effect proof carrier manifest")
    pieces, offset = [], 0
    for pin in pm["parts"]:
        require(type(pin["offset"]) is int and pin["offset"] == offset,
                "all original proof byte offsets are consecutive")
        body = raws[pin["path"]]
        require(len(body) == pin["bytes"]
                and R.same(identity(body), {k: pin[k] for k in ("blob_sha", "bytes", "sha256")}),
                "complete original proof carrier identity")
        pieces.append(body)
        offset += len(body)
    all11 = b"".join(pieces)
    require(offset == 1175802 and R.same(identity(all11), pm["whole"]),
            "original complete all-eleven proof bytes; no index substituted")
    capsule_rows = {}
    for key, ns, reader in (("closed", closed_ns, C), ("round", round_ns, N)):
        cap = D["original_capsules"][key]
        require(cap["prefix"] == (CLOSED_NAMESPACE if key == "closed" else ROUND_NAMESPACE)
                and R.same(cap["lock"], CAPSULE_LOCKS[key]),
                "complete original capsule namespace and unchanged LOCK identity")
        for pin in cap["files"].values():
            body = take(pin)
            if pin["path"] in raws:
                require(raws[pin["path"]] == body, "shared component/capsule bytes agree")
            raws[pin["path"]] = body
        lock = reader.inventory(ns, "LOCK.json", cap["lock"])
        expected_paths = {cap["prefix"] + "/" + rel for rel in lock["files"]}
        expected_paths.add(cap["lock"]["path"])
        require(set(cap["files"]) == expected_paths
                and len(lock["files"]) == cap["locked_file_count"]
                and len(cap["files"]) == (24 if key == "closed" else 15),
                "all original capsule files and no extra physical paths")
        capsule_rows[key] = {"lock": cap["lock"], "files": len(cap["files"]),
                             "locked_files": len(lock["files"])}
    require(raws[pm["original_path"]] == all11,
            "actual original ALL11 file equals both complete pinned carriers")
    closed_history = C.parse(raws[CLOSED_NAMESPACE + "/HISTORY.json"])
    require(len(closed_history["records"]) == 3
            and R.same(closed_history, D["original_history"]["closed"]),
            "complete three original closed-CFG history records retained")
    round_history = {
        "source_index": identity(raws[ROUND_NAMESPACE + "/SOURCE_INDEX.json"]),
        "original_source_pin": round_index["original_source_pin"],
        "original_cold_pin": round_index["original_cold_pin"]}
    require(R.same(round_history, D["original_history"]["round"]),
            "complete original round source/cold provenance remains historical")
    typed_raw = take(TYPED_HELPERS)
    typed = A.module(typed_raw, root / TYPED_HELPERS["path"],
                     "unchanged_complete_typed_SOURCE_helpers")
    require(R.same(D["typed_helpers"], TYPED_HELPERS),
            "fixed generic typed SOURCE helper")
    return {"input": CI, "composer": K, "closed_reader": C,
            "closed_transform": G, "closed_namespace": closed_ns,
            "closed_index": closed_index, "round_reader": N, "round_transform": T,
            "round_namespace": round_ns, "round_index": round_index,
            "all11": all11, "typed": typed, "raws": raws,
            "capsule_inventory": capsule_rows, "closed_history": closed_history,
            "round_history": round_history}


def compose_current(R, B, parsed, owners, component):
    CI, K = component["input"], component["composer"]
    replacements, effect = K.compose_functions(
        B, parsed, owners,
        component["closed_namespace"], component["closed_index"],
        component["closed_reader"], component["closed_transform"],
        component["all11"], component["round_namespace"], component["round_index"],
        component["round_reader"], component["round_transform"])
    require(set(replacements) == set(TARGETS) == set(CI["targets"]),
            "exact seven complete replacements from original transform algorithms")
    for name in TARGETS:
        row = CI["targets"][name]
        require(parsed["definitions"][name] == component["raws"][row["before"]["path"]]
                and replacements[name] == component["raws"][row["after"]["path"]]
                and owners[name] == row["owner"],
                "whole current preimage, projected after and original owner")
    require(effect["both_complete_function_map_orders_equal"] is True
            and effect["same_actual_parent_prestate"] is True
            and effect["BatchNorm_scope_invoked_on_combined_map"] is False,
            "seven changes share one real BN parent; no synthetic BN scope after")
    require(len(effect["original_closed_scope"]["functions"]) == 11
            and len(effect["original_closed_all11_effect"]) == 11
            and set(effect["original_closed_four_effect"]) == set(K.CLOSED_TARGETS)
            and len(effect["original_three_round_alias_effect"]["aliases"]) == 3,
            "all eleven original effects, four selected effects and three aliases retained")
    encoded = component["closed_reader"].enc(effect)
    effect = R.decode(encoded)
    require(component["closed_reader"].enc(effect) == encoded,
            "complete proof uses the original exact JSON encoding with stable JSON types")
    return replacements, effect


def import_projection(raw, parsed, K):
    declaration = K.IMPORT_DECLARATION.encode()
    inserted = declaration
    require(K.CANONICAL_WORD not in parsed["signatures"]
            and K.CANONICAL_WORD not in parsed["imports"]
            and K.DEPENDENCY_WITNESS in parsed["imports"]
            and raw.count(declaration) == 0,
            "exact new unit11 import and existing dependency witness")
    name = next(iter(parsed["definitions"]))
    first = parsed["definitions"][name]
    require(raw.count(first) == 1, "unique complete first physical unit definition")
    offset = raw.index(first)
    require(offset == 0 or raw[offset - 1:offset] == b"\n",
            "new declaration is inserted at a complete top-level definition boundary")
    following = raw[:offset] + inserted + raw[offset:]
    require(following.count(inserted) == 1
            and following.replace(inserted, b"", 1) == raw,
            "whole physical unit inverse for the unique import insertion")
    return following, {"unit": K.IMPORT_UNIT, "offset": offset,
                       "first_definition": name, "inserted_text": inserted.decode(),
                       "before": identity(raw), "after": identity(following),
                       "whole_inverse": True}



def construct(root, P, R, bn_binding, I, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output,
              remaining_output, parameters_output, pool_output, dropout_output,
              gather_output, pure_shrink_output, batchnorm_output):
    parent = P.read_source(*bn_binding, recovery_output, source_output, client_output,
                           adamw_output, fourteen_output, conv_output, remaining_output,
                           parameters_output, pool_output, dropout_output, gather_output,
                           pure_shrink_output, batchnorm_output)
    require(parent["status"] == "PASS_COMPLETE_STOPPED_BATCHNORM_CFG_PUBLIC_SOURCE_READBACK"
            and parent["public_source_merge_complete"] is True
            and parent["qualification_transferred"] is False,
            "complete real nineteen-argument independent BatchNorm physical readback")
    A, C = services(P, bn_binding)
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
            "full final BN endpoints; old pure/Shrink is not substituted for this parent")
    before = A.whole_tree(R, batchnorm_output / "source82", D["source82_before"])
    client = A.whole_tree(R, batchnorm_output / "client14", D["client14"])
    require(len(before) == 82 and len(client) == 14
            and set(before) == set(D["source82_after"]),
            "exact complete physical parent82 and unchanged public14 path sets")
    for row in PD["after_files"]:
        require(A.fixed(root, R, row["pin"], facts) == before[row["source_path"]],
                "all fixed complete BN after files match the actual physical parent")
    require(R.same(I["source_runtime"], D["after_runtime"])
            and R.same(I["source_counts"], D["after_counts"])
            and R.same(I["source82"], D["source82_after"])
            and R.same(I["client14"], D["client14"])
            and R.same(I["original14_limits"], D["original14_limits"])
            and R.same(D["original14_limits"], ORIGINAL_LIMITS),
            "complete final mappings and measured SOURCE counts; unchanged original limits")
    component = read_component(root, A, R, I, D, facts)
    B = A.module(before[BUILDER], batchnorm_output / "source82" / BUILDER,
                 "unchanged_complete_closed_round_source_builder")
    require(R.same(B.LIMITS, ORIGINAL_LIMITS) and len(B.LIMITS) == 14,
            "unchanged source builder and all fourteen limits")
    prior = A.check_sources(B, R, batchnorm_output / "source82", before)
    parsed = B.parse_source(prior[0])
    owners = {n: u["name"] for u, _, p in prior[1]
              if u["name"] not in B.SUPPORT for n in p["definitions"]}
    replacements, effects = compose_current(R, B, parsed, owners, component)
    K = component["composer"]
    rows = D["changed_functions"]
    require([row["name"] for row in rows] == list(TARGETS),
            "exact ordered seven-function physical derivation")
    old_units = {u["name"]: (u, raw, p) for u, raw, p in prior[1]}
    unit11_path = SOURCE + "units/" + K.IMPORT_UNIT + ".hepta"
    require(unit11_path == SOURCE + old_units[K.IMPORT_UNIT][0]["path"]
            and before[unit11_path] == old_units[K.IMPORT_UNIT][1],
            "single import is bound to the real unit11 reader output")
    after = dict(before)
    after[unit11_path], import_proof = import_projection(
        before[unit11_path], old_units[K.IMPORT_UNIT][2], K)
    require(R.same(import_proof, D["local_import_projection"]),
            "fixed complete unit11 declaration insertion and exact inverse")
    for row in rows:
        name = row["name"]
        require(R.same(identity(parsed["definitions"][name]), row["before"])
                and R.same(identity(replacements[name]), row["after"])
                and row["owner"] == owners[name]
                and row["source_path"] == SOURCE + "units/" + owners[name] + ".hepta",
                "whole actual target preimage, projected body, owner and source path")
        for relative in (RUNTIME, row["source_path"]):
            after[relative] = A.replace_whole(
                after[relative], parsed["definitions"][name], replacements[name],
                "complete original closed-CFG or round-alias function transform")
    manifest = copy.deepcopy(R.decode(before[MANIFEST]))
    manifest["name"] += D["manifest_name_suffix"]
    for key in ("functions", "blocks", "instructions"):
        manifest["runtime"][key] = D["after_counts"][key]
    manifest["runtime"]["sha256"] = identity(after[RUNTIME])["sha256"]
    for unit in manifest["units"]:
        unit["sha256"] = identity(after[SOURCE + unit["path"]])["sha256"]
    after[MANIFEST] = R.encode(manifest)
    require(R.same({n: identity(raw) for n, raw in after.items()}, D["source82_after"])
            and R.same({n: identity(raw) for n, raw in client.items()}, D["client14"]),
            "all complete derived82 and unchanged14 identities")
    for row in D["after_files"]:
        require(A.fixed(root, R, row["pin"], facts) == after[row["source_path"]],
                "all five complete candidate manifest/unit carriers match derived bytes")
    changed_paths = [RUNTIME, MANIFEST] + [
        SOURCE + "units/" + n + ".hepta" for n in CHANGED_UNITS]
    require(sorted(D["changed_source_paths"]) == sorted(changed_paths)
            and sorted(n for n in before if before[n] != after[n]) == sorted(changed_paths)
            and len(changed_paths) == 6
            and sum(before[n] == after[n] for n in before) == 76,
            "only runtime, manifest and the four fixed modules change")
    inverse = dict(after)
    for row in reversed(rows):
        name = row["name"]
        for relative in (RUNTIME, row["source_path"]):
            inverse[relative] = A.replace_whole(
                inverse[relative], replacements[name], parsed["definitions"][name],
                "complete seven-function inverse")
    inserted = import_proof["inserted_text"].encode()
    require(inverse[unit11_path].count(inserted) == 1,
            "unique whole import bytes before inverse")
    inverse[unit11_path] = inverse[unit11_path].replace(inserted, b"", 1)
    require(inverse[unit11_path] == before[unit11_path],
            "whole unit11 import and function inverse")
    im = copy.deepcopy(R.decode(after[MANIFEST]))
    suffix = D["manifest_name_suffix"]
    require(type(suffix) is str and suffix and im["name"].endswith(suffix),
            "complete manifest suffix")
    im["name"] = im["name"][:-len(suffix)]
    for key in ("functions", "blocks", "instructions"):
        im["runtime"][key] = D["before_counts"][key]
    im["runtime"]["sha256"] = identity(inverse[RUNTIME])["sha256"]
    for unit in im["units"]:
        unit["sha256"] = identity(inverse[SOURCE + unit["path"]])["sha256"]
    inverse[MANIFEST] = R.encode(im)
    require(inverse == before, "all82 complete source files inverse to the actual BN parent")
    return before, after, client, D, PD, component, parent, facts, effects, replacements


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
    require(len(rows) == 7 and names == list(TARGETS), "the same seven complete target functions")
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
                result[target][unit["name"] + "::" + caller] = {
                    "function": {k: identity(body)[k] for k in ("bytes", "sha256")},
                    "call_count": count,
                    "typed_ABI": [[t.decode() for t in sig[0]],
                                  [t.decode() for t in sig[1]],
                                  sorted(t.decode() for t in sig[2])]}
    return result, logical





def verify_hia(root, A, R, B, before, after, D, PD, component, effects,
               old_state, new_state, replacements):
    old_raw, old_units, old_summary, old_external = old_state
    new_raw, new_units, new_summary, new_external = new_state
    for summary, external, expected in ((old_summary, old_external, D["before_counts"]),
                                       (new_summary, new_external, D["after_counts"])):
        require(all(summary[k] == expected[k] for k in ("functions", "blocks", "instructions"))
                and summary["units_planned"] == expected["units"] == 64
                and summary["functions"] == 4396
                and external == expected["external_calls"],
                "both actual complete physical SOURCE counts including all support units")
    require(R.same(identity(old_raw), D["before_runtime"])
            and R.same(identity(new_raw), D["after_runtime"]),
            "both complete physical aggregate identities")
    old, new = B.parse_source(old_raw), B.parse_source(new_raw)
    source_deltas = {
        "runtime_bytes": len(new_raw) - len(old_raw),
        "blocks": new_summary["blocks"] - old_summary["blocks"],
        "instructions": new_summary["instructions"] - old_summary["instructions"],
        "external_calls": new_external - old_external,
        "call_instructions": sum(len(B.CALL.findall(body)) for body in new["definitions"].values())
                             - sum(len(B.CALL.findall(body)) for body in old["definitions"].values())}
    require(R.same(source_deltas, D["source_deltas"]),
            "all source-only deltas independently recomputed from whole physical inputs")
    old_owners = {n: u["name"] for u, _, p in old_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    new_owners = {n: u["name"] for u, _, p in new_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    require(old_owners == new_owners and old["signatures"] == new["signatures"]
            and list(old["definitions"]) == list(new["definitions"])
            and len(new["definitions"]) == 4396,
            "all original runtime ABIs, unique owners and function order retained")
    projected, repeated = compose_current(R, B, old, old_owners, component)
    K, C = component["composer"], component["closed_reader"]
    require(projected == replacements
            and C.enc(repeated) == C.enc(effects)
            and all(new["definitions"][n] == projected[n] for n in TARGETS),
            "all original scope/eleven effects/four projections/three aliases recomputed")
    physical = K.verify_physical_after(
        B, old, new, old_units, new_units, old_owners, new_owners,
        old_summary, new_summary, projected, original_limits=ORIGINAL_LIMITS)
    require(physical["actual_external_call_sites"] == new_external
            and physical["unchanged_units"] == 60,
            "original seven-function verifier sees real before/after reader outputs")
    for name, body in old["definitions"].items():
        following = new["definitions"][name]
        require(body.split(b"\n", 1)[0] == following.split(b"\n", 1)[0],
                "every complete original function header remains exact")
        if name not in TARGETS:
            require(body == following, "all4389 other whole functions including BN remain exact")
    require(set(n for n in old["definitions"]
                if old["definitions"][n] != new["definitions"][n]) == set(TARGETS),
            "only seven selected whole runtime functions change")
    scope = repeated["original_closed_scope"]
    tracked = sorted(set(TARGETS) | set(scope["functions"])
                     | set(scope["validation_functions"]) | set(K.ALIASES.values()))
    actual_before, logical_before = all_unit_callers(B, old_units, tracked)
    actual_after, logical_after = all_unit_callers(B, new_units, tracked)
    require(R.same(actual_before, D["actual_complete_before_callers"])
            and R.same(actual_after, D["actual_complete_after_callers"]),
            "all64 physical caller bodies/counts/typed ABIs for targets, scope and guards")
    scope_records = {}
    for name, row in scope["functions"].items():
        require(logical_before.get(name, set()) == set(row["callers"])
                and logical_after.get(name, set()) == logical_before.get(name, set())
                and old_owners[name] == row["owner"]
                and {k: identity(old["definitions"][name])[k]
                     for k in ("bytes", "sha256")} == row["whole"],
                "original all-eleven full closed scope and caller sets hold on real BN prestate")
        if scope["closed_reverse_callers"] and name not in scope["roots"]:
            require(logical_before.get(name, set()).issubset(set(scope["functions"])),
                    "original reverse caller closure retained")
        if name not in K.CLOSED_TARGETS:
            require(old["definitions"][name] == new["definitions"][name],
                    "all unselected original scope bodies stay complete and unchanged")
        scope_records[name] = {"owner": old_owners[name],
                              "before": identity(old["definitions"][name]),
                              "after": identity(new["definitions"][name]),
                              "original_identity": row["whole"]}
    require(len(scope_records) == 11 and R.same(scope_records, D["complete_scope_functions"]),
            "fixed complete current eleven-function scope binding")
    guard_records = {}
    for name, pin in scope["validation_functions"].items():
        require({k: identity(old["definitions"][name])[k]
                 for k in ("bytes", "sha256")} == pin
                and old["definitions"][name] == new["definitions"][name],
                "all three original guard bodies whole and unchanged")
        guard_records[name] = {"owner": old_owners[name], "whole": identity(old["definitions"][name])}
    require(len(guard_records) == 3 and R.same(guard_records, D["complete_guard_functions"]),
            "fixed complete current guard identities")
    for name in set(K.ALIASES.values()):
        require(old["definitions"][name] == new["definitions"][name]
                and old_owners[name] == K.OWNERS[name],
                "both complete canonical round providers unchanged")
    edges = {}
    for target in sorted(set(logical_before) | set(logical_after)):
        old_callers = logical_before.get(target, set())
        new_callers = logical_after.get(target, set())
        if old_callers != new_callers:
            edges[target] = {"before_count": len(old_callers), "after_count": len(new_callers),
                             "added": sorted(new_callers - old_callers),
                             "removed": sorted(old_callers - new_callers)}
    require(R.same(edges, D["complete_caller_edge_changes"]),
            "every physical caller graph change is explicitly fixed")
    old_map = {u["name"]: (u, raw, p) for u, raw, p in old_units}
    new_map = {u["name"]: (u, raw, p) for u, raw, p in new_units}
    require(list(old_map) == list(new_map) and len(old_map) == 64,
            "all original unit names and relative order retained")
    unit_records, changed_units = [], []
    for name, (_, body, parsed) in old_map.items():
        item, following, follow = new_map[name]
        require(parsed["exports"] == follow["exports"]
                and list(parsed["definitions"]) == list(follow["definitions"])
                and [n for n in follow["imports"] if n in parsed["imports"]]
                    == list(parsed["imports"])
                and all(follow["signatures"][n] == sig
                        for n, sig in parsed["signatures"].items()),
                "all original unit declarations, exported order and ABIs retained")
        if body != following:
            changed_units.append(name)
        extra = {K.CANONICAL_WORD} if name == K.IMPORT_UNIT else set()
        require(set(follow["imports"]) == set(parsed["imports"]) | extra
                and set(follow["signatures"]) == set(parsed["signatures"]) | extra,
                "only the one exact unit11 canonical import is added")
        external = sum(target.decode() in follow["imports"]
                       for raw in follow["definitions"].values()
                       for target in B.CALL.findall(raw))
        unit_records.append({
            "name": name, "path": item["path"], "identity": identity(following),
            "counts": {"functions": len(follow["definitions"]),
                       "signatures": len(follow["signatures"]),
                       "imports": len(follow["imports"]),
                       "blocks": following.count(b"\nblock "),
                       "instructions": following.count(b" = "),
                       "source_bytes": len(following)},
            "external_calls": external})
    require(sorted(changed_units) == sorted(CHANGED_UNITS)
            and R.same(unit_records, D["module_plan"]["complete_units"])
            and R.same(old_summary["module_dependencies"], new_summary["module_dependencies"])
            and R.same(new_summary["module_dependencies"], D["module_plan"]["dependencies"]),
            "only four physical units change; sixty others and the whole DAG remain exact")
    physical_old_external = sum(
        target.decode() in parsed["imports"] for _, _, parsed in old_units
        for body in parsed["definitions"].values() for target in B.CALL.findall(body))
    physical_new_external = sum(
        target.decode() in parsed["imports"] for _, _, parsed in new_units
        for body in parsed["definitions"].values() for target in B.CALL.findall(body))
    require(physical_old_external == old_external and physical_new_external == new_external,
            "all64 physical external calls counted from original complete bytes")
    for row in D["changed_functions"]:
        require(old_owners[row["name"]] == row["owner"]
                and R.same(identity(old["definitions"][row["name"]]), row["before"])
                and R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "complete seven function endpoints retained")
    for row in PD["changed_functions"]:
        require(row["name"] not in TARGETS
                and old["definitions"][row["name"]] == new["definitions"][row["name"]]
                and R.same(identity(new["definitions"][row["name"]]), row["after"]),
                "the entire separately admitted BN function remains unchanged")
    for key, value in D["retained_parent_bindings"].items():
        require(R.same(value, PD[key]), "complete inherited parent binding retained")
    typed = {"before": verify_typed(R, component["typed"], old, list(TARGETS)),
             "after": verify_typed(R, component["typed"], new, list(TARGETS))}
    for key, ns, reader in (
            ("closed", component["closed_namespace"], component["closed_reader"]),
            ("round", component["round_namespace"], component["round_reader"])):
        reader.inventory(ns, "LOCK.json", D["original_capsules"][key]["lock"])
    return {
        "source_summary": new_summary, "external_calls": new_external,
        "source_deltas": source_deltas,
        "original_seven_function_physical_verifier": physical,
        "actual_original_function_composition": repeated,
        "actual_complete_eleven_scope_functions": scope_records,
        "actual_three_complete_guards": guard_records,
        "actual_all64_before_callers": actual_before,
        "actual_all64_after_callers": actual_after,
        "complete_caller_edge_changes": edges, "typed_complete_states": typed,
        "all4396_ABIs_and_owners_preserved": True,
        "all4389_other_whole_functions_preserved": True,
        "all60_other_complete_units_preserved": True,
        "all64_module_dependencies_preserved": True,
        "whole82_inverse_and_current14_gate_completed": True,
        "separate_actual_BatchNorm_parent_read_before_transform": True,
        "BatchNorm_scope_not_called_on_the_seven_function_after": True,
        "original_capsule_inventories_rechecked": component["capsule_inventory"],
        "closed_original_history_records": 3,
        "round_original_source_and_cold_provenance_preserved": True,
        "historical_cold_or_prepare_called": False,
        "original14_limits": ORIGINAL_LIMITS, "native_image_size_not_measured": True}



def calculate(root, P, R, bn_binding, I, input_fact, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output,
              remaining_output, parameters_output, pool_output, dropout_output,
              gather_output, pure_shrink_output, batchnorm_output, output):
    before, after, client, D, PD, component, parent, facts, effects, replacements = construct(
        root, P, R, bn_binding, I, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output,
        pool_output, dropout_output, gather_output, pure_shrink_output, batchnorm_output)
    A, C = services(P, bn_binding)
    files = {**{("source82", n): raw for n, raw in after.items()},
             **{("client14", n): raw for n, raw in client.items()}}
    expected = sorted(domain + "/" + name for domain, name in files)
    require(R.inventory(output) in (expected, sorted(expected + ["REPORT.json"])),
            "exact96 complete successor source and client products")
    outputs = []
    for (domain, name), body in sorted(files.items()):
        raw, fact = R.complete(R.relative(output, domain + "/" + name))
        require(raw == body, "complete physical successor equals all derived bytes")
        outputs.append(fact)
    B = A.module(after[BUILDER], output / "source82" / BUILDER,
                 "closed_round_unchanged_complete_builder")
    require(before[BUILDER] == after[BUILDER]
            and R.same(B.LIMITS, ORIGINAL_LIMITS) and len(B.LIMITS) == 14,
            "unchanged complete original builder and fourteen limits")
    prior = A.check_sources(B, R, batchnorm_output / "source82", before)
    candidate = A.check_sources(B, R, output / "source82", after)
    proof = verify_hia(root, A, R, B, before, after, D, PD, component, effects,
                       prior, candidate, replacements)
    for name, raw in client.items():
        compile(raw, name, "exec")
    imports = C.import_complete_client(R, output, D["client14"])
    require(R.same(imports, parent["report"]["value"]["actual_python_source_import"]),
            "all complete current14 import/export facts unchanged")
    return {
        "schema": "heptatorch.main-f32-current86.closed-round.report.v1",
        "status": "PASS_COMPLETE_CLOSED_ROUND_PUBLIC_SOURCE_ONLY",
        "profile": PROFILE, "input": input_fact, "derivation": I["derivation"],
        "parent_independent_BatchNorm_source_readback": parent,
        "source_runtime": D["after_runtime"], "source_checks": proof,
        "source82_count": 82, "source82_changed": 6, "source82_unchanged": 76,
        "whole_client14": D["client14"], "client14_count": 14,
        "all14_clients_whole_unchanged": True, "actual_python_source_import": imports,
        "fixed_input_facts": [facts[k] for k in sorted(facts)], "output_facts": outputs,
        "public_source_merge_complete": True, "cold_build_executed": False,
        "native_executed": False, "Torch_executed": False,
        "numerical_qualification": False, "compatibility_qualification": False,
        "qualification_transferred": False,
        "independent_component_image_savings_transferred": False,
        "source_units_are_not_image_link_qualification": True,
        "refs_written": False}


def read_source(root, P, R, bn_binding, I, input_fact, recovery_output, source_output,
                client_output, adamw_output, fourteen_output, conv_output,
                remaining_output, parameters_output, pool_output, dropout_output,
                gather_output, pure_shrink_output, batchnorm_output, output):
    raw, fact = R.complete(output / "REPORT.json")
    value = calculate(root, P, R, bn_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, pool_output,
                      dropout_output, gather_output, pure_shrink_output,
                      batchnorm_output, output)
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "whole independent successor report bytes and complete JSON value")
    return {"status": "PASS_COMPLETE_STOPPED_CLOSED_ROUND_PUBLIC_SOURCE_READBACK",
            "report": {"fact": fact, "value": value}, "profile": PROFILE,
            "public_source_merge_complete": True, "native_executed": False,
            "Torch_executed": False, "numerical_qualification": False,
            "compatibility_qualification": False, "qualification_transferred": False}


def run_source(root, P, R, bn_binding, I, input_fact, recovery_output, source_output,
               client_output, adamw_output, fourteen_output, conv_output,
               remaining_output, parameters_output, pool_output, dropout_output,
               gather_output, pure_shrink_output, batchnorm_output, output):
    require(not output.exists() and not output.is_symlink()
            and all(base != output and base not in output.parents and output not in base.parents
                    for base in (root, recovery_output, source_output, client_output,
                                 adamw_output, fourteen_output, conv_output, remaining_output,
                                 parameters_output, pool_output, dropout_output, gather_output,
                                 pure_shrink_output, batchnorm_output)),
            "fresh independent output outside all verified parent source/client roots")
    _, source, client, _, _, _, _, _, _, _ = construct(
        root, P, R, bn_binding, I, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output,
        pool_output, dropout_output, gather_output, pure_shrink_output, batchnorm_output)
    output.mkdir(parents=True)
    for domain, values in (("source82", source), ("client14", client)):
        for name, raw in sorted(values.items()):
            R.write_new(R.relative(output, domain + "/" + name), raw)
    value = calculate(root, P, R, bn_binding, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, pool_output,
                      dropout_output, gather_output, pure_shrink_output,
                      batchnorm_output, output)
    R.write_new(output / "REPORT.json", R.encode(value))
    return read_source(root, P, R, bn_binding, I, input_fact, recovery_output,
                       source_output, client_output, adamw_output, fourteen_output,
                       conv_output, remaining_output, parameters_output, pool_output,
                       dropout_output, gather_output, pure_shrink_output,
                       batchnorm_output, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "input", "input-sha256", "recovery-output",
                 "source-output", "client-output", "adamw-output", "fourteen-output",
                 "conv-output", "remaining-output", "parameters-output", "pool-output",
                 "dropout-output", "gather-output", "pure-shrink-output",
                 "batchnorm-output", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    args = parser.parse_args()
    bound = bind(args.repository, args.input, args.input_sha256)
    previous = [Path(getattr(args, name)).resolve(strict=True)
                for name in ("recovery_output", "source_output", "client_output",
                             "adamw_output", "fourteen_output", "conv_output",
                             "remaining_output", "parameters_output", "pool_output",
                             "dropout_output", "gather_output", "pure_shrink_output",
                             "batchnorm_output")]
    output = Path(args.output).resolve()
    result = (run_source if args.mode == "run" else read_source)(*bound, *previous, output)
    sys.stdout.buffer.write(bound[2].encode(result))


if __name__ == "__main__":
    main()
